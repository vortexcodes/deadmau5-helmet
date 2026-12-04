#!/usr/bin/env python3
"""mau5learn -- give a song a show the first time it plays on this Mac.

Spotify will not hand over a track's audio, or (since November 2024) its
beat analysis, and a show is nothing without the beats.  But when a song
plays on this Mac the audio is right here, on its way to the speakers.
tapcap (tools/home/tapcap.swift) asks Core Audio for a copy of what
Spotify alone is playing, so a notification chime is not in it and the
volume knob does not change it, and writes it to a WAV.

The recording only becomes a show if it is the whole song, in one go:

* it started within the first few seconds of the track,
* it ran to within a few seconds of the end,
* nothing jumped: the position Spotify reports kept pace with the wall
  clock the whole way, so there was no seek, skip or pause,
* and it is not silent, which is what a missing "System Audio Recording"
  permission looks like.

Then it is lined up on the track's own timeline.  tapcap stamps its first
sample on CLOCK_UPTIME_RAW, and every Spotify reading is stamped on the
same clock, so the track position at that sample is known to a few
milliseconds and the recording is padded by exactly that much.  The show
is built from it in a separate process (the analysis takes a few seconds
of CPU, and the wall's frame loop should not feel it), with colours taken
from the album art, and the recording is deleted.  What is kept is the
analysis: beat grid, bars, sections, band curves.  No audio.

    python3 mau5learn.py test             # prove the tap on a muted afplay
    python3 mau5learn.py build rec.wav --meta meta.json   (mau5home runs this)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request

import mau5nowplaying as NP

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.join(HERE, "data", "home")
WORK = os.path.join(HOME, "learning")
LEARNED = os.path.join(HOME, "shows")
AUDIO = os.path.join(HOME, "audio")      # kept recordings, top songs only
KEEP_TOP = 10                            # the top this many get their audio kept
TAPCAP = os.path.join(HOME, "bin", "tapcap")
TAPCAP_SRC = os.path.join(HERE, "tools", "home", "tapcap.swift")
TAPCAP_PLIST = os.path.join(HERE, "tools", "home", "tapcap.plist")

START_WITHIN_S = 4.0      # recording must start this close to the top
END_WITHIN_S = 5.0        # ...and reach this close to the end
JUMP_S = 0.75             # a position this far off the wall clock is a seek
SILENT_PEAK = 0.003       # quieter than this all the way through is no audio
MAX_S = 20 * 60.0         # never record longer than this


def ensure_tapcap():
    """Build tapcap if it is missing or older than its source."""
    if (os.path.exists(TAPCAP)
            and os.path.getmtime(TAPCAP) >= os.path.getmtime(TAPCAP_SRC)):
        return TAPCAP
    if not shutil.which("swiftc"):
        raise RuntimeError("swiftc not found: install the Xcode command line tools "
                           "(xcode-select --install) to learn songs")
    os.makedirs(os.path.dirname(TAPCAP), exist_ok=True)
    subprocess.run(["swiftc", "-O", TAPCAP_SRC, "-o", TAPCAP,
                    "-Xlinker", "-sectcreate", "-Xlinker", "__TEXT",
                    "-Xlinker", "__info_plist", "-Xlinker", TAPCAP_PLIST],
                   check=True, capture_output=True)
    return TAPCAP


def safe_base(track):
    """A file name for the show: 'Artist, Artist - Title', filesystem-safe."""
    s = "%s - %s" % (", ".join(track.get("artists") or ["Unknown"]), track.get("title") or "?")
    s = re.sub(r'[/\\:*?"<>|\x00-\x1f]', "_", s).strip(" .")
    return s[:120]


class Capture:
    """One recording of one track, judged as it goes."""

    def __init__(self, track, reading, bin_path=None, bundle="com.spotify.client"):
        self.track = track
        self.state = "starting"        # recording | done | failed
        self.reason = None
        self.first_ns = None
        self.frames = 0
        self.rate = None
        self.peak = 0.0
        self.measured_rate = None
        self.started = time.time()
        os.makedirs(WORK, exist_ok=True)
        self.wav = os.path.join(WORK, "rec-%d.wav" % int(time.time() * 1000))
        # The readings during the recording: (uptime, position).  The
        # alignment and the continuity check both come from these.
        self.marks = [(reading.at, reading.position)]
        self._done = threading.Event()
        self.proc = subprocess.Popen(
            [bin_path or ensure_tapcap(), self.wav, "--bundle", bundle,
             "--seconds", str(MAX_S)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        for line in self.proc.stdout:
            try:
                d = json.loads(line)
            except ValueError:
                continue
            ev = d.get("event")
            if ev == "started":
                self.state, self.rate = "recording", d.get("rate")
            elif ev == "first":
                self.first_ns = int(d["host_ns"])
            elif ev == "level":
                self.peak = max(self.peak, float(d.get("peak") or 0))
                self.frames = int(d.get("frames") or 0)
            elif ev == "done":
                self.frames = int(d.get("frames") or 0)
                self.peak = max(self.peak, float(d.get("peak") or 0))
                self.rate = d.get("rate") or self.rate
                self.measured_rate = d.get("measured_rate")
            elif ev == "error":
                self._fail(d.get("message") or "tapcap failed")
        self.proc.wait()
        self._done.set()

    def _fail(self, why):
        if self.state not in ("failed", "done"):
            self.state, self.reason = "failed", why
            self._stop()

    def _stop(self):
        if self.proc.poll() is None:
            try:
                self.proc.send_signal(signal.SIGTERM)
            except Exception:
                pass

    def feed(self, r):
        """A new reading.  Returns False once the recording is over."""
        if self.state in ("failed", "done"):
            return False
        if r is None or r.track.key != self.track.key:
            return False                               # moved on: finish()
        if not r.playing:
            self._fail("paused")
            return False
        at0, p0 = self.marks[0]
        expect = p0 + (r.at - at0)
        if abs(r.position - expect) > JUMP_S:
            self._fail("jumped %+.1fs (seek or skip)" % (r.position - expect))
            return False
        self.marks.append((r.at, r.position))
        return True

    def position_at(self, up):
        """Track position at uptime `up`, from the readings (least squares
        would be overkill: they lie on a line of slope 1 by construction,
        and the median offset shrugs off one late reading)."""
        offs = sorted(p - a for a, p in self.marks)
        return up + offs[len(offs) // 2]

    def finish(self, timeout=5.0):
        """Stop recording.  Returns (ok, reason, align_s)."""
        self._stop()
        self._done.wait(timeout)
        if self.state == "failed":
            self.discard()
            return False, self.reason, None
        if self.first_ns is None or not self.rate:
            self.discard()
            return False, "no audio arrived (is Spotify playing on this Mac?)", None
        start = self.position_at(self.first_ns / 1e9)
        length = self.frames / float(self.rate)
        dur = float(self.track.get("duration") or 0)
        why = None
        mr = self.measured_rate
        if mr and abs(mr / float(self.rate) - 1.0) > 0.01:
            # The file's length would be wrong by that much, and so would
            # every beat in it.  An output device that changed rate
            # mid-song (headphones connecting) does this.
            why = "sample rate moved (%.0f Hz measured, %.0f labelled)" % (mr, self.rate)
        elif self.peak < SILENT_PEAK:
            why = ("silent -- allow System Audio Recording for mau5home in "
                   "System Settings > Privacy & Security")
        elif start > START_WITHIN_S:
            why = "started %.1fs in (needs the song from the top)" % start
        elif dur and start + length < dur - END_WITHIN_S:
            why = "stopped at %.0fs of %.0fs" % (start + length, dur)
        if why:
            self.discard()
            self.state, self.reason = "failed", why
            return False, why, None
        self.state = "done"
        return True, None, start

    def discard(self):
        try:
            os.remove(self.wav)
        except OSError:
            pass


# ---------------------------------------------------------------------------
# building

def art_palettes(url, n=2):
    """Two pairs of colours from the cover, saturated enough to read on LEDs."""
    if not url:
        return None
    try:
        import io
        import colorsys
        from PIL import Image
        with urllib.request.urlopen(url, timeout=10) as r:
            im = Image.open(io.BytesIO(r.read())).convert("RGB").resize((64, 64))
        q = im.quantize(colors=16, method=Image.Quantize.MEDIANCUT)
        pal = q.getpalette()[:48]
        counts = sorted(q.getcolors(), reverse=True)
        cols = []
        for cnt, idx in counts:
            rr, gg, bb = pal[idx * 3: idx * 3 + 3]
            h, l, s = colorsys.rgb_to_hls(rr / 255.0, gg / 255.0, bb / 255.0)
            if s < 0.25 or l < 0.12 or l > 0.92:
                continue                     # greys, black, white: no colour on an LED
            # Full brightness, strong saturation: the guard sets the level.
            r2, g2, b2 = colorsys.hls_to_rgb(h, 0.5, max(s, 0.75))
            c = (int(r2 * 255), int(g2 * 255), int(b2 * 255))
            if all(sum(abs(a - b) for a, b in zip(c, o)) > 120 for o in cols):
                cols.append(c)
        if len(cols) < 2:
            return None
        pals = [[cols[0], cols[1]]]
        if len(cols) >= 3:
            pals.append([cols[2], cols[0]])
            pals.append([cols[1], cols[2]])
        return pals[:max(n, 1) + 1]
    except Exception:
        return None


def build(rec, meta, align_s):
    """Recording -> learned show.  Runs in its own process (see main)."""
    import mau5show
    os.makedirs(LEARNED, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)
    base = safe_base(meta)
    tmp = tempfile.mkdtemp(prefix="mau5learn", dir=WORK)
    try:
        wav = os.path.join(tmp, base + ".wav")
        # Mono, 16-bit, 22.05 kHz: what mau5song reads without decoding
        # (and so without leaving a decoded copy in .mau5cache).  Padded
        # by where the track already was at the first sample, so t = 0 is
        # the top of the track.
        af = ("adelay=%d:all=1" % round(align_s * 1000) if align_s > 0
              else "atrim=start=%.4f" % -align_s)
        # Spotify's own volume slider scales what the tap hears.  The
        # analysis reads relative levels, but at 16 bits a song recorded
        # at a fifth of full scale has lost two bits of its quiet parts,
        # so bring the peak back up to near full scale first.
        peak = float(meta.get("_peak") or 0)
        if 0.001 < peak < 0.8:
            af += ",volume=%.3f" % min(0.9 / peak, 60.0)
        dur = float(meta.get("duration") or 0)
        cut = ["-t", "%.3f" % dur] if dur else []     # not the next song's first beat
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", rec, "-af", af,
                        "-ac", "1", "-ar", "22050", "-sample_fmt", "s16"] + cut + [wav],
                       check=True)
        if meta.get("_keep"):
            # A song headed for a hand-made show needs its audio: the grid
            # is checked by folding it, the marks against its spectrogram.
            # Same alignment, full quality, kept privately (data/home is
            # gitignored) until `promote` moves it beside the show.
            os.makedirs(AUDIO, exist_ok=True)
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", rec, "-af", af]
                           + cut + ["-c:a", "libmp3lame", "-q:a", "2",
                                    os.path.join(AUDIO, base + ".mp3")], check=True)
        out = os.path.join(LEARNED, base + ".json")
        show, _ = mau5show.build(wav, out=out, palettes=art_palettes(meta.get("art")))
        # build() puts the analysis in shows/; a learned song's belongs
        # beside its show, out of the repository.
        src = os.path.join(mau5show.SHOWS, show["analysis"])
        dst = os.path.join(LEARNED, base + ".analysis.npz")
        shutil.move(src, dst)
        show["analysis"] = os.path.relpath(dst, mau5show.SHOWS)
        show["track"] = os.path.relpath(os.path.join(LEARNED, base + ".wav"), HERE)
        show["meta"] = {"spotify_id": meta.get("id"), "title": meta.get("title"),
                        "artists": meta.get("artists"),
                        "artist": ", ".join(meta.get("artists") or []),
                        "album": meta.get("album"), "art": meta.get("art"),
                        "learned": time.strftime("%Y-%m-%dT%H:%M:%S"),
                        "align_s": round(align_s, 4), "how": "tapcap"}
        with open(out, "w") as f:
            json.dump(show, f, indent=1)
        return out, show
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        try:
            os.remove(rec)
        except OSError:
            pass


def build_async(rec, track, align_s, done, peak=None):
    """Run build() in a child process; call done(ok, msg, show_path)."""
    os.makedirs(WORK, exist_ok=True)
    meta_path = rec + ".meta.json"
    with open(meta_path, "w") as f:
        json.dump(dict(track, _peak=peak), f)

    def run():
        try:
            p = subprocess.run([sys.executable, os.path.abspath(__file__), "build", rec,
                                "--meta", meta_path, "--align", "%.4f" % align_s],
                               capture_output=True, text=True, timeout=900, cwd=HERE)
            last = (p.stdout.strip().splitlines() or [""])[-1]
            if p.returncode == 0 and last.startswith("{"):
                d = json.loads(last)
                done(True, "bpm %.1f, %d cues" % (d["bpm"], d["cues"]), d["path"])
            else:
                err = (p.stderr.strip().splitlines() or ["build failed"])[-1]
                done(False, err[:200], None)
        except Exception as e:
            done(False, "%s: %s" % (type(e).__name__, e), None)
        finally:
            for f in (meta_path, rec):
                try:
                    os.remove(f)
                except OSError:
                    pass

    threading.Thread(target=run, daemon=True).start()


# ---------------------------------------------------------------------------
# The learn queue: play songs on this Mac, muted, and learn each one

class Muter:
    """A tap that records nothing and holds Spotify silent while it lives."""

    def __init__(self, bin_path=None, bundle="com.spotify.client"):
        self.proc = subprocess.Popen(
            [bin_path or ensure_tapcap(), "/dev/null", "--bundle", bundle,
             "--discard", "--mute", "--seconds", "172800"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1)
        self.ok = None
        self.error = None
        first = self.proc.stdout.readline()       # "started", or an error
        try:
            d = json.loads(first)
        except ValueError:
            d = {"event": "error", "message": first.strip() or "tapcap said nothing"}
        if d.get("event") == "started":
            self.ok = True
            threading.Thread(target=self._drain, daemon=True).start()
        else:
            self.ok, self.error = False, d.get("message")
            self.proc.wait(2)

    def _drain(self):
        for _ in self.proc.stdout:
            pass

    def alive(self):
        return bool(self.ok) and self.proc.poll() is None

    def stop(self):
        if self.proc.poll() is None:
            self.proc.send_signal(signal.SIGTERM)
            try:
                self.proc.wait(3)
            except Exception:
                self.proc.kill()


def has_audio(t):
    return os.path.exists(os.path.join(AUDIO, safe_base(t) + ".mp3"))


def needs_learning(lib, t):
    """No show yet; or a top song (marked _keep) learned without its audio."""
    s = lib.show_for(t)
    if s is None:
        return True
    return bool(t.get("_keep")) and s["tier"] == "auto" and s["learned"] and not has_audio(t)


def keep_keys(lib, n=None):
    """The songs whose audio is worth keeping: the top of the candidates."""
    return {r["key"] for r in lib.candidates(limit=n or KEEP_TOP)}


def queue_order(lib):
    """Songs to learn, most deserving first: the ranked candidates, then the
    rest of the top lists and Liked Songs by rank.  Skips songs that have a
    show (a top song learned without its audio comes back once for it),
    local files, and songs that already failed twice."""
    out, seen = [], set()
    keep = keep_keys(lib)

    def add(t):
        k = t.key
        if k in seen or not str(t.get("id", "")).startswith("spotify:track:"):
            return
        seen.add(k)
        e = lib.doc["tracks"].get(k, {})
        if e.get("learn_failures", 0) >= 2:
            return
        if k in keep:
            t["_keep"] = True
        if not needs_learning(lib, t):
            return
        out.append(t)
    for r in lib.candidates():
        add(NP.Track(id=r["key"], title=r["title"], artists=r["artists"] or [],
                     duration=r["duration"], art=r.get("art")))
    for key in ("top_month", "top_6mo", "top_year", "liked"):
        for t in NP.load_list(key)[1]:
            add(t)
    return out


class LearnQueue:
    """Drives Spotify on this Mac through a list of songs, muted.

    mau5home owns the recording (its Capture, started when the queue's
    song comes on at the top) and tells the queue how it went.  Anything
    that looks like a person -- a pause, a skip, another song -- stops the
    queue and hands Spotify back; so does losing the mute, so music never
    plays out loud on the queue's account.
    """

    PLAY_TIMEOUT_S = 12.0
    # reasons a recording failed that mean somebody took over Spotify
    TAKEOVER = ("paused", "jumped", "stopped at", "no audio arrived")

    def __init__(self, app, lib, note, bin_path=None):
        self.app, self.lib, self.note, self.bin = app, lib, note, bin_path
        self.state = "idle"            # idle | running | stopped | done
        self.reason = None
        self.todo, self.head = [], None
        self.done, self.failed = [], []
        self.muter = None
        self.requested_at = None
        self.retries = 0
        self.started = None

    @property
    def running(self):
        return self.state == "running"

    def start(self, tracks=None):
        if self.running:
            return
        self.todo = list(tracks if tracks is not None else queue_order(self.lib))
        self.done, self.failed, self.reason = [], [], None
        if not self.todo:
            self.state, self.reason = "done", "every song in the lists already has a show"
            return
        self.muter = Muter(self.bin)
        if not self.muter.ok:
            # Spotify has no audio process until it has played something
            # since it launched.  Bring one into being at volume 0, mute
            # it, then put the volume back.
            vol = None
            try:
                vol = self.app.volume()
                self.app.volume(0)
                self.app.play(self.todo[0]["id"])
                for _ in range(12):
                    time.sleep(0.5)
                    self.muter = Muter(self.bin)
                    if self.muter.ok:
                        break
            finally:
                if vol is not None:
                    try:
                        if not (self.muter and self.muter.ok):
                            self.app.pause()
                        self.app.volume(vol)
                    except Exception:
                        pass
            if not self.muter.ok:
                self.state, self.reason = "stopped", "could not mute Spotify: %s" % self.muter.error
                self.note("learn queue: " + self.reason)
                return
        self.state, self.started = "running", time.time()
        self.note("learn queue: %d songs, Spotify muted on this Mac" % len(self.todo))
        self._next()

    def _next(self):
        while self.todo:
            t = self.todo.pop(0)
            if not needs_learning(self.lib, t):
                continue
            self.head, self.retries = t, 0
            self._play()
            return
        self._finish("done", "every song in the queue is learned")

    def _play(self):
        try:
            self.app.play(self.head["id"])
            self.requested_at = time.time()
        except Exception as e:
            self._finish("stopped", "Spotify would not play: %s" % e)

    def _finish(self, state, why):
        self.state, self.reason, self.head = state, why, None
        try:
            self.app.pause()
        except Exception:
            pass
        if self.muter:
            self.muter.stop()
            self.muter = None
        self.note("learn queue %s: %s (%d learned, %d failed)"
                  % (state, why, len(self.done), len(self.failed)))

    def stop(self, why="stopped from the page"):
        if self.running:
            self._finish("stopped", why)

    def is_head(self, r):
        return (self.running and self.head is not None and r is not None
                and r.track.key == self.head.key)

    def tick(self, r, capturing):
        if not self.running:
            return
        if self.muter is None or not self.muter.alive():
            self._finish("stopped", "lost the mute (did Spotify quit?)")
            return
        if capturing:
            return
        if self.requested_at is not None:
            if self.is_head(r) and r.playing:
                if r.position > START_WITHIN_S - 1.0:
                    self._play()                    # came on part way: again
                else:
                    self.requested_at = None        # mau5home starts recording
                return
            if time.time() - self.requested_at > self.PLAY_TIMEOUT_S:
                if self.retries < 1:
                    self.retries += 1
                    self._play()
                else:
                    self._fail(self.head, "would not play")
            return

    def recorded(self, track, ok, why):
        """mau5home's recording of the queue's song has ended."""
        if not self.running or self.head is None or track.key != self.head.key:
            return
        if ok:
            self.done.append(track.label())
            self._next()
            return
        if why and why.startswith("silent"):
            self._finish("stopped", why)
            return
        if why and why.startswith(self.TAKEOVER):
            self._finish("stopped", "you took over Spotify (%s)" % why)
            return
        self._fail(track, why)

    def _fail(self, track, why):
        self.failed.append("%s (%s)" % (track.label(), why))
        e = self.lib.entry(track)
        e["learn_failures"] = e.get("learn_failures", 0) + 1
        self.lib.save()
        self._next()

    def status(self):
        return {"state": self.state, "reason": self.reason,
                "head": self.head.label() if self.head else None,
                "left": len(self.todo) + (1 if self.head else 0),
                "done": len(self.done), "failed": len(self.failed),
                "recent": (self.done[-5:])[::-1], "failures": self.failed[-5:][::-1],
                "minutes_left": round(sum(float(t.get("duration") or 240) for t in self.todo) / 60.0
                                      + (float(self.head.get("duration") or 240) / 60.0
                                         if self.head else 0), 0)}


def promote(base):
    """Move a learned song beside the hand-made ones: shows/<base>.json,
    .analysis.npz and (gitignored) .mp3, so tools/showkit works on it."""
    import mau5show
    src = os.path.join(LEARNED, base + ".json")
    mp3 = os.path.join(AUDIO, base + ".mp3")
    if not os.path.exists(src):
        raise SystemExit("no learned show %r in %s" % (base, LEARNED))
    if not os.path.exists(mp3):
        raise SystemExit("no kept audio for %r: it needs a learn with its audio kept" % base)
    show = json.load(open(src))
    npz = os.path.join(mau5show.SHOWS, show["analysis"])
    shutil.move(npz, os.path.join(mau5show.SHOWS, base + ".analysis.npz"))
    shutil.move(mp3, os.path.join(mau5show.SHOWS, base + ".mp3"))
    show["analysis"] = base + ".analysis.npz"
    show["track"] = base + ".mp3"
    with open(os.path.join(mau5show.SHOWS, base + ".json"), "w") as f:
        json.dump(show, f, indent=1)
    os.remove(src)
    print("  promoted: shows/%s.{json,analysis.npz,mp3}" % base)


def selftest():
    """Record four seconds of a muted afplay, to prove the tap works here."""
    mp3 = next((os.path.join(HERE, f) for f in sorted(os.listdir(HERE)) if f.endswith(".mp3")),
               None)
    if not mp3:
        raise SystemExit("  needs an mp3 in the repo folder to play")
    tc = ensure_tapcap()
    ap = subprocess.Popen(["afplay", "-v", "0.02", mp3])
    try:
        time.sleep(1.5)
        out = os.path.join(tempfile.mkdtemp(), "t.wav")
        p = subprocess.run([tc, out, "--pid", str(ap.pid), "--seconds", "4", "--mute"],
                           capture_output=True, text=True, timeout=20)
        print(p.stdout.strip())
        ok = '"done"' in p.stdout
        print("  tap works" if ok else "  tap FAILED")
        return 0 if ok else 1
    finally:
        ap.terminate()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("rec"); b.add_argument("--meta", required=True)
    b.add_argument("--align", type=float, default=0.0)
    sub.add_parser("test")
    pr = sub.add_parser("promote"); pr.add_argument("base")
    a = ap.parse_args(argv)
    if a.cmd == "test":
        sys.exit(selftest())
    if a.cmd == "promote":
        return promote(a.base)
    with open(a.meta) as f:
        meta = json.load(f)
    path, show = build(a.rec, meta, a.align)
    print(json.dumps({"path": path, "bpm": show["bpm"], "cues": len(show["cues"])}))


if __name__ == "__main__":
    main()
