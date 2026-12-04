"""The wall: mau5home, mau5library, mau5learn, mau5nowplaying.

Nothing here needs Spotify, the helmet or the network.  A fake source
stands in for Spotify, the controller runs with no helmet, and the
learner's alignment is checked on a click track made here, so the beat
grid it should find is known exactly.
"""

import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time

import numpy as np

from test_mau5 import eq, ok, skip

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)


class _Src:
    name, error, connected = "mac", None, True

    def __init__(self):
        self.r = None

    def reading(self):
        return self.r

    def close(self):
        pass

    def play(self, title, artists, dur, pos, playing=True):
        import mau5nowplaying as NP
        self.r = NP.Reading(NP.Track(id="spotify:track:" + title.replace(" ", ""), title=title,
                                     artists=artists, duration=dur),
                            pos, playing, NP.uptime(), "mac")


def _hub(tmp):
    import mau5ctl, mau5home as H, mau5library as L, mau5nowplaying as NP
    src = _Src()
    lib = L.Library(path=os.path.join(tmp, "lib.json"))
    s = H.load_settings()
    s.update(learn=False, mode="auto", unknown="groove")
    H.save_settings = lambda s: None                      # never the real file
    ctl = mau5ctl.Controller(None, fps=40)
    return H.Hub(ctl, NP.NowPlaying([src]), lib, s), src, ctl


def t_titles_fold_alike():
    import mau5library as L
    eq(L.norm_title("Some Chords - Radio Edit"), L.norm_title("Some Chords (Radio Edit)"))
    eq(L.norm_title("Ghosts 'n' Stuff - Nero Remix"), L.norm_title("Ghosts n Stuff (Nero Remix)"))
    eq(L.norm_title("I Remember (feat. deadmau5)"), L.norm_title("I Remember"))
    ok(L.norm_title("Strobe - Radio Edit") != L.norm_title("Strobe"),
       "an edit is a different song")


def t_tracks_find_their_shows():
    """By title, artist and length; a different edit finds nothing."""
    import mau5library as L
    from mau5nowplaying import Track
    shows = L.scan()
    if not any(s["name"] == "deadmau5 - Strobe.json" for s in shows):
        skip("shipped shows not present")
    cases = [
        ("Some Chords - Radio Edit", ["deadmau5"], 210.5, "deadmau5 - Some Chords (Radio Edit).json"),
        ("Some Chords", ["deadmau5"], 447.0, "deadmau5 - Some Chords.json"),
        ("Strobe", ["deadmau5"], 637.2, "deadmau5 - Strobe.json"),
        ("Strobe - Radio Edit", ["deadmau5"], 212.0, None),
        ("I Remember", ["deadmau5", "Kaskade"], 283.5, "Kaskade feat. deadmau5 - I Remember.json"),
        ("Ghosts 'n' Stuff - Nero Remix", ["deadmau5", "Rob Swire"], 415.0,
         "deadmau5 - Ghosts n Stuff (Nero Remix).json"),
        ("TIKI TIKI - Slowed", ["Someone"], 320.0, "TIKI TIKI - Slowed.json"),
        ("Harder, Better, Faster, Stronger", ["Daft Punk"], 224.0, None),
        ("The Veldt - Radio Edit", ["deadmau5", "Chris James"], 170.1, "deadmau5 - The Veldt.json"),
        # a remix finds its own show, never the original's
        ("The Veldt - Tommy Trash Remix", ["deadmau5"], 412.5,
         "deadmau5 - The Veldt - Tommy Trash Remix.json"),
        ("Strobe - ATTLAS Remix", ["deadmau5", "ATTLAS"], 501.3, None),
        ("Strobe - Radio Edit", ["deadmau5"], 637.0, "deadmau5 - Strobe.json"),
    ]
    for title, artists, dur, want in cases:
        got = L.match(Track(title=title, artists=artists, duration=dur), shows)
        eq(got["name"] if got else None, want, title)


