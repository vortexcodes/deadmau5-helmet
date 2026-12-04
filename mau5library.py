#!/usr/bin/env python3
"""mau5library -- which show belongs to which Spotify track, and how often it plays.

Shows live in two places.  `shows/` holds the ones written for the
helmet by hand (a scene treatment, compiled in) or built from an MP3, and
is committed.  `data/home/shows/` holds the ones mau5home learned from
this Mac's own playback, which are personal (they amount to a listening
history) and are not committed.

A Spotify track is matched to a show once, by title, artist and length,
and the answer is kept by track id in `data/home/library.json` along
with how often it has played.  Length matters: "Strobe" and "Strobe -
Radio Edit" share a title once the edit is stripped, and they are not
the same song on the same grid.  So a title match with the wrong length
is no match, and the radio edit gets learned as a song of its own.

Three tiers, which is how much care a song gets:

    custom    a hand-written scene treatment (shows/scenes/<song>.scene.json)
    auto      a show built from the analysis alone: cue list, palette, beat lock
    none      no show yet; the wall plays its idle look and, if the song is
              playing on this Mac, learns it

A song played often is a candidate for a custom show: `candidates()`.

    python3 mau5library.py                 # the shows and what they match
    python3 mau5library.py coverage        # how much of Liked Songs has a show
"""

from __future__ import annotations

import argparse
import json
import os
import re
import threading
import time
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
SHOWS = os.path.join(HERE, "shows")
HOME = os.path.join(HERE, "data", "home")
LEARNED = os.path.join(HOME, "shows")
STORE = os.path.join(HOME, "library.json")

# Played this often (all the way through, or nearly) and a song is worth
# a show of its own.
CANDIDATE_PLAYS = 5
# In the top this many of any of Spotify's most-played windows, and a song
# is worth one too; the year counts most, the last month least.
TOP_N = 25
TOP_WEIGHT = {"top_month": 4.0, "top_6mo": 6.0, "top_year": 8.0}
TOP_LABEL = {"top_month": "this month", "top_6mo": "6 months", "top_year": "this year"}
# Lengths closer than this are the same recording, near enough.
SAME_LENGTH_S = 3.0

_EDIT_WORDS = r"(radio edit|original mix|extended mix|club mix|edit|remaster(ed)?( \d{4})?|\d{4} remaster(ed)?|mono|stereo)"


def _fold(s):
    s = unicodedata.normalize("NFKD", s or "")
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.lower().replace("&", " and ").replace("’", "'")


