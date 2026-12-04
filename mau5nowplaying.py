#!/usr/bin/env python3
"""mau5nowplaying -- what is playing, where in it, and on which source.

The helmet on the wall follows whatever music is on, without anyone
starting a show.  For that it needs three things about the music: which
track it is, how far in, and whether it is moving.  Two places can say:

* **Spotify on this Mac**, through its AppleScript dictionary.  One
  long-lived `osascript` reads the player four times a second and prints
  a line each time.  The position comes from the player itself, to the
  millisecond, so this is the clock to trust when the music is coming
  out of this Mac.  It needs no sign-in, only the macOS Automation
  permission for Spotify (asked once).

* **Spotify's Web API** (`/v1/me/player`), for music playing anywhere
  else on the account: the phone, a speaker over Spotify Connect, a
  Sonos group playing Spotify.  It needs a sign-in (`login` below) and
  is coarser, since a reading is a network round trip old.  The same
  sign-in reads the Liked Songs list, which is what mau5home builds
  shows for.

Sonos itself (anything on a Sonos that is not Spotify Connect) is not
here yet; when it is, it is one more source with the same reading().

Every reading carries `at`, the CLOCK_UPTIME_RAW second at which its
position was true.  That is the clock macOS stamps audio buffers with,
so tapcap's recording of a song can be lined up against the position
Spotify reported for it, and mau5home extrapolates from it to now.

    python3 mau5nowplaying.py                  # print what is playing, live
    python3 mau5nowplaying.py login --client-id <id>
    python3 mau5nowplaying.py liked            # fetch the Liked Songs list
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.join(HERE, "data", "home")
WEB_STORE = os.path.join(HOME, "spotify.json")        # gitignored, mode 600
LISTS = os.path.join(HOME, "lists")
LIKED = os.path.join(LISTS, "liked.json")

# The lists the wall builds shows for, in the order the page shows them.
# Spotify's own "most played" comes in three windows: short_term is about
# four weeks, medium_term about six months, long_term about a year -- the
# nearest an app can get to a year's top songs, because the Wrapped
# playlist itself is Spotify's, and since November 2024 Spotify answers
# 404 to new apps for every playlist it made.  A copy saved as one of
# your own playlists is yours, and is read like any other (see
# WRAPPED_NAMES).
TOP_RANGES = (("top_month", "short_term", "Top songs, last 4 weeks"),
              ("top_6mo", "medium_term", "Top songs, last 6 months"),
              ("top_year", "long_term", "Top songs, past year"))
WRAPPED_NAMES = ("your top songs 2026", "top songs 2026", "wrapped 2026", "2026 wrapped")

# The phone's sign-in (mau5spotify) asks for the currently-playing scope
# only.  The wall needs the player on any device and the Liked Songs, and
# keeps its own grant so neither side rotates the other's token dead.
WEB_SCOPE = ("user-read-playback-state user-read-currently-playing "
             "user-library-read user-read-recently-played user-top-read "
             "playlist-read-private")
API = "https://api.spotify.com/v1"


def uptime():
    """Seconds on the clock audio buffers are stamped with."""
    return time.clock_gettime_ns(time.CLOCK_UPTIME_RAW) / 1e9


class Track(dict):
    """id, title, artists (list), album, duration (s), art (url or None)."""

    @property
    def key(self):
        return self.get("id") or ("%s|%s" % (self.get("title"), ",".join(self.get("artists", []))))

    def label(self):
        return "%s - %s" % (", ".join(self.get("artists") or ["?"]), self.get("title") or "?")


class Reading:
    __slots__ = ("track", "position", "playing", "at", "source", "device", "volume")

    def __init__(self, track, position, playing, at, source, device=None, volume=None):
        self.track, self.position, self.playing = track, float(position), bool(playing)
        self.at, self.source, self.device, self.volume = at, source, device, volume

    def now(self, t=None):
        """The position extrapolated to `t` (uptime seconds), or now."""
        t = uptime() if t is None else t
        if not self.playing:
            return self.position
        return self.position + max(0.0, t - self.at)

    def age(self):
        return uptime() - self.at

    def as_dict(self):
        return {"track": dict(self.track) if self.track else None,
                "position": round(self.now(), 2), "playing": self.playing,
                "source": self.source, "device": self.device,
                "volume": self.volume}


# ---------------------------------------------------------------------------
# Spotify on this Mac

_JXA = r"""
ObjC.import('Foundation');
var out = $.NSFileHandle.fileHandleWithStandardOutput;
function put(o) { out.writeData($(JSON.stringify(o) + "\n").dataUsingEncoding($.NSUTF8StringEncoding)); }
var se = Application('System Events');
var sp = null;
while (true) {
  try {
    // running() does not launch it; asking anything else of a Spotify
    // that is not running would.
    if (!Application('Spotify').running()) { put({running: false}); sp = null; }
    else {
      sp = sp || Application('Spotify');
      var st = sp.playerState();
      if (st === 'stopped') { put({running: true, state: st}); }
      else {
        var t = sp.currentTrack;
        put({running: true, state: st, pos: sp.playerPosition(), id: t.id(),
             name: t.name(), artist: t.artist(), album: t.album(),
             dur: t.duration(), art: t.artworkUrl(), vol: sp.soundVolume()});
      }
    }
  } catch (e) { put({error: String(e)}); sp = null; }
  delay(%(period)s);
}
"""


class SpotifyApp:
    """Spotify's own player on this Mac, read four times a second."""

    name = "mac"

    def __init__(self, period=0.25):
        self.period = period
        self.latest = None          # Reading, or None
        self.running = False
        self.error = None
        self.stop = False
        self._proc = None
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        while not self.stop:
            try:
                self._proc = subprocess.Popen(
                    ["osascript", "-l", "JavaScript", "-e", _JXA % {"period": self.period}],
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)
                for line in self._proc.stdout:
                    if self.stop:
                        break
                    # Stamped on arrival.  The JXA side cannot read this
                    # clock, and a line takes well under a millisecond
                    # down the pipe; the Apple Event before it is the
                    # few-millisecond part, and is not knowable.
                    at = uptime()
                    try:
                        d = json.loads(line)
                    except ValueError:
                        continue
                    self._take(d, at)
                err = self._proc.stderr.read() if self._proc.stderr else ""
                if err.strip():
                    self.error = err.strip().splitlines()[-1][:200]
            except Exception as e:                      # osascript missing etc.
                self.error = "%s: %s" % (type(e).__name__, e)
            self.latest = None
            time.sleep(3.0)

    def _take(self, d, at):
        if "error" in d:
            # -1743: the user has not allowed Automation of Spotify.
            self.error = d["error"][:200]
            self.latest = None
            return
        self.error = None
        self.running = bool(d.get("running"))
        if not self.running or d.get("state") in (None, "stopped") or not d.get("id"):
            self.latest = None
            return
        tr = Track(id=d["id"], title=d.get("name") or "",
                   artists=[a.strip() for a in (d.get("artist") or "").split(",") if a.strip()],
                   album=d.get("album"), duration=(d.get("dur") or 0) / 1000.0,
                   art=d.get("art"))
        self.latest = Reading(tr, d.get("pos") or 0.0, d.get("state") == "playing", at,
                              self.name, device="this Mac", volume=d.get("vol"))

    def reading(self):
        r = self.latest
        if r is not None and r.age() > 3.0:      # the loop has stalled
            return None
        return r

    # -- control, for mau5learn's queue only ------------------------------
    @staticmethod
    def _tell(script):
        p = subprocess.run(["osascript", "-e", 'tell application "Spotify" to ' + script],
                           capture_output=True, text=True, timeout=10)
        if p.returncode != 0:
            raise RuntimeError((p.stderr or "osascript failed").strip()[:200])
        return p.stdout.strip()

    def play(self, uri):
        if not str(uri).startswith("spotify:track:"):
            raise ValueError("not a Spotify track: %r" % uri)
        self._tell('play track "%s"' % uri)

    def pause(self):
        self._tell("pause")

    def volume(self, v=None):
        if v is None:
            return int(float(self._tell("sound volume")))
        self._tell("set sound volume to %d" % int(v))

    def close(self):
        self.stop = True
        if self._proc:
            try:
                self._proc.terminate()
            except Exception:
                pass