def t_hub_follows_the_music():
    """A matched track plays its show on Spotify's clock, seeks included;
    an unknown one grooves; silence idles."""
    import mau5library as L
    if not any(s["name"] == "deadmau5 - Strobe.json" for s in L.scan()):
        skip("shipped shows not present")
    tmp = tempfile.mkdtemp()
    hub, src, ctl = _hub(tmp)
    try:
        src.play("Strobe", ["deadmau5"], 637.0, 100.0)
        time.sleep(0.8)
        st = hub.state()
        eq(st["look"], "show")
        eq(st["show"]["name"], "deadmau5 - Strobe")
        ok(abs(ctl.now() - 100.8) < 0.3, "clock follows: %.2f" % ctl.now())
        src.play("Strobe", ["deadmau5"], 637.0, 300.0)
        time.sleep(0.4)
        ok(abs(ctl.now() - 300.4) < 0.3, "a seek is jumped to: %.2f" % ctl.now())
        src.play("Strobe", ["deadmau5"], 637.0, 300.5, playing=False)
        time.sleep(0.4)
        t = ctl.now()
        time.sleep(0.4)
        eq(round(ctl.now(), 2), round(t, 2), "a pause holds")
        src.play("Nothing Like It", ["Nobody"], 200.0, 5.0)
        time.sleep(0.5)
        eq(hub.state()["look"], "groove")
        hub.s["idle_after_s"] = 0.2
        src.r = None
        time.sleep(7.0)                                   # past PAUSE_HOLD_S
        eq(hub.state()["look"], "idle")
    finally:
        hub.stop = True
        ctl.stop = True
        shutil.rmtree(tmp, ignore_errors=True)


def t_show_comes_back_after_idle():
    """A pause long enough to idle, then play again: the show, not the idle.

    The loop once only fed the clock while the controller was already in
    show mode, so anything that switched it away -- idling through a long
    pause, a song learned while it played -- left the show unloaded for
    the rest of the track."""
    import mau5home as H, mau5library as L
    if not any(s["name"] == "deadmau5 - Strobe.json" for s in L.scan()):
        skip("shipped shows not present")
    tmp = tempfile.mkdtemp()
    hub, src, ctl = _hub(tmp)
    hold = H.PAUSE_HOLD_S
    H.PAUSE_HOLD_S = 0.2
    try:
        hub.s["idle_after_s"] = 0.2
        src.play("Strobe", ["deadmau5"], 637.0, 50.0)
        time.sleep(0.5)
        eq(hub.state()["look"], "show")
        src.play("Strobe", ["deadmau5"], 637.0, 50.5, playing=False)
        time.sleep(1.0)
        eq(hub.state()["look"], "idle", "a long pause idles")
        src.play("Strobe", ["deadmau5"], 637.0, 50.5)
        time.sleep(0.5)
        eq(hub.state()["look"], "show", "and playing again brings the show back")
        eq(ctl.mode, "show")
        ok(abs(ctl.now() - 51.0) < 0.3, "on the clock: %.2f" % ctl.now())
    finally:
        H.PAUSE_HOLD_S = hold
        hub.stop = True
        ctl.stop = True
        shutil.rmtree(tmp, ignore_errors=True)


def t_plays_are_counted():
    import mau5library as L
    import mau5nowplaying as NP
    from mau5nowplaying import Track
    tmp = tempfile.mkdtemp()
    old = NP.LISTS
    NP.LISTS = os.path.join(tmp, "lists")          # not this Mac's real lists
    try:
        lib = L.Library(path=os.path.join(tmp, "lib.json"))
        tr = Track(id="spotify:track:x", title="X", artists=["Y"], duration=200.0)
        for _ in range(L.CANDIDATE_PLAYS):
            lib.count_play(tr, 190.0, True)
        lib.count_play(tr, 40.0, False)
        e = lib.entry(tr)
        eq((e["plays"], e["full_plays"]), (L.CANDIDATE_PLAYS + 1, L.CANDIDATE_PLAYS))
        eq([c["key"] for c in lib.candidates()], ["spotify:track:x"])
        eq(L.Library(path=os.path.join(tmp, "lib.json")).entry(tr)["plays"],
           L.CANDIDATE_PLAYS + 1, "kept on disk")
    finally:
        NP.LISTS = old
        shutil.rmtree(tmp, ignore_errors=True)


