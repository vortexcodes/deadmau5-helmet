"""Monophobia (deadmau5): a lighter custom treatment.  Run from the repo root:
    python3 tools/showkit/songs/monophobia/write_treatment.py
    python3 mau5scene.py compile "deadmau5 - Monophobia"
"""
import os, sys
KIT = os.path.join(os.getcwd(), "tools", "showkit")
sys.path.insert(0, KIT)
from fmt import save

BASE = "deadmau5 - Monophobia"
KICK = "x...x...x...x..."          # four on the floor
CLAP = "....x.......x..."          # clap on 2 and 4

tr = {"v": 1, "show": BASE, "lead": 0,
"about": ("Bars of a measured grid, shows/scenes/deadmau5 - Monophobia.beats: bar b starts at "
 "1.060 + 1.8744 b seconds (128.040 BPM, four on the floor, clap on 2 and 4), 114 bars. The track wanders "
 "about 30 ms either side of any straight line (an early step between bars 50 and 64 that a hold cannot "
 "carry), so the grid is the straight line that splits it: within 15 ms everywhere. "
 "Fear of being alone. One small pale light wanders the dark dome on its own through the intro; the vocal "
 "chops fall down the ear tubes once a bar. A rising tide, then the drop: every kick throws a ripple out "
 "from the light across the face, the rims chase round, the clap fires up the tubes, so the light is never "
 "alone while the music plays. The second half of the drop warms to violet with runs up the tubes; the "
 "breakdown leaves the light alone again and the title crosses the face once. The second drop is the "
 "same company, warmer, with white once on its first beat. In the outro only the ripples on the kick are "
 "left, and at the end the light is alone again and goes out. Verses and breaks are dark so the drops land."),
"marks": {"chops": 8, "rise": 22, "drop": 24, "lift": 40, "gap": 59, "drop_c": 60, "alone": 68,
          "climb": 72, "drop2": 76, "breath": 83, "peak": 92, "outro": 100, "tail": 108, "end": 113},
"palettes": {
 "night": [[0, 0, 0], [0, 8, 30], [20, 50, 140], [90, 170, 255], [210, 235, 255]],
 "violet": [[0, 0, 0], [20, 0, 50], [90, 30, 200], [180, 110, 255], [235, 210, 255]],
 "warm": [[0, 0, 0], [40, 0, 50], [170, 30, 150], [255, 110, 170], [255, 220, 235]],
 "white": [[200, 220, 255], [255, 255, 255]]},
"motifs": {
 # the one: a small light that wanders the dome
 "one": {"fx": "orb", "on": "shell", "x": 0, "y": 120, "rad": 18, "soft": 22, "wx": 95, "wy": 30,
         "xf": 0.0625, "yf": 0.09375, "pal": "night", "c": 0.95, "gain": 0.5},
 # the falling vocal chops: a band down the tubes once a bar
 "fall": {"fx": "sweep", "on": "tubes", "axis": "al", "shape": "saw", "speed": 0.25, "mode": "band",
          "width": 0.3, "from": 1.2, "to": -0.2, "pal": "night", "c": 0.75, "gain": 0.3},
 # company: a ripple out of the face on every kick
 "ripple": {"fx": "sweep", "on": "shell", "axis": "r", "shape": "saw", "speed": 1, "mode": "band",
            "width": 0.16, "from": 0.35, "to": 1.15, "pal": "night", "c": 0.7, "gain": 0.22},
 "chase": {"fx": "grad", "on": "rims", "axis": "a", "scale": 2, "speed": 0.5, "lo": 0, "hi": 1,
           "pal": "night", "gain": 0.32, "gate": {"pat": KICK, "step": 0.25, "decay": 0.7, "floor": 0.25}},
 "clap": {"fx": "blades", "on": "tubes", "seq": ["012"], "step": 1, "rise": 0.1, "keep": 0, "pal": "night",
          "c": 0.6, "ctip": 1, "gain": 0.3, "gate": {"pat": CLAP, "step": 0.25, "decay": 0.8}},
 "runs": {"fx": "sweep", "on": "tubes", "axis": "al", "shape": "saw", "speed": 0.5, "mode": "band",
          "width": 0.25, "from": -0.2, "to": 1.2, "pal": "violet", "c": 0.7, "gain": 0.26},
 "sky": {"fx": "grad", "on": "shell", "axis": "y", "axis2": "x", "scale": 1, "speed": 0.03125, "warp": 0.2,
         "wscale": 1, "wspeed": 0.0625, "lo": 0.05, "hi": 0.6, "pal": "night", "gain": 0.12},
 "tide": {"fx": "sweep", "on": "shell", "axis": "y", "shape": "p", "mode": "fill", "soft": 0.15, "from": -0.1, "to": 1.05},
 "ring": {"fx": "sweep", "on": "shell", "axis": "r", "shape": "p", "mode": "band", "from": 0, "to": 1.2, "width": 0.25}},
"scenes": []}
S = tr["scenes"].append
PUMP = {"pat": KICK, "step": 0.25, "depth": 0.2, "decay": 0.5}

S({"name": "dark", "from": -1, "to": 0, "pal": "night", "layers": [{"use": "one", "gain": [0, 0.3]}]})
S({"name": "alone", "from": 0, "to": "chops", "pal": "night", "layers": [
  {"use": "one", "gain": 0.4},
  {"fx": "fill", "on": "rims", "c": 0.5, "gain": 0.08, "gate": {"pat": "x", "step": 4, "decay": 3, "floor": 0.3}}]})