# ---------------------------------------------------------------------------
# Spotify's Web API

def _read_store():
    try:
        with open(WEB_STORE) as f:
            return json.load(f)
    except (ValueError, OSError):
        return {}


def _write_store(doc):
    os.makedirs(HOME, exist_ok=True)
    tmp = WEB_STORE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(doc, f, indent=1)
    os.chmod(tmp, 0o600)
    os.replace(tmp, WEB_STORE)


def login(client_id):
    """Sign this Mac in with the scopes the wall needs, and keep the grant."""
    import mau5spotify
    tok = mau5spotify.login(client_id, store=False, scope=WEB_SCOPE)
    _write_store({"client_id": client_id, "refresh_token": tok["refresh_token"],
                  "scope": tok.get("scope", WEB_SCOPE)})
    print("  saved %s  (mode 600, and gitignored)" % WEB_STORE)


class SpotifyWeb:
    """The account's player, wherever it is playing.  Polled."""

    name = "spotify"

    def __init__(self, fast=1.5, slow=6.0):
        self.fast, self.slow = fast, slow
        self.doc = _read_store()
        self.access, self.expires = None, 0.0
        self.latest = None
        self.error = None
        self.stop = False
        self.backoff_until = 0.0
        self._lock = threading.Lock()
        self._started = False
        if self.connected:
            self._start()
        else:
            # Signing in happens in another process (`login`), usually
            # while the hub is already running.  Watch for the store
            # rather than needing a restart.
            threading.Thread(target=self._await_login, daemon=True).start()

    def _start(self):
        if not self._started:
            self._started = True
            threading.Thread(target=self._run, daemon=True).start()

    def _await_login(self):
        while not self.stop and not self.connected:
            time.sleep(5.0)
            doc = _read_store()
            if doc.get("refresh_token"):
                self.doc = doc
                self._start()

    @property
    def connected(self):
        return bool(self.doc.get("refresh_token"))

    def _token(self):
        with self._lock:
            if self.access and time.time() < self.expires - 60:
                return self.access
            import mau5spotify
            tok = mau5spotify._post_form(mau5spotify.TOKEN, {
                "grant_type": "refresh_token", "client_id": self.doc["client_id"],
                "refresh_token": self.doc["refresh_token"]})
            self.access = tok["access_token"]
            self.expires = time.time() + float(tok.get("expires_in", 3600))
            # PKCE refresh tokens rotate; the old one stops working.
            if tok.get("refresh_token") and tok["refresh_token"] != self.doc["refresh_token"]:
                self.doc["refresh_token"] = tok["refresh_token"]
                _write_store(self.doc)
            return self.access

    def get(self, path, params=None):
        url = API + path + ("?" + urllib.parse.urlencode(params) if params else "")
        req = urllib.request.Request(url, headers={"Authorization": "Bearer " + self._token()})
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                if r.status == 204:
                    return None
                body = r.read()
                return json.loads(body) if body else None
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = float(e.headers.get("Retry-After") or 5)
                self.backoff_until = time.time() + wait
            if e.code == 401:
                self.access = None
            raise

    def _run(self):
        while not self.stop:
            wait = self.slow
            try:
                if time.time() < self.backoff_until:
                    time.sleep(self.backoff_until - time.time())
                t0 = uptime()
                d = self.get("/me/player", {"additional_types": "episode"})
                t1 = uptime()
                self.error = None
                if not d or not d.get("item"):
                    self.latest = None
                else:
                    it = d["item"]
                    imgs = (it.get("album") or {}).get("images") or []
                    tr = Track(id=it.get("uri"), title=it.get("name") or "",
                               artists=[a["name"] for a in it.get("artists") or []],
                               album=(it.get("album") or {}).get("name"),
                               duration=(it.get("duration_ms") or 0) / 1000.0,
                               art=imgs[0]["url"] if imgs else None)
                    dev = d.get("device") or {}
                    self.latest = Reading(tr, (d.get("progress_ms") or 0) / 1000.0,
                                          d.get("is_playing"), (t0 + t1) / 2.0, self.name,
                                          device=dev.get("name"),
                                          volume=dev.get("volume_percent"))
                    if self.latest.playing:
                        wait = self.fast
            except Exception as e:
                self.error = "%s: %s" % (type(e).__name__, str(e)[:160])
                wait = max(wait, 10.0)
            time.sleep(wait)

    def reading(self):
        r = self.latest
        if r is not None and r.age() > 20.0:
            return None
        return r

    def missing_scopes(self):
        have = set((self.doc.get("scope") or "").split())
        return [x for x in WEB_SCOPE.split() if x not in have]

    @staticmethod
    def _track(it, **extra):
        imgs = (it.get("album") or {}).get("images") or []
        return Track(id=it["uri"], title=it.get("name") or "",
                     artists=[a["name"] for a in it.get("artists") or []],
                     album=(it.get("album") or {}).get("name"),
                     duration=(it.get("duration_ms") or 0) / 1000.0,
                     art=imgs[-1]["url"] if imgs else None, **extra)

    def _paged(self, path, params, pick, progress=None, cap=None):
        out = []
        params = dict(params, offset=0)
        while True:
            d = self.get(path, params) or {}
            for row in d.get("items") or []:
                t = pick(row)
                if t is not None:
                    out.append(t)
            if progress:
                progress(len(out), d.get("total"))
            if not d.get("next") or (cap and len(out) >= cap):
                break
            params["offset"] += params["limit"]
        return out

    def liked(self, progress=None):
        """Every track in Liked Songs, newest first."""
        def pick(row):
            it = row.get("track") or {}
            return self._track(it, added=row.get("added_at")) if it.get("uri") else None
        out = self._paged("/me/tracks", {"limit": 50}, pick, progress)
        save_list("liked", "Liked Songs", out)
        return out

    def top(self, key, time_range, name):
        """Spotify's most-played for one window, ranked (at most 100)."""
        def pick(it):
            return self._track(it) if it.get("uri") else None
        out = self._paged("/me/top/tracks", {"limit": 50, "time_range": time_range},
                          pick, cap=100)
        for i, t in enumerate(out):
            t["rank"] = i + 1
        save_list(key, name, out)
        return out

    def playlists(self):
        """Your own playlists (and ones you follow): id, name, tracks."""
        def pick(pl):
            if not pl or not pl.get("id"):
                return None
            return {"id": pl["id"], "name": pl.get("name") or "",
                    "tracks": (pl.get("tracks") or {}).get("total"),
                    "owner": (pl.get("owner") or {}).get("display_name")}
        return self._paged("/me/playlists", {"limit": 50}, pick)

    def playlist(self, pid, name):
        def pick(row):
            it = row.get("track") or row.get("item") or {}
            if not it.get("uri", "").startswith("spotify:track:"):
                return None
            return self._track(it)
        # /items is the newer name for /tracks; ask for it first and fall
        # back, so either side of Spotify's rename works.
        q = urllib.parse.quote(pid)
        try:
            out = self._paged("/playlists/%s/items" % q, {"limit": 100}, pick)
        except urllib.error.HTTPError as e:
            if e.code not in (403, 404):
                raise
            out = self._paged("/playlists/%s/tracks" % q, {"limit": 100}, pick)
        for i, t in enumerate(out):
            t["rank"] = i + 1
        save_list("playlist_" + pid, name, out)
        return out

    def fetch_lists(self, progress=None):
        """Liked Songs, the three top windows, and a saved Wrapped 2026.

        Returns {key: count}.  A list that fails says why and the rest
        still come in."""
        got, errors = {}, {}

        def step(key, fn):
            try:
                got[key] = len(fn())
            except Exception as e:
                errors[key] = "%s: %s" % (type(e).__name__, str(e)[:120])
            if progress:
                progress(key, got, errors)
        step("liked", self.liked)
        for key, rng, name in TOP_RANGES:
            step(key, lambda k=key, r=rng, n=name: self.top(k, r, n))
        try:
            pls = self.playlists()
        except Exception as e:
            pls = []
            errors["playlists"] = "%s: %s" % (type(e).__name__, str(e)[:120])
        for pl in pls:
            if pl["name"].strip().lower() in WRAPPED_NAMES:
                step("playlist_" + pl["id"],
                     lambda p=pl: self.playlist(p["id"], p["name"]))
        return got, errors

    def close(self):
        self.stop = True