def t_gate_gives_way():
    """Closed, nothing reaches the helmet: no frames, no realtime, no off."""
    import mau5home as H
    calls = []

    class Fake:
        def send(self, *a, **k): calls.append("send")
        def realtime(self, *a, **k): calls.append("realtime")
        def off(self): calls.append("off")
        def _post(self, path, body): calls.append(("post", json.dumps(body, sort_keys=True)))
        count = 622
    g = H.Gate(Fake())
    g.open = False
    g.send(None); g.realtime(True, 255); g.off(); g._post("/json/state", {"on": False})
    eq(calls, [], "a closed gate passes nothing")
    eq(g.count, 622, "everything else still reads through")
    g.open = True
    g.realtime(True, 255)
    arm = json.loads(calls[0][1])
    ok("live" not in arm, "no live override: it never times out (%s)" % arm)
    eq(arm.get("bri"), 255)
    nl = json.loads(calls[1][1])["nl"]
    eq((nl["on"], nl["tbri"]), (True, H.STANDBY_BRI))
    g.off_mode = "standby"
    g.off()
    ok('"ps": %d' % H.STANDBY_PS in calls[-1][1] and '"on": true' in calls[-1][1],
       "standby hands over to the standby preset, not on:false")


def _capture(track_dur=60.0):
    """A Capture with no tapcap behind it, to judge its bookkeeping."""
    import mau5learn as ML, mau5nowplaying as NP, threading
    c = object.__new__(ML.Capture)
    c.track = NP.Track(id="spotify:track:t", title="T", artists=["A"], duration=track_dur)
    c.state, c.reason, c.first_ns, c.frames, c.rate, c.peak = "recording", None, None, 0, 48000, 0.5
    c.measured_rate = None
    c.started = time.time()
    c.wav = os.path.join(tempfile.mkdtemp(), "x.wav")
    c._done = threading.Event(); c._done.set()

    class P:
        def poll(self): return 0
    c.proc = P()
    return c, NP


def t_learning_refuses_a_broken_recording():
    c, NP = _capture()
    c.marks = [(100.0, 1.0)]
    ok(c.feed(NP.Reading(c.track, 2.0, True, 101.0, "mac")), "steady progress continues")
    ok(not c.feed(NP.Reading(c.track, 30.0, True, 102.0, "mac")), "a seek ends it")
    ok(c.reason.startswith("jumped"), c.reason)

    c, NP = _capture()
    c.marks = [(100.0, 1.0)]
    ok(not c.feed(NP.Reading(c.track, 2.0, False, 101.0, "mac")), "a pause ends it")
    eq(c.reason, "paused")

    # Started too late, stopped too early, silent: each refused, and why.
    for first_pos, frames, peak, word in ((9.0, 48000 * 60, 0.5, "started"),
                                          (0.5, 48000 * 30, 0.5, "stopped"),
                                          (0.5, 48000 * 60, 0.0, "silent")):
        c, NP = _capture()
        c.marks = [(100.0, 0.0), (101.0, 1.0)]
        c.first_ns = int((100.0 + first_pos) * 1e9)
        c.frames, c.peak = frames, peak
        good, why, _ = c.finish()
        ok(not good and word in why, "%s: %s" % (word, why))

    # A file labelled 48 kHz that filled at 44.1: refused, not stretched.
    c, NP = _capture()
    c.marks = [(100.0, 0.0), (101.0, 1.0)]
    c.first_ns, c.frames, c.measured_rate = int(100.5e9), 48000 * 60, 44100.0
    good, why, _ = c.finish()
    ok(not good and "sample rate" in why, why)

    c, NP = _capture()
    c.marks = [(100.0, 0.0), (101.0, 1.0), (102.0, 2.02)]
    c.first_ns = int(100.75 * 1e9)
    c.frames = 48000 * 60
    good, why, align = c.finish()
    ok(good, why)
    ok(abs(align - 0.75) < 0.011, "aligned at the track position of the first sample: %s" % align)


