#!/usr/bin/env python3
"""mau5home -- the helmet on the wall, following whatever music is on.

Nobody starts a show.  This runs on the Mac at home, watches Spotify (on
this Mac, or anywhere on the account through the Web API), and when a
track with a show comes on it plays that show in time with the music:
seeks, pauses and skips included.  A track with no show gets the idle
look, and if it is playing on this Mac from the top, it is learned
(mau5learn) and has a show of its own from the next play on.

    python3 mau5home.py                    # find the helmet, serve the page
    python3 mau5home.py --host 192.168.10.172
    python3 mau5home.py --no-wled          # page and preview only, no helmet
    python3 mau5home.py install            # start at login (launchd), and now
    python3 mau5home.py uninstall

The page is http://127.0.0.1:8790 on this Mac.  `--lan` serves it to the
home network too, for a phone; it has no password, so only on a network
you trust.

The rules this keeps, from CLAUDE.md and the power notes:

* **A phone streaming to the helmet wins.**  Every few seconds the hub
  reads `/json/info`; while another address is live it sends nothing,
  not even `on:false`, and takes over again only when that stops.
* **The power guard is never bypassed and never raised.**  Every frame
  goes through mau5power's guard and its thermal bucket, which is what
  lets a drop run bright while holding an evening of music to the
  sustained level.  The page's brightness only ever lowers it.
* **Only title words on the helmet**, as ever: the shows carry that rule.
"""

from __future__ import annotations

import argparse
import json
import os
import plistlib
import socket
import subprocess
import sys
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import numpy as np

import mau5ctl
import mau5engine as E
import mau5library as L
import mau5nowplaying as NP
import mau5show

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.join(HERE, "data", "home")
SETTINGS = os.path.join(HOME, "settings.json")
PAGE = os.path.join(HERE, "remote", "home", "index.html")
PORT = 8790
AGENT = "dev.mau5head.home"
AGENT_PLIST = os.path.expanduser("~/Library/LaunchAgents/%s.plist" % AGENT)

DEFAULTS = {
    "mode": "auto",            # auto | manual | off
    "brightness": 0.8,         # a ceiling under the guard's; never above 1
    "idle": "standby",         # what plays with no music: standby | off
    "idle_preset": "breathe",  # streamed idle look, only if the helmet has
    "idle_level": 0.2,         # no standby preset (or there is no helmet)
    "unknown": "groove",       # a track with no show: groove | idle
    "groove_preset": "wave",
    "groove_level": 0.6,       # a song with no show needs no drop-level burst
    "idle_after_s": 30,        # paused or silent this long, and it idles
    "off_after_s": 1800,       # idle this long, and it switches off
    "learn": True,
    "latency_ms": {"mac": 0, "spotify": 150},
    "host": None,
    "manual": None,            # {"preset", "params"}: what Manual shows
}

PAUSE_HOLD_S = 6.0           # a pause shows its frozen frame this long

# The helmet's own standby look: WLED preset 1, "mau5 standby", pacifica
# at brightness 45, saved by the phone page's "set up" button.  Idle hands
# the helmet to it rather than streaming a glow, so an idle evening costs
# the Mac nothing and looks the same with the Mac asleep.
STANDBY_PS = 1
STANDBY_BRI = 45


def load_settings():
    s = json.loads(json.dumps(DEFAULTS))
    try:
        with open(SETTINGS) as f:
            got = json.load(f)
        for k, v in got.items():
            if k in s and isinstance(s[k], dict) and isinstance(v, dict):
                s[k].update(v)
            elif k in s:
                s[k] = v
    except (ValueError, OSError):
        pass
    return s


def save_settings(s):
    os.makedirs(HOME, exist_ok=True)
    tmp = SETTINGS + ".tmp"
    with open(tmp, "w") as f:
        json.dump(s, f, indent=1)
    os.replace(tmp, SETTINGS)


# ---------------------------------------------------------------------------
# Giving way to a phone