S({"name": "chops", "from": "chops", "to": "rise", "pal": "night", "layers": [
  {"use": "one"}, {"use": "fall"}, {"use": "sky", "gain": [0.03, 0.08]},
  {"fx": "fill", "on": "rims", "c": 0.8, "gain": 0.3, "gate": {"pat": "x.......x.......", "step": 0.25, "decay": 0.8}}]})
S({"name": "rise", "from": "rise", "to": "drop", "pal": "night", "out": 0.5, "layers": [
  {"use": "one", "rad": [18, 40], "gain": [0.45, 0.6]},
  {"use": "tide", "pal": "night", "c": [0.3, 0.7], "gain": [0.02, 0.1]},
  {"use": "fall", "speed": 0.5, "gain": [0.2, 0.35]}]})
DROP = [{"use": "one", "gain": 0.45}, {"use": "ripple"}, {"use": "chase"}, {"use": "clap", "env": {"in": 1}},
        {"use": "sky"}]
S({"name": "drop", "from": "drop", "to": "lift", "pal": "night", "pump": PUMP, "layers": DROP})
S({"name": "lift", "from": "lift", "to": "gap", "pal": "violet", "pump": PUMP, "layers": [
  {"use": "one", "pal": "violet", "gain": 0.45}, {"use": "ripple", "pal": "violet"},
  {"use": "chase", "pal": "violet"}, {"use": "clap", "pal": "violet"}, {"use": "runs"}]})
S({"name": "gap", "from": "gap", "to": "drop_c", "pal": "violet", "layers": [
  {"use": "one", "pal": "violet", "rad": [18, 30], "gain": 0.5}, {"use": "fall", "pal": "violet", "gain": 0.25}]})
S({"name": "drop_c", "from": "drop_c", "to": "alone", "pal": "night", "pump": PUMP, "like": "drop"})
S({"name": "alone2", "from": "alone", "to": "climb", "pal": "night", "layers": [
  {"use": "one", "gain": 0.4, "xf": 0.03125},
  {"fx": "fill", "on": "rims", "c": 0.5, "gain": 0.07, "gate": {"pat": "x", "step": 4, "decay": 3, "floor": 0.3}}]})
S({"name": "climb", "from": "climb", "to": "drop2", "pal": "warm", "out": 0.5, "layers": [
  {"use": "one", "pal": "warm", "rad": [18, 36], "gain": 0.5},
  {"fx": "sweep", "on": "tubes", "axis": "al", "shape": "p", "mode": "fill", "soft": 0.12, "from": -0.05,
   "to": 1.0, "pal": "warm", "c": 0.6, "cgrad": 0.3, "gain": 0.28},
  {"use": "tide", "pal": "warm", "c": [0.3, 0.7], "gain": {"climb": 0, "74": 0.05, "75": 0.1}}]})
DROP2 = [{"use": "one", "pal": "warm", "gain": 0.45}, {"use": "ripple", "pal": "warm"},
         {"use": "chase", "pal": "warm"}, {"use": "clap", "pal": "warm", "env": {"in": 1}},
         {"use": "runs", "pal": "warm", "gain": 0.22}, {"use": "sky", "pal": "warm", "gain": 0.1}]
S({"name": "drop2", "from": "drop2", "to": "outro", "pal": "warm", "pump": PUMP, "layers": DROP2})
S({"name": "outro", "from": "outro", "to": "tail", "pal": "night", "layers": [
  {"use": "one", "gain": [0.45, 0.35]}, {"use": "ripple", "gain": [0.2, 0.12]},
  {"fx": "fill", "on": "rims", "c": 0.7, "gain": [0.3, 0.15], "gate": {"pat": KICK, "step": 0.25, "decay": 0.6}}]})
S({"name": "tail", "from": "tail", "to": "end", "pal": "night", "layers": [
  {"use": "one", "gain": {"tail": 0.35, "110": 0.2, "112": 0}, "xf": 0.03125}]})

HIT = lambda name, at, pal, c=0.8, beats=2: {"name": name, "at": at, "beats": beats, "pal": pal, "layers": [
  {"fx": "fill", "on": "rims", "c": c, "gain": [0.3, 0]}, {"use": "ring", "c": c, "gain": 0.6}]}
tr["hits"] = [
  HIT("DROP", "drop", "night", 0.8),
  HIT("LIFT", "lift", "violet", 0.8),
  HIT("AGAIN", "drop_c", "night", 0.7),
  {"name": "MONOPHOBIA", "at": 69, "beats": 20, "layers": [
    {"fx": "preset", "name": "text", "on": "face", "fit": True, "mix": "over", "env": {"in": 2, "out": 3},
     "params": {"text": "MONOPHOBIA", "color": "night@0.8"}}]},
  {"name": "DROP2", "at": "drop2", "beats": 2, "layers": [
    {"fx": "fill", "on": "rims", "pal": "white", "c": 1, "gain": [0.3, 0]},
    {"fx": "fill", "on": "shell", "pal": "white", "c": 1, "gain": [0.24, 0]},
    {"use": "ring", "pal": "white", "c": 1}]},
  HIT("PEAK", "peak", "warm", 0.85)]

save(tr, os.path.join("shows", "scenes", BASE + ".scene.json"))