def t_learned_show_lands_on_the_beat():
    """A click track recorded from 1.5 s in comes out on its true grid."""
    if not shutil.which("ffmpeg"):
        skip("needs ffmpeg")
    import wave
    import mau5learn as ML
    tmp = tempfile.mkdtemp()
    learned, work = ML.LEARNED, ML.WORK
    ML.LEARNED, ML.WORK = os.path.join(tmp, "shows"), os.path.join(tmp, "work")
    try:
        sr, bpm, dur, start = 48000, 124.0, 75.0, 1.5
        t = np.arange(int(sr * dur)) / sr
        beat = 60.0 / bpm
        a = np.zeros_like(t)
        for k in range(int(dur / beat)):
            i = int(k * beat * sr)
            n = int(0.03 * sr)
            env = np.exp(-np.arange(n) / (0.006 * sr))
            # a kick on every beat, louder on the bar
            a[i:i + n] += (0.9 if k % 4 == 0 else 0.5) * env * np.sin(2 * math.pi * 60 * np.arange(n) / sr)
        rec = a[int(start * sr):]
        path = os.path.join(tmp, "rec.wav")
        with wave.open(path, "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((np.clip(rec, -1, 1) * 32000).astype("<i2").tobytes())
        meta = {"id": "spotify:track:click", "title": "Click", "artists": ["Test"],
                "duration": dur, "_peak": float(np.abs(rec).max())}
        audio = ML.AUDIO
        ML.AUDIO = os.path.join(tmp, "audio")
        try:
            out, show = ML.build(path, dict(meta, _keep=True), start)
        finally:
            ML.AUDIO, kept = audio, os.path.join(tmp, "audio", "Test - Click.mp3")
        ok(os.path.exists(kept), "a top song keeps its audio, as mp3")
        z = np.load(os.path.join(ML.LEARNED, "Test - Click.analysis.npz"))
        ok(abs(float(z["bpm"]) - bpm) < 0.2, "tempo %.2f" % float(z["bpm"]))
        truth = np.arange(0, dur, beat)
        d = [np.min(np.abs(truth - b)) for b in z["beats"][4:-4]]
        ok(np.median(d) < 0.02, "beats within 20 ms of the truth: %.4f" % np.median(d))
        ok(not os.path.exists(path), "the recording is deleted")
        eq(show["meta"]["spotify_id"], "spotify:track:click")
        ok(show["analysis"].startswith(".."), "the analysis lives outside shows/")
    finally:
        ML.LEARNED, ML.WORK = learned, work
        shutil.rmtree(tmp, ignore_errors=True)


def t_cover_colours():
    import mau5learn as ML
    try:
        from PIL import Image
    except ImportError:
        skip("needs pillow")
    tmp = tempfile.mkdtemp()
    try:
        im = Image.new("RGB", (64, 64), (20, 20, 20))
        for x in range(64):
            for y in range(64):
                if x < 32:
                    im.putpixel((x, y), (220, 30, 120))
                elif y < 32:
                    im.putpixel((x, y), (20, 160, 230))
        p = os.path.join(tmp, "a.png")
        im.save(p)
        pals = ML.art_palettes("file://" + p)
        ok(pals and len(pals[0]) == 2, "two colours from a two-colour cover: %s" % pals)
        a, b = pals[0]
        ok(a[0] > a[2] and b[2] > b[0], "pink then blue: %s" % pals[0])
        gray = Image.new("RGB", (64, 64), (128, 128, 128))
        gray.save(p)
        eq(ML.art_palettes("file://" + p), None, "a grey cover gives no palette")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def t_page_routes():
    """The page and its API answer, and a cross-site POST is refused."""
    import threading, urllib.request, urllib.error
    from http.server import ThreadingHTTPServer
    import mau5home as H
    tmp = tempfile.mkdtemp()
    hub, src, ctl = _hub(tmp)

    class Web:
        connected = False
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H.make_handler(hub, Web()))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = "http://127.0.0.1:%d" % srv.server_address[1]
    try:
        page = urllib.request.urlopen(base + "/").read()
        ok(b"mau5" in page, "page served")
        st = json.load(urllib.request.urlopen(base + "/api/state"))
        ok("settings" in st and "helmet" in st, "state")
        eq(len(urllib.request.urlopen(base + "/api/frame").read()), ctl.h.n * 3)
        lib = json.load(urllib.request.urlopen(base + "/api/library"))
        ok("rows" in lib, "library")
        req = urllib.request.Request(base + "/api/settings", data=b'{"brightness":0.5}',
                                     headers={"Content-Type": "application/json"})
        json.load(urllib.request.urlopen(req))
        eq(hub.s["brightness"], 0.5)
        req = urllib.request.Request(base + "/api/settings", data=b'{"brightness":0.9}',
                                     headers={"Content-Type": "application/json",
                                              "Origin": "http://evil.example"})
        try:
            urllib.request.urlopen(req)
            ok(False, "cross-origin POST accepted")
        except urllib.error.HTTPError as e:
            eq(e.code, 403)
        eq(hub.s["brightness"], 0.5, "unchanged by the refused POST")
        req = urllib.request.Request(base + "/api/settings", data=b'{"brightness":7}',
                                     headers={"Content-Type": "application/json"})
        json.load(urllib.request.urlopen(req))
        eq(hub.s["brightness"], 1.0, "brightness never above full")
    finally:
        srv.shutdown()
        hub.stop = True
        ctl.stop = True
        shutil.rmtree(tmp, ignore_errors=True)