class Gate:
    """Stands between the controller and the helmet, and can close.

    mau5ctl.Controller streams and arms realtime on its own threads.
    Closed, this drops all of it -- frames, realtime, off -- so the hub
    can carry on rendering (and the page carry on previewing) while a
    phone has the helmet, without touching what the phone is doing.
    """

    def __init__(self, target):
        self._t = target
        self.open = True
        self.off_mode = "off"         # what off() means: off | standby

    def realtime(self, on=True, brightness=None):
        """mau5wled.WLED.realtime, without `live: true`.

        Through the JSON API `live: true` holds realtime until something
        sends `live: false` -- no timeout.  Measured on the helmet
        2026-12-03: a hub killed mid-song left its last frame lit at
        brightness 255 for as long as anyone watched, and the dead man
        below could never fire, because it waits for realtime to end.
        DDP frames put WLED in realtime by themselves, with the 2.5 s
        timeout from its settings, so the wall arms the rest (on, the
        brightness, no live override) and lets the frames do that part.
        """
        if not self.open:
            return None
        if not on:
            return self._t.realtime(False, brightness)
        body = {"on": True, "lor": 0, "nl": {"on": False}}
        if brightness is not None:
            body["bri"] = int(brightness)
        r = self._t._post("/json/state", body)
        if on:
            # The dead man.  Streaming runs WLED at brightness 255 so the
            # guard's frames arrive unscaled; if the Mac sleeps mid-song,
            # WLED leaves realtime 2.5 s later and would run its own effect
            # at 255 with nothing but its current limit on it, all night.
            # WLED 16 does not run the nightlight during realtime and fires
            # it at the first gap in frames (docs/claude-memory/controller-
            # state-and-open-decisions.md), so armed now it drops the
            # helmet to the standby brightness the moment the frames stop.
            try:
                self._t._post("/json/state", {"nl": {"on": True, "dur": 1, "mode": 0,
                                                     "tbri": STANDBY_BRI}})
            except Exception:
                pass
        return r

    def off(self):
        if not self.open:
            return None
        if self.off_mode == "standby":
            return self._t._post("/json/state", {"on": True, "live": False,
                                                 "nl": {"on": False}, "ps": STANDBY_PS})
        return self._t.off()

    def __getattr__(self, name):
        attr = getattr(self._t, name)
        if name in ("send", "clear", "_post", "set_brightness") and callable(attr):
            def gated(*a, **kw):
                if not self.open:
                    return None
                return attr(*a, **kw)
            return gated
        return attr


def my_ip_towards(host):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect((host, 9))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return None


# ---------------------------------------------------------------------------