def save_list(key, name, tracks):
    os.makedirs(LISTS, exist_ok=True)
    path = os.path.join(LISTS, key + ".json")
    with open(path + ".tmp", "w") as f:
        json.dump({"key": key, "name": name, "fetched": time.strftime("%Y-%m-%dT%H:%M:%S"),
                   "tracks": tracks}, f, indent=0)
    os.replace(path + ".tmp", path)


def load_list(key):
    try:
        with open(os.path.join(LISTS, key + ".json")) as f:
            d = json.load(f)
        return d.get("name") or key, [Track(t) for t in d.get("tracks", [])], d.get("fetched")
    except (ValueError, OSError):
        return None, [], None


def lists():
    """[(key, name, count, fetched)] for every list fetched, page order."""
    order = ["liked"] + [k for k, _, _ in TOP_RANGES]
    keys = []
    if os.path.isdir(LISTS):
        keys = [f[:-5] for f in os.listdir(LISTS) if f.endswith(".json")]
    keys.sort(key=lambda k: (order.index(k) if k in order else len(order) if k.startswith("playlist_") else 99, k))
    out = []
    for k in keys:
        name, tracks, fetched = load_list(k)
        if name:
            out.append((k, name, len(tracks), fetched))
    return out


def load_liked():
    return load_list("liked")[1]