def _fake_web(pages):
    """A SpotifyWeb whose get() answers from `pages`: path -> list of items,
    served 50 (or `limit`) at a time with Spotify's next/total."""
    import mau5nowplaying as NP
    w = object.__new__(NP.SpotifyWeb)
    w.doc = {"client_id": "x", "refresh_token": "y", "scope": NP.WEB_SCOPE}
    w.calls = []

    def get(path, params=None):
        w.calls.append((path, dict(params or {})))
        items = pages.get(path)
        if items is None:
            import urllib.error
            raise urllib.error.HTTPError(path, 404, "nope", {}, None)
        off, lim = params.get("offset", 0), params.get("limit", 50)
        chunk = items[off:off + lim]
        return {"items": chunk, "total": len(items),
                "next": "more" if off + lim < len(items) else None}
    w.get = get
    return w


def _it(i):
    return {"uri": "spotify:track:t%d" % i, "name": "Song %d" % i,
            "artists": [{"name": "A%d" % i}], "duration_ms": 200000 + i,
            "album": {"name": "Al", "images": [{"url": "u"}]}}


def t_lists_come_from_spotify():
    """Liked, three top windows and a saved Wrapped copy; ranks kept; the
    Spotify-made Wrapped is not asked for, and one failure stops nothing."""
    import mau5nowplaying as NP
    tmp = tempfile.mkdtemp()
    old = NP.LISTS
    NP.LISTS = tmp
    try:
        pages = {"/me/tracks": [{"track": _it(i), "added_at": "x"} for i in range(120)],
                 "/me/top/tracks": [_it(i) for i in range(130)],
                 "/me/playlists": [{"id": "abc", "name": "Your Top Songs 2026", "tracks": {"total": 3}},
                                   {"id": "zzz", "name": "gym", "tracks": {"total": 9}}],
                 "/playlists/abc/tracks": [{"track": _it(i)} for i in (7, 3, 9)]}
        w = _fake_web(pages)
        got, errors = w.fetch_lists()
        eq(errors, {})
        eq(got["liked"], 120, "every page of Liked Songs")
        eq(got["top_year"], 100, "top lists stop at 100")
        eq(got["playlist_abc"], 3, "the saved Wrapped copy, via /tracks when /items is refused")
        ok("playlist_zzz" not in got, "other playlists are left alone")
        eq([t["rank"] for t in NP.load_list("top_6mo")[1][:3]], [1, 2, 3])
        eq([t["title"] for t in NP.load_list("playlist_abc")[1]], ["Song 7", "Song 3", "Song 9"])
        ranges = [c[1].get("time_range") for c in w.calls if c[0] == "/me/top/tracks"]
        eq(sorted(set(ranges)), ["long_term", "medium_term", "short_term"])
        eq([k for k, *_ in NP.lists()][:4], ["liked", "top_month", "top_6mo", "top_year"])
        del pages["/me/tracks"]
        got, errors = _fake_web(pages).fetch_lists()
        ok("liked" in errors and "top_year" in got, "one list failing leaves the rest")
    finally:
        NP.LISTS = old
        shutil.rmtree(tmp, ignore_errors=True)