class Hub:
    def __init__(self, ctl, nowplaying, library, settings, wled=None, pix_gate=None,
                 wled_gate=None, learn_bin=None, app=None):
        self.ctl, self.np, self.lib, self.s = ctl, nowplaying, library, settings
        self.wled, self.pix_gate, self.wled_gate = wled, pix_gate, wled_gate
        self.learn_bin = learn_bin
        self.lock = threading.RLock()
        self.track = None            # the Track we are following
        self.show = None             # ShowInfo loaded for it, or None
        self.look = None             # show | groove | idle | off | manual
        self.reading = None
        self.since_music = time.monotonic()
        self.paused_since = None
        self.listened = 0.0
        self._last_tick = time.monotonic()
        self.capture = None
        self.learn_note = None
        self.yielding = None         # address of the device we gave way to
        self.events = []             # recent happenings, for the page
        self.stop = False
        self.liked_job = None
        self.queue = None
        if app is not None:
            import mau5learn
            self.queue = mau5learn.LearnQueue(app, library, self.note, bin_path=learn_bin)
        self.has_standby = False
        if wled is not None:
            try:
                ps = wled._get("/presets.json")
                self.has_standby = str(STANDBY_PS) in ps and bool(ps[str(STANDBY_PS)])
            except Exception:
                pass
            if not self.has_standby:
                print("  the helmet has no standby preset %d: idle will be streamed "
                      "(the phone page's 'set up' button saves one)" % STANDBY_PS)
        threading.Thread(target=self._loop, daemon=True).start()
        if wled is not None:
            threading.Thread(target=self._watch_live, daemon=True).start()

    # -- bookkeeping ---------------------------------------------------
    def note(self, msg):
        line = "%s  %s" % (time.strftime("%H:%M:%S"), msg)
        print("  " + line)
        with self.lock:
            self.events = ([line] + self.events)[:40]

    def _watch_live(self):
        """Give the helmet up while another device streams to it."""
        host = self.wled.base.split("//", 1)[-1].split("/")[0].split(":")[0]
        mine = my_ip_towards(host)
        while not self.stop:
            try:
                info = self.wled.info(refresh=True)
                lip = info.get("lip") or ""
                other = bool(info.get("live")) and lip and lip != mine
                if other and not self.yielding:
                    self.yielding = lip
                    self._gates(False)
                    self.note("gave way to %s, which is streaming to the helmet" % lip)
                elif not other and self.yielding:
                    self.note("%s stopped streaming; taking the helmet back" % self.yielding)
                    self.yielding = None
                    self.ctl._output_on = None          # re-arm realtime
                    self._gates(True)
                elif not other and self.ctl._output_on:
                    # A gap of 2.5 s in frames (Wi-Fi, a stalled Mac) fires
                    # the dead man under a running show and leaves it at
                    # standby brightness.  Seen here, arm it all again.
                    st = self.wled.state()
                    if st.get("bri") != 255 or not st.get("on"):
                        self.ctl._output_on = None
                        self.note("helmet dimmed by a gap in frames; re-armed")
            except Exception:
                pass                                    # the ctl watchdog reports it
            time.sleep(3.0)

    def _gates(self, open_):
        for g in (self.pix_gate, self.wled_gate):
            if g is not None:
                g.open = open_

    # -- what to show --------------------------------------------------
    def _load_show(self, info):
        """mau5ctl.Controller.set_show, for a show anywhere on disk."""
        show = json.load(open(info["path"]))
        track = os.path.join(HERE, show["track"])
        music = mau5show._music_for(show, track)
        if music is None:
            raise ValueError("%s has no analysis" % info["name"])
        c = self.ctl
        with c.lock:
            c.show, c.show_name = show, info["name"]
            c.music = music
            c.player = mau5show.Player(show, helmet=c.h, music=music)
            c.mode = "show"
            c._t, c._at, c.playing, c._corr = 0.0, time.monotonic(), False, 0.0

    def _preset(self, name, level, colors=None):
        params = {}
        cls = E.REGISTRY.get(name)
        if cls is None:
            name, cls = "breathe", E.REGISTRY["breathe"]
        if colors and "a" in cls.params and "b" in cls.params:
            params.update(a=tuple(colors[0]), b=tuple(colors[1]))
        elif colors and "color" in cls.params:
            params["color"] = tuple(colors[0])
        if self.ctl.mode != "preset" or self.ctl.preset_name != name or self.look_level != level:
            self.ctl.set_preset(name, **params)
            # A preset's own clock, not the track's: there is no grid to
            # lock to for a song without an analysis.
            self.ctl.music, self.ctl.playing = None, False
        self.look_level = level

    look_level = 1.0

    def _apply_brightness(self):
        b = max(0.05, min(1.0, float(self.s["brightness"])))
        if self.look == "idle" and not self.has_standby:
            b *= float(self.s["idle_level"])
        elif self.look == "groove":
            b *= float(self.s["groove_level"])
        self.ctl.brightness = b

    def _set_look(self, look, why=None):
        if look == self.look:
            return
        self.look = look
        if look in ("off", "idle") and look == "idle" and not self.has_standby:
            self._preset(self.s["idle_preset"], self.s["idle_level"])
        elif look in ("off", "idle"):
            g = self.wled_gate
            if g is not None:
                g.off_mode = "standby" if look == "idle" else "off"
                if self.ctl._output_on is False:
                    g.off()               # already handed back: switch which way
            self.ctl.off()
        elif look == "groove":
            pals = None
            if self.track is not None:
                import mau5learn
                pals = mau5learn.art_palettes(self.track.get("art"))
            self._preset(self.s["groove_preset"], 1.0, pals[0] if pals else None)
        if why:
            self.note(why)

    # -- the loop ------------------------------------------------------
    def _loop(self):
        while not self.stop:
            try:
                self.tick()
            except Exception as e:
                self.note("hub error: %s: %s" % (type(e).__name__, e))
                time.sleep(1.0)
            time.sleep(0.1)

    def tick(self):
        now = time.monotonic()
        dt, self._last_tick = now - self._last_tick, now
        r = self.np.reading()
        self.reading = r
        mode = self.s["mode"]

        # Learning is judged on every reading, whatever is on screen.
        self._learn_tick(r)

        if self.queue is not None and self.queue.running and mode == "auto":
            # Spotify is playing muted for the learn queue: nobody is
            # listening, so no show, no play counts, and the standby look.
            # (Manual and Off are the person's choice and stand.)
            self._end_track()
            self._set_look("idle")
            self._apply_brightness()
            return

        if mode == "off":
            self._end_track()
            self._set_look("off")
            self._apply_brightness()
            return
        if mode == "manual":
            self._end_track()
            m = self.s.get("manual")
            if m and (self.ctl.mode != "preset" or self.ctl.preset_name != m.get("preset")):
                # After a restart: Manual used to come back dark, because
                # only the mode was saved and not what it was showing.
                try:
                    cls = E.REGISTRY[m["preset"]]
                    self.ctl.set_preset(m["preset"], **cls.accepts(m.get("params") or {}))
                except Exception as ex:
                    self.note("could not restore %s: %s" % (m.get("preset"), ex))
                    self.s["manual"] = None
            self.look = "manual"
            self._apply_brightness()
            return

        if r is not None and r.playing:
            self.since_music = now
            self.paused_since = None
        elif r is not None and self.paused_since is None:
            self.paused_since = now

        if r is not None and (self.track is None or r.track.key != self.track.key):
            self._start_track(r)
        elif r is None and self.track is not None and now - self.since_music > PAUSE_HOLD_S:
            self._end_track()

        if self.track is not None and r is not None and r.playing:
            self.listened += dt

        if self.show is not None and r is not None:
            e = self.lib.entry(self.track)
            lat = float(self.s["latency_ms"].get(r.source, 0)) / 1000.0
            t = r.now() - lat + e.get("offset_ms", 0) / 1000.0
            held = self.paused_since is not None and now - self.paused_since > PAUSE_HOLD_S
            if held:
                self._set_look_idle_or_off(now)
            else:
                if self.look != "show":
                    self._load_show(self.show)
                    self.look = "show"
                self.ctl.clock(t=t, playing=r.playing)
        elif self.track is not None and r is not None and r.playing:
            if self.s["unknown"] == "groove":
                self._set_look("groove")
            else:
                self._set_look("idle")
        else:
            self._set_look_idle_or_off(now)
        self._apply_brightness()

    def _set_look_idle_or_off(self, now):
        quiet = now - self.since_music
        if quiet < float(self.s["idle_after_s"]) and self.look in ("show", "groove"):
            return                                   # a short gap: hold
        if self.s["idle"] == "off" or quiet > float(self.s["off_after_s"]):
            self._set_look("off", "nothing playing: helmet off"
                           if self.look not in (None, "off") else None)
        else:
            self._set_look("idle")

    def _start_track(self, r):
        self._end_track()
        self.track = r.track
        self.listened = 0.0
        self.show = self.lib.show_for(r.track)
        e = self.lib.entry(r.track)
        tier = self.show["tier"] if self.show else "none"
        self.note("now playing (%s): %s  [%s show%s]" % (
            r.source, r.track.label(), tier,
            "" if not self.show else ", " + self.show["name"][:-5]))
        if self.show is not None:
            try:
                self._load_show(self.show)
                self.look = "show"
            except Exception as ex:
                self.note("could not load %s: %s" % (self.show["name"], ex))
                self.show = None
        else:
            self.look = None                         # let tick pick groove/idle

    def _end_track(self):
        if self.track is None:
            return
        dur = float(self.track.get("duration") or 0)
        if self.listened >= 30.0:
            full = bool(dur) and self.listened >= 0.85 * dur
            self.lib.count_play(self.track, self.listened, full)
        self.track, self.show, self.listened = None, None, 0.0

    # -- learning ------------------------------------------------------
    def _learn_tick(self, r):
        cap = self.capture
        if cap is not None:
            if cap.feed(r):
                return
            track = cap.track
            ok, why, align = cap.finish()
            self.capture = None
            if self.queue is not None:
                self.queue.recorded(track, ok, why)
            if not ok:
                self.learn_note = "%s: not learned (%s)" % (track.label(), why)
                self.lib.set_status(track, "failed", why)
                self.note(self.learn_note)
            else:
                self.learn_note = "%s: recorded, building its show…" % track.label()
                self.lib.set_status(track, "building")
                self.note(self.learn_note)
                import mau5learn
                mau5learn.build_async(cap.wav, track, align,
                                      lambda ok, msg, path, t=track: self._built(t, ok, msg, path),
                                      peak=cap.peak)
            # fall through: the reading that ended it may start the next
        if self.queue is not None and self.queue.running:
            self.queue.tick(r, capturing=self.capture is not None)
            if self.capture is None and self.queue.is_head(r) and r.playing \
                    and self.queue.requested_at is None:
                import mau5learn
                if r.position <= mau5learn.START_WITHIN_S - 1.0:
                    try:
                        if self.queue.head.get("_keep"):
                            r.track["_keep"] = True
                        self.capture = mau5learn.Capture(r.track, r, bin_path=self.learn_bin)
                        self.learn_note = "learning %s (queue, muted)…" % r.track.label()
                        self.lib.set_status(r.track, "recording")
                    except Exception as ex:
                        self.queue.stop("could not record: %s" % ex)
            return
        if (r is None or not r.playing or r.source != "mac" or not self.s["learn"]
                or self.capture is not None):
            return
        if not str(r.track.get("id", "")).startswith("spotify:track:"):
            return                                   # local files, podcasts, ads
        import mau5learn
        if r.position > mau5learn.START_WITHIN_S - 1.0:
            return
        if self.lib.show_for(r.track) is not None:
            return
        e = self.lib.entry(r.track)
        if e.get("learn") == "building":
            return
        try:
            if r.track.key in mau5learn.keep_keys(self.lib):
                r.track["_keep"] = True
            self.capture = mau5learn.Capture(r.track, r, bin_path=self.learn_bin)
            self.learn_note = "learning %s…" % r.track.label()
            self.lib.set_status(r.track, "recording")
            self.note(self.learn_note)
        except Exception as ex:
            self.learn_note = "could not start learning: %s" % ex
            self.note(self.learn_note)
            self.s["learn"] = False                  # do not retry every tick

    def _built(self, track, ok, msg, path):
        if ok:
            self.lib.refresh()
            self.lib.set_status(track, "learned", msg)
            self.learn_note = "%s: learned (%s)" % (track.label(), msg)
            # Still playing?  Join in now, mid-song.
            if self.track is not None and self.track.key == track.key:
                self.show = self.lib.show_for(track)
                self.look = None
        else:
            self.lib.set_status(track, "failed", msg)
            self.learn_note = "%s: build failed (%s)" % (track.label(), msg)
        self.note(self.learn_note)

    # -- controls from the page ----------------------------------------
    def set(self, **kw):
        changed = []
        for k, v in kw.items():
            if k not in DEFAULTS:
                raise ValueError("no setting %r" % k)
            if k == "brightness":
                v = max(0.05, min(1.0, float(v)))
            if k in ("idle_level", "groove_level"):
                v = max(0.05, min(1.0, float(v)))
            if k == "mode" and v not in ("auto", "manual", "off"):
                raise ValueError("mode is auto, manual or off")
            if k in ("idle_preset", "groove_preset") and v not in E.REGISTRY:
                raise ValueError("no preset %r" % v)
            if isinstance(DEFAULTS[k], dict):
                self.s[k].update({kk: float(vv) for kk, vv in dict(v).items()})
            else:
                self.s[k] = v
            changed.append(k)
        if "mode" in kw and kw["mode"] == "auto":
            self.look = None
        if any(k in kw for k in ("idle_preset", "groove_preset", "idle_level")):
            self.look = None if self.look in ("idle", "groove") else self.look
        save_settings(self.s)
        return changed

    def manual_preset(self, name, params=None):
        cls = E.REGISTRY.get(name)
        if cls is None:
            raise ValueError("no preset %r" % name)
        self.ctl.set_preset(name, **cls.accepts(params or {}))
        self.s["mode"] = "manual"
        self.s["manual"] = {"preset": name,
                            "params": mau5ctl._jsonable(cls.accepts(params or {}))}
        save_settings(self.s)

    def nudge(self, ms):
        """Move the current track's lights against its music, and keep it."""
        if self.track is None:
            raise ValueError("nothing playing")
        e = self.lib.entry(self.track)
        return self.lib.set_offset(self.track.key, e.get("offset_ms", 0) + int(ms))

    def refresh_lists(self, web):
        """Fetch Liked Songs, the top-song windows and a saved Wrapped."""
        if self.liked_job and self.liked_job.get("running"):
            return self.liked_job
        job = {"running": True, "n": 0, "step": None, "error": None, "errors": {}}
        self.liked_job = job

        def run():
            try:
                def progress(key, got, errors):
                    job.update(step=key, n=sum(got.values()), errors=dict(errors))
                got, errors = web.fetch_lists(progress=progress)
                job["errors"] = errors
                self.note("Spotify lists fetched: %s" % ", ".join(
                    "%s %d" % (k, n) for k, n in got.items()))
                if errors:
                    job["error"] = "; ".join("%s: %s" % kv for kv in errors.items())
            except Exception as ex:
                job["error"] = "%s: %s" % (type(ex).__name__, ex)
            finally:
                job["running"] = False
        threading.Thread(target=run, daemon=True).start()
        return job

    def state(self):
        r = self.reading
        c = self.ctl.state()
        e = self.lib.entry(self.track) if self.track is not None else {}
        cap = self.capture
        return {
            "mode": self.s["mode"], "look": self.look,
            "settings": self.s,
            "reading": r.as_dict() if r else None,
            "track": dict(self.track) if self.track else None,
            "show": ({"name": self.show["name"][:-5], "tier": self.show["tier"],
                      "learned": self.show["learned"], "bpm": self.show.get("bpm")}
                     if self.show else None),
            "offset_ms": e.get("offset_ms", 0),
            "plays": e.get("plays", 0), "full_plays": e.get("full_plays", 0),
            "learning": ({"track": cap.track.label(), "state": cap.state,
                          "seconds": round(time.time() - cap.started, 1),
                          "peak": round(cap.peak, 4)} if cap else None),
            "learn_note": self.learn_note,
            "yielding": self.yielding,
            "sources": self.np.status(),
            "helmet": {"ok": c["helmet_ok"], "note": c["helmet_note"],
                       "simulated": c["simulated"], "amps": c["amps"], "watts": c["watts"],
                       "thermal": c["thermal"], "error": c["error"],
                       "governor": c["governor"]},
            "ctl": {"mode": c["mode"], "preset": c["preset"], "t": c["t"],
                    "bpm": c["bpm"], "cue": c["cue"]},
            "presets": c["presets"],
            "events": self.events[:15],
            "liked_job": self.liked_job,
            "candidates": self.lib.candidates(limit=15),
            "queue": self.queue.status() if self.queue is not None else None,
        }