def norm_title(t):
    """'Some Chords - Radio Edit' and 'Some Chords (Radio Edit)' alike.

    The suffix stays in -- it names a different edit -- in one spelling.
    A featured artist does not: Spotify puts them in the title as often
    as in the artists.
    """
    t = _fold(t)
    t = re.sub(r"\s*[\(\[]\s*(feat|ft|with)\.?\s[^\)\]]*[\)\]]", "", t)
    t = re.sub(r"\s+-\s+(feat|ft)\.?\s.*$", "", t)
    t = re.sub(r"\s+-\s+(.+)$", r" (\1)", t)              # ' - X' -> ' (X)'
    t = re.sub(r"[\[\]]", lambda m: "(" if m.group() == "[" else ")", t)
    t = t.replace("'", "")
    t = re.sub(r"[^\w\s\(\)]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def base_title(t):
    """norm_title without a trailing edit name: '(radio edit)', '(original mix)'."""
    return re.sub(r"\s*\(" + _EDIT_WORDS + r"\)$", "", norm_title(t)).strip()


def norm_artist(a):
    a = _fold(a)
    a = re.sub(r"[^\w\s]", " ", a)
    return re.sub(r"\s+", " ", a).strip()


def split_name(base):
    """A show's file name, 'Artist - Title', into its two halves."""
    if " - " in base:
        a, t = base.split(" - ", 1)
        return a, t
    return "", base


class ShowInfo(dict):
    """name (file name), path, artist, title, duration, tier, learned."""


def scan():
    """Every show on this machine."""
    out = []
    for root, learned in ((SHOWS, False), (LEARNED, True)):
        if not os.path.isdir(root):
            continue
        for f in sorted(os.listdir(root)):
            if not f.endswith(".json"):
                continue
            p = os.path.join(root, f)
            try:
                d = json.load(open(p))
            except (ValueError, OSError):
                continue
            if "cues" not in d or "duration" not in d:
                continue
            base = f[:-5]
            meta = d.get("meta") or {}
            artist, title = split_name(base)
            out.append(ShowInfo(
                name=f, path=p, learned=learned,
                artist=meta.get("artist") or artist,
                title=meta.get("title") or title,
                spotify_id=meta.get("spotify_id"),
                duration=float(d["duration"]),
                bpm=d.get("bpm"),
                tier="custom" if d.get("scenes") else "auto"))
    return out


def match(track, shows):
    """The show for a Spotify track, or None.  Best first, by evidence."""
    tid = track.get("id")
    for s in shows:
        if tid and s.get("spotify_id") == tid:
            return s
    title = norm_title(track.get("title"))
    whole = norm_title("%s - %s" % (", ".join(track.get("artists") or []), track.get("title")))
    artists = [norm_artist(a) for a in track.get("artists") or []]
    dur = float(track.get("duration") or 0)
    best, best_score = None, 0
    for s in shows:
        st = norm_title(s["title"])
        sa = norm_artist(s["artist"])
        same_title = st == title or norm_title(s["name"][:-5]) in (title, whole)
        dd = abs(s["duration"] - dur) if dur else 99.0
        # 'The Veldt - Radio Edit' on Spotify and an MP3 called 'The Veldt'
        # are the same 170.1 s recording.  Without the edit name the title
        # is weaker evidence, so it needs the length to the second.
        if not same_title and not (dur and base_title(s["title"]) == base_title(track.get("title"))
                                   and dd < 1.0):
            continue
        artist_ok = any(a and (a in sa or sa in a) for a in artists) if sa else False
        if not dur:
            dd = 0.0
        # A title alone is weak evidence; with the length to the second it
        # is strong.  The artist buys a little slack on the length, for a
        # stream with a second more silence at the end than the MP3.
        if dd > (SAME_LENGTH_S * 2 if artist_ok else SAME_LENGTH_S):
            continue
        score = 2 + (2 if artist_ok else 0) + (1 if dd < 1.0 else 0)
        if score > best_score:
            best, best_score = s, score
    return best


class Library:
    """The per-track record: matched show, plays, offset, learning status."""

    def __init__(self, path=STORE):
        self.path = path
        self.lock = threading.RLock()
        try:
            with open(path) as f:
                self.doc = json.load(f)
        except (ValueError, OSError):
            self.doc = {}
        self.doc.setdefault("tracks", {})
        self.refresh()

    def refresh(self):
        with self.lock:
            self.shows = scan()

    def save(self):
        with self.lock:
            os.makedirs(os.path.dirname(self.path), exist_ok=True)
            tmp = self.path + ".tmp"
            with open(tmp, "w") as f:
                json.dump(self.doc, f, indent=1)
            os.replace(tmp, self.path)

    def entry(self, track):
        """The record for a track, made on first sight."""
        with self.lock:
            e = self.doc["tracks"].setdefault(track.key, {})
            for k in ("title", "artists", "album", "duration", "art"):
                if track.get(k) is not None:
                    e[k] = track[k]
            e.setdefault("plays", 0)
            e.setdefault("full_plays", 0)
            e.setdefault("offset_ms", 0)
            return e

    def show_for(self, track):
        """ShowInfo or None.  Remembers a match, and forgets a vanished one."""
        with self.lock:
            e = self.entry(track)
            name = e.get("show")
            if name:
                for s in self.shows:
                    if s["name"] == name and (s["learned"] == bool(e.get("show_learned"))):
                        return s
                e.pop("show", None)              # deleted since
            s = match(track, self.shows)
            if s is not None:
                e["show"], e["show_learned"] = s["name"], s["learned"]
                self.save()
            return s

    def tier(self, track):
        s = self.show_for(track)
        return s["tier"] if s else "none"

    def count_play(self, track, seconds, full):
        with self.lock:
            e = self.entry(track)
            e["plays"] += 1
            if full:
                e["full_plays"] += 1
            e["last_played"] = time.strftime("%Y-%m-%dT%H:%M:%S")
            e["listened_s"] = round(e.get("listened_s", 0) + seconds, 1)
            self.save()

    def set_offset(self, key, ms):
        with self.lock:
            e = self.doc["tracks"].setdefault(key, {})
            e["offset_ms"] = int(max(-2000, min(2000, ms)))
            self.save()
            return e["offset_ms"]

    def set_status(self, track, status, note=None):
        with self.lock:
            e = self.entry(track)
            e["learn"] = status
            if note is not None:
                e["learn_note"] = note
            self.save()

    def candidates(self, limit=None):
        """Songs that deserve a hand-made show next, most deserving first.

        Two kinds of evidence of "played a lot".  This hub's own count of
        full plays is direct but starts from nothing.  Spotify's most-played
        lists (mau5nowplaying.TOP_RANGES) cover the whole account, every
        device, back a year.  A song qualifies on either: CANDIDATE_PLAYS
        full plays here, or the top TOP_N of any window.  The score adds
        them up so a song that is in all three windows and played here too
        comes first, and `why` says what put it there.
        """
        import mau5nowplaying as NP
        rows = {}

        def row(key, t=None):
            e = self.doc["tracks"].get(key, {})
            r = rows.get(key)
            if r is None:
                src = dict(t) if t is not None else {}
                r = rows[key] = {"key": key, "title": src.get("title") or e.get("title"),
                                 "artists": src.get("artists") or e.get("artists"),
                                 "duration": src.get("duration") or e.get("duration"),
                                 "art": src.get("art") or e.get("art"),
                                 "full_plays": e.get("full_plays", 0),
                                 "score": 0.0, "why": [], "qualifies": False}
                if r["full_plays"]:
                    r["score"] += 3.0 * r["full_plays"]
                    r["why"].append("%d full plays here" % r["full_plays"])
                    r["qualifies"] |= r["full_plays"] >= CANDIDATE_PLAYS
            return r

        with self.lock:
            for key, e in self.doc["tracks"].items():
                if e.get("full_plays"):
                    row(key)
            for lkey, _, label in NP.TOP_RANGES:
                weight = TOP_WEIGHT[lkey]
                for t in NP.load_list(lkey)[1]:
                    rank = int(t.get("rank") or 999)
                    r = row(t.key, t)
                    r["score"] += weight * max(0.0, (TOP_N * 2 + 1 - rank) / (TOP_N * 2.0))
                    if rank <= TOP_N:
                        r["qualifies"] = True
                        r["why"].append("#%d %s" % (rank, TOP_LABEL[lkey]))
            out = []
            for r in rows.values():
                if not r["qualifies"]:
                    continue
                tr = NP.Track(id=r["key"], title=r["title"], artists=r["artists"] or [],
                              duration=r["duration"])
                s = self.show_for(tr) if r["title"] else None
                r["tier"] = s["tier"] if s else "none"
                if r["tier"] == "custom":
                    continue
                out.append(r)
        out.sort(key=lambda r: -r["score"])
        return out[:limit] if limit else out

    def coverage(self, liked):
        """For each liked track, which tier it has.  liked: [Track]."""
        rows = []
        for t in liked:
            s = self.show_for(t)
            e = self.doc["tracks"].get(t.key, {})
            rows.append({"key": t.key, "title": t.get("title"), "artists": t.get("artists"),
                         "duration": t.get("duration"), "art": t.get("art"),
                         "tier": s["tier"] if s else "none",
                         "show": s["name"] if s else None,
                         "plays": e.get("plays", 0), "full_plays": e.get("full_plays", 0),
                         "learn": e.get("learn")})
        return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=__doc__)
    ap.add_argument("cmd", nargs="?", default="list", choices=["list", "coverage", "candidates"])
    ap.add_argument("--list", default="liked",
                    help="for coverage: liked, top_month, top_6mo, top_year, playlist_<id>")
    a = ap.parse_args(argv)
    lib = Library()
    if a.cmd == "list":
        for s in lib.shows:
            print("  %-7s %-6s %6.1fs  %s — %s" % (s["tier"], "learn" if s["learned"] else "",
                                                  s["duration"], s["artist"], s["title"]))
    elif a.cmd == "coverage":
        import mau5nowplaying as N
        name, liked, _ = N.load_list(a.list)
        if not liked:
            raise SystemExit("  no %s list yet: python3 mau5nowplaying.py lists" % a.list)
        rows = lib.coverage(liked)
        from collections import Counter
        c = Counter(r["tier"] for r in rows)
        print("  %s, %d songs: %d custom, %d auto, %d without a show"
              % (name, len(rows), c["custom"], c["auto"], c["none"]))
        for r in rows:
            if r["tier"] != "none":
                print("    %-6s %s - %s" % (r["tier"], ", ".join(r["artists"] or []), r["title"]))
    else:
        for e in lib.candidates():
            print("  %5.1f  %-6s %s - %s   (%s)" % (e["score"], e["tier"],
                                                 ", ".join(e.get("artists") or []), e.get("title"),
                                                 "; ".join(e["why"])))


if __name__ == "__main__":
    main()