# ---------------------------------------------------------------------------

class NowPlaying:
    """One answer from several sources.

    This Mac's player wins whenever it is playing, because its clock is
    the precise one, and when Spotify plays here the Web API reports the
    very same track a network trip late.  Otherwise whichever source is
    playing; otherwise whichever is paused, so a pause holds the show
    where it stopped instead of dropping it.
    """

    def __init__(self, sources):
        self.sources = list(sources)

    def reading(self):
        rs = [r for r in (s.reading() for s in self.sources) if r is not None]
        for r in rs:
            if r.playing:
                return r
        return rs[0] if rs else None

    def status(self):
        out = {}
        for s in self.sources:
            r = s.reading()
            out[s.name] = {"ok": s.error is None, "error": s.error,
                           "connected": getattr(s, "connected", True),
                           "reading": r.as_dict() if r else None}
        return out

    def close(self):
        for s in self.sources:
            s.close()


def default_sources():
    return [SpotifyApp(), SpotifyWeb()]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=__doc__)
    sub = ap.add_subparsers(dest="cmd")
    lg = sub.add_parser("login"); lg.add_argument("--client-id", required=True)
    sub.add_parser("liked")
    sub.add_parser("lists", help="fetch Liked Songs, top songs and a saved Wrapped 2026")
    a = ap.parse_args(argv)
    if a.cmd == "login":
        login(a.client_id)
        return
    if a.cmd == "lists":
        w = SpotifyWeb()
        w.stop = True
        if not w.connected:
            raise SystemExit("  not signed in: python3 mau5nowplaying.py login --client-id <id>")
        if w.missing_scopes():
            raise SystemExit("  signed in without %s: sign in again (login)" % ", ".join(w.missing_scopes()))
        got, errors = w.fetch_lists()
        for k, name, n, _ in lists():
            print("  %-34s %4d  %s" % (name, n, errors.get(k, "")))
        for k, e in errors.items():
            print("  %s failed: %s" % (k, e))
        return
    if a.cmd == "liked":
        w = SpotifyWeb()
        w.stop = True
        if not w.connected:
            raise SystemExit("  not signed in: python3 mau5nowplaying.py login --client-id <id>")
        got = w.liked(progress=lambda n, tot: print("\r  %d / %s" % (n, tot), end="", flush=True))
        print("\n  %d liked tracks -> %s" % (len(got), LIKED))
        return
    np_ = NowPlaying(default_sources())
    try:
        while True:
            r = np_.reading()
            if r is None:
                line = "nothing playing"
            else:
                line = "%-7s %-8s %6.2f / %6.1f  %s" % (
                    r.source, "playing" if r.playing else "paused", r.now(),
                    r.track.get("duration", 0), r.track.label())
            print("\r" + line[:110].ljust(110), end="", flush=True)
            time.sleep(0.2)
    except KeyboardInterrupt:
        print()
    finally:
        np_.close()


if __name__ == "__main__":
    main()