# ---------------------------------------------------------------------------
# The page

def make_handler(hub, web):
    ctl = hub.ctl

    class H(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):
            pass

        def handle_one_request(self):
            try:
                return BaseHTTPRequestHandler.handle_one_request(self)
            except (BrokenPipeError, ConnectionResetError):
                self.close_connection = True

        def _send(self, body, ctype="application/json", code=200):
            if not isinstance(body, bytes):
                body = json.dumps(body, default=str).encode()
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def _local_only(self):
            # The page changes what the helmet does.  Served on the LAN it
            # takes any caller; a browser on some other site posting to
            # it is refused, because it would arrive with that site's
            # Origin header.
            o = self.headers.get("Origin")
            if o and urllib.parse.urlparse(o).netloc != self.headers.get("Host"):
                self._send({"error": "cross-origin request refused"}, code=403)
                return False
            return True

        def do_GET(self):
            path = urllib.parse.urlparse(self.path).path
            if path in ("/", "/index.html"):
                return self._send(open(PAGE, "rb").read(), "text/html; charset=utf-8")
            if path == "/api/state":
                return self._send(hub.state())
            if path == "/api/layout":
                return self._send(mau5ctl.layout(ctl.h))
            if path == "/api/frame":
                return self._send(ctl.last_frame.astype(np.uint8).tobytes(),
                                  "application/octet-stream")
            if path == "/api/library":
                q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                want = (q.get("list") or ["liked"])[0]
                _, liked, fetched = NP.load_list(want)
                rows = hub.lib.coverage(liked)
                for t, r in zip(liked, rows):
                    r["rank"] = t.get("rank")
                known = {r["key"] for r in rows}
                others = []
                for key, e in hub.lib.doc["tracks"].items():
                    if key in known or not e.get("title"):
                        continue
                    s = next((s for s in hub.lib.shows if s["name"] == e.get("show")), None)
                    others.append({"key": key, "title": e.get("title"),
                                   "artists": e.get("artists"), "duration": e.get("duration"),
                                   "art": e.get("art"), "tier": s["tier"] if s else "none",
                                   "show": e.get("show"), "plays": e.get("plays", 0),
                                   "full_plays": e.get("full_plays", 0),
                                   "learn": e.get("learn"), "liked": False})
                for r in rows:
                    r["liked"] = True
                return self._send({"list": want, "fetched": fetched,
                                   "liked_fetched": bool(liked), "rows": rows + others,
                                   "lists": [{"key": k, "name": n, "count": c, "fetched": f}
                                             for k, n, c, f in NP.lists()],
                                   "signed_in": web.connected,
                                   "missing_scopes": web.missing_scopes() if web.connected else [],
                                   "shows": len(hub.lib.shows)})
            self._send({"error": "no route"}, code=404)

        def do_POST(self):
            if not self._local_only():
                return
            path = urllib.parse.urlparse(self.path).path
            n = int(self.headers.get("Content-Length") or 0)
            try:
                body = json.loads(self.rfile.read(n) or b"{}") if n else {}
            except ValueError:
                return self._send({"error": "bad json"}, code=400)
            try:
                if path == "/api/settings":
                    return self._send({"ok": True, "changed": hub.set(**body)})
                if path == "/api/preset":
                    hub.manual_preset(body.get("name"), body.get("params"))
                    return self._send({"ok": True})
                if path == "/api/nudge":
                    return self._send({"ok": True, "offset_ms": hub.nudge(body.get("ms", 0))})
                if path in ("/api/liked", "/api/lists"):
                    if not web.connected:
                        raise ValueError("Spotify is not signed in on this Mac: "
                                         "python3 mau5nowplaying.py login --client-id <id>")
                    if web.missing_scopes():
                        raise ValueError("signed in before top songs were added; sign in "
                                         "again: python3 mau5nowplaying.py login --client-id "
                                         + web.doc.get("client_id", "<id>"))
                    return self._send(hub.refresh_lists(web))
                if path == "/api/learnqueue":
                    if hub.queue is None:
                        raise ValueError("no Spotify on this Mac to learn with")
                    if body.get("action") == "stop":
                        hub.queue.stop()
                    else:
                        if hub.capture is not None:
                            # Learning your own play of a song: the queue
                            # will reach that song itself, so drop this one.
                            cap, hub.capture = hub.capture, None
                            cap.finish(timeout=2.0)
                            cap.discard()
                            hub.lib.set_status(cap.track, "queued")
                        hub.queue.start()
                    return self._send(hub.queue.status())
                if path == "/api/rescan":
                    hub.lib.refresh()
                    hub.track = None                 # re-match what is playing
                    return self._send({"ok": True, "shows": len(hub.lib.shows)})
                if path == "/api/relearn":
                    key = body.get("key")
                    e = hub.lib.doc["tracks"].get(key)
                    if not e:
                        raise ValueError("unknown track")
                    e.pop("learn", None); e.pop("learn_note", None)
                    hub.lib.save()
                    return self._send({"ok": True})
            except ValueError as ex:
                return self._send({"error": str(ex)}, code=400)
            self._send({"error": "no route"}, code=404)

    return H