def t_most_played_rank_first():
    """Top of the year and played here beats top of the month alone; a
    song with a hand-made show is not a candidate; outside the top 25
    with few plays is not either."""
    import mau5nowplaying as NP, mau5library as L
    tmp = tempfile.mkdtemp()
    old = NP.LISTS
    NP.LISTS = os.path.join(tmp, "lists")
    try:
        T = lambda i, **k: NP.Track(id="spotify:track:c%d" % i, title="Cand %d" % i,
                                    artists=["X"], duration=100.0 + i, **k)
        NP.save_list("top_year", "y", [T(1, rank=1), T(2, rank=30)])
        NP.save_list("top_month", "m", [T(3, rank=1), T(1, rank=10)])
        strobe = NP.Track(id="spotify:track:strobe", title="Strobe", artists=["deadmau5"],
                          duration=637.0, rank=2)
        NP.save_list("top_6mo", "6", [strobe])
        lib = L.Library(path=os.path.join(tmp, "lib.json"))
        for _ in range(2):
            lib.count_play(T(1), 100.0, True)
        for _ in range(L.CANDIDATE_PLAYS):
            lib.count_play(T(4), 100.0, True)
        c = lib.candidates()
        keys = [r["key"] for r in c]
        eq(keys[0], "spotify:track:c1", "year #1 + month #10 + plays here comes first")
        ok("spotify:track:c3" in keys and "spotify:track:c4" in keys, "month #1, and 5 plays here")
        ok("spotify:track:c2" not in keys, "#30 of the year alone does not qualify")
        if any(s["name"] == "deadmau5 - Strobe.json" for s in lib.shows):
            ok("spotify:track:strobe" not in keys, "a hand-made show is already done")
        ok(any("this year" in w for w in c[0]["why"]) and any("full plays" in w for w in c[0]["why"]),
           "says why: %s" % c[0]["why"])
    finally:
        NP.LISTS = old
        shutil.rmtree(tmp, ignore_errors=True)


class _App:
    def __init__(self):
        self.calls = []
    def play(self, uri): self.calls.append(("play", uri))
    def pause(self): self.calls.append(("pause",))
    def volume(self, v=None):
        self.calls.append(("volume", v))
        return 50


class _Muter:
    made = 0
    def __init__(self, *a, **k):
        _Muter.made += 1
        self.ok, self.error, self.dead, self.stopped = True, None, False, False
    def alive(self): return not self.dead
    def stop(self): self.stopped = True