# ---------------------------------------------------------------------------
# launchd

def install(argv_rest):
    py = sys.executable
    args = [py, os.path.abspath(__file__)] + argv_rest
    logs = os.path.join(HOME, "logs")
    os.makedirs(logs, exist_ok=True)
    doc = {"Label": AGENT, "ProgramArguments": args, "WorkingDirectory": HERE,
           "RunAtLoad": True, "KeepAlive": {"SuccessfulExit": False},
           "ThrottleInterval": 20,
           "StandardOutPath": os.path.join(logs, "home.log"),
           "StandardErrorPath": os.path.join(logs, "home.log"),
           "EnvironmentVariables": {"PYTHONUNBUFFERED": "1",
                                    "PATH": "/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"}}
    os.makedirs(os.path.dirname(AGENT_PLIST), exist_ok=True)
    with open(AGENT_PLIST, "wb") as f:
        plistlib.dump(doc, f)
    subprocess.run(["launchctl", "bootout", "gui/%d/%s" % (os.getuid(), AGENT)],
                   capture_output=True)
    subprocess.run(["launchctl", "bootstrap", "gui/%d" % os.getuid(), AGENT_PLIST], check=True)
    print("  installed %s\n  it starts at login and is running now: http://127.0.0.1:%d"
          % (AGENT_PLIST, PORT))
    print("  log: %s" % os.path.join(logs, "home.log"))