def t_learn_queue_plays_muted_and_hands_back():
    """Plays each song, moves on when its recording ends, and stops --
    pausing Spotify and dropping the mute -- the moment a person takes
    over or the mute is lost."""
    import mau5learn as ML, mau5library as L, mau5nowplaying as NP
    tmp = tempfile.mkdtemp()
    real = ML.Muter
    ML.Muter = _Muter
    try:
        lib = L.Library(path=os.path.join(tmp, "lib.json"))
        notes = []
        T = lambda i: NP.Track(id="spotify:track:q%d" % i, title="Q%d" % i, artists=["Z"],
                               duration=200.0)
        strobe = NP.Track(id="spotify:track:s", title="Strobe", artists=["deadmau5"], duration=637.0)
        app = _App()
        q = ML.LearnQueue(app, lib, notes.append)
        q.start([T(1), strobe, T(2), T(3)])
        eq(q.state, "running")
        eq(app.calls[-1], ("play", "spotify:track:q1"))
        r = lambda t, pos, playing=True: NP.Reading(t, pos, playing, NP.uptime(), "mac")
        q.tick(r(T(1), 0.4), capturing=False)
        eq(q.requested_at, None, "on at the top: mau5home records it")
        ok(q.is_head(r(T(1), 0.4)), "and it is the queue's song")
        q.recorded(T(1), True, None)
        if any(x["name"] == "deadmau5 - Strobe.json" for x in lib.shows):
            eq(app.calls[-1], ("play", "spotify:track:q2"), "a song with a show is skipped")
        q.tick(r(T(2), 9.0), capturing=False)
        eq(app.calls[-1], ("play", "spotify:track:q2"), "came on part way: played again from the top")
        q.recorded(T(2), False, "sample rate moved (44100 Hz measured, 48000 labelled)")
        ok(q.running and app.calls[-1] == ("play", "spotify:track:q3"), "a bad recording skips the song")
        eq(lib.entry(T(2)).get("learn_failures"), 1)
        q.recorded(T(3), False, "paused")
        eq(q.state, "stopped", "a pause is a person: stop")
        eq(app.calls[-1], ("pause",))
        ok("took over" in q.reason, q.reason)

        app2 = _App()
        q2 = ML.LearnQueue(app2, lib, notes.append)
        q2.start([T(4), T(5)])
        q2.muter.dead = True
        q2.tick(r(T(4), 0.2), capturing=True)
        eq(q2.state, "stopped", "no mute, no playing")
        eq(app2.calls[-1], ("pause",))

        app3 = _App()
        q3 = ML.LearnQueue(app3, lib, notes.append)
        q3.PLAY_TIMEOUT_S = -1.0
        q3.start([T(6)])
        q3.tick(None, capturing=False)
        q3.tick(None, capturing=False)
        eq(q3.state, "done", "a song that will not play is given up on")
        eq(len(q3.failed), 1)
    finally:
        ML.Muter = real
        shutil.rmtree(tmp, ignore_errors=True)


def t_manual_survives_a_restart():
    """Manual comes back showing the preset it was showing, not dark."""
    tmp = tempfile.mkdtemp()
    hub, src, ctl = _hub(tmp)
    try:
        hub.manual_preset("wave", {"color": [0, 0, 255]})
        saved = json.loads(json.dumps(hub.s))
    finally:
        hub.stop = True; ctl.stop = True
    hub2, src2, ctl2 = _hub(tmp)
    try:
        hub2.s.update(saved)
        time.sleep(0.4)
        eq((ctl2.mode, ctl2.preset_name), ("preset", "wave"))
        eq(list(ctl2.params.get("color")), [0, 0, 255])
    finally:
        hub2.stop = True; ctl2.stop = True
        shutil.rmtree(tmp, ignore_errors=True)

GROUP = [t_titles_fold_alike, t_tracks_find_their_shows, t_hub_follows_the_music,
         t_show_comes_back_after_idle,
         t_plays_are_counted, t_gate_gives_way, t_learning_refuses_a_broken_recording,
         t_learned_show_lands_on_the_beat, t_cover_colours, t_page_routes,
         t_lists_come_from_spotify, t_most_played_rank_first,
         t_learn_queue_plays_muted_and_hands_back, t_manual_survives_a_restart]