def uninstall():
    subprocess.run(["launchctl", "bootout", "gui/%d/%s" % (os.getuid(), AGENT)],
                   capture_output=True)
    if os.path.exists(AGENT_PLIST):
        os.remove(AGENT_PLIST)
    print("  removed %s" % AGENT)


# ---------------------------------------------------------------------------

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv and argv[0] == "install":
        return install(argv[1:])
    if argv and argv[0] == "uninstall":
        return uninstall()
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=__doc__)
    ap.add_argument("--host", help="the helmet's address (default: last one, or search)")
    ap.add_argument("--no-wled", action="store_true", help="no helmet: page and preview only")
    ap.add_argument("--port", type=int, default=PORT)
    ap.add_argument("--lan", action="store_true",
                    help="serve the page to the home network too (no password)")
    ap.add_argument("--fps", type=int, default=40)
    a = ap.parse_args(argv)

    settings = load_settings()
    if settings["mode"] == "manual" and not settings.get("manual"):
        # Saved before Manual remembered its preset: it would come back
        # dark, which looks exactly like a broken helmet.
        settings["mode"] = "auto"
        print("  Manual had no saved preset: following the music instead")
    wled = pix = pix_gate = wled_gate = None
    if not a.no_wled:
        import mau5wled
        host = a.host or settings.get("host")
        try:
            wled = mau5wled.find_one(host)
        except Exception as ex:
            if host and not a.host:
                print("  %s did not answer (%s); searching" % (host, ex))
                wled = mau5wled.find_one(None)
            else:
                raise
        print(wled.describe())
        settings["host"] = wled.base.split("//", 1)[-1].split("/")[0].split(":")[0]
        save_settings(settings)
        pix = mau5wled.Pixels(wled, wled.count or 622)
        if pix.guard is None:
            raise SystemExit("refusing to run with no power profile: data/cal/power.json")
        pix_gate, wled_gate = Gate(pix), Gate(wled)

    ctl = mau5ctl.Controller(pix_gate, fps=a.fps, wled=wled_gate)
    web = NP.SpotifyWeb()
    app = NP.SpotifyApp()
    np_ = NP.NowPlaying([app, web])
    lib = L.Library()
    hub = Hub(ctl, np_, lib, settings, wled=wled, pix_gate=pix_gate, wled_gate=wled_gate,
              app=app)

    # launchd stops an agent with SIGTERM, and a background process
    # ignores SIGINT; either way the helmet should be handed back (below),
    # not left on its last frame until the dead man fires.
    import signal

    def _term(*_):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, _term)

    bind = "0.0.0.0" if a.lan else "127.0.0.1"
    srv = ThreadingHTTPServer((bind, a.port), make_handler(hub, web))
    srv.daemon_threads = True
    print("  %d shows; Spotify web %s" % (len(lib.shows),
                                         "signed in" if web.connected else
                                         "not signed in (python3 mau5nowplaying.py login --client-id <id>)"))
    print("  page: http://127.0.0.1:%d%s" % (a.port, "  (and on the LAN)" if a.lan else ""))
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        hub.stop = True
        if hub.queue is not None and hub.queue.running:
            hub.queue.stop("mau5home stopped")          # pauses Spotify, unmutes
        if hub.capture is not None:
            hub.capture.finish()
            hub.capture.discard()
        np_.close()
        ctl.stop = True
        time.sleep(0.1)
        # Hand the helmet back rather than leave it on our last frame,
        # unless a phone has it -- then leave it be.
        if wled is not None and not hub.yielding:
            try:
                for _ in range(3):
                    pix.clear(); time.sleep(0.05)
                if hub.has_standby:
                    wled._post("/json/state", {"on": True, "live": False,
                                               "nl": {"on": False}, "ps": STANDBY_PS})
                else:
                    wled.off()
            except Exception:
                pass


if __name__ == "__main__":
    main()
