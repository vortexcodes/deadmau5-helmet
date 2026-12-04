"""Train's Coming (Aloboi): a lighter custom treatment.  Run from the repo root:
    python3 tools/showkit/songs/train/write_treatment.py
    python3 mau5scene.py compile "Aloboi - Train's Coming"
"""
import os, sys
KIT = os.path.join(os.getcwd(), "tools", "showkit")
sys.path.insert(0, KIT)
from fmt import save

BASE = "Aloboi - Train's Coming"
KICK = "x..x......x....."          # broken kick: 1, the a of 1, and the and of 3
SNARE = "............x..."         # the snare that cracks on 4

tr = {"v": 1, "show": BASE, "lead": 0,
"about": ("Bars of a measured grid, shows/scenes/Aloboi - Train's Coming.beats: bar b starts at "
 "0.203 + 1.4116 b seconds (170.020 BPM, a broken beat: kick on 1, the a of 1 and the and of 3, the "
 "snare cracking on 4), 72 bars, flat within 6 ms. Phrases are 8 bars and each one breaks on its "
 "last bar (7, 15, 23). "
 "A night train. The intro is a far headlight on the brow, growing. On every break the crossing "
 "lights swing, red, one ear then the other, and when the drums come in they keep swinging on the beat. "
 "When the bass arrives the rails start to sing in the tubes. On the drop the train goes past: carriage "
 "windows flick across the face, the kick shakes the rims and the snare fires up the tubes. The second "
 "half runs the other way in signal green; the one-bar break is the crossing lights alone; the last "
 "run has white once on its first beat and stutters where the track does. At the end the tail light "
 "goes off into the dark. The headlight and the crossing lights are the song's two motifs."),
"marks": {"bell": 7, "drums": 8, "bass": 16, "drop": 24, "back": 40, "break": 55, "drop2": 56,
          "last": 64, "tail": 68, "end": 72},
"palettes": {
 "lamp": [[0, 0, 0], [40, 18, 0], [200, 110, 20], [255, 190, 80], [255, 240, 200]],
 "signal": [[0, 0, 0], [60, 0, 0], [230, 10, 0], [255, 80, 40]],
 "green": [[0, 0, 0], [0, 40, 10], [0, 190, 60], [120, 255, 140]],
 "steel": [[0, 0, 0], [10, 16, 30], [60, 90, 140], [170, 200, 240]],
 # windows: lit panes with dark between them
 "windows": [[0, 0, 0], [0, 0, 0], [255, 180, 70], [255, 220, 150], [0, 0, 0]],
 "gwindows": [[0, 0, 0], [0, 0, 0], [80, 255, 140], [180, 255, 200], [0, 0, 0]],
 "white": [[255, 230, 180], [255, 255, 255]]},
"motifs": {
 # the headlight: low on the jaw, coming closer
 "lamp": {"fx": "orb", "on": "shell", "x": 0, "y": 135, "rad": 16, "soft": 22, "pal": "lamp", "c": 0.9, "gain": 0.5},
 # the crossing lights: one ear's rim, then the other
 "cross1": {"fx": "fill", "on": "rim1", "pal": "signal", "c": 0.9, "gain": 0.5,
            "gate": {"pat": "x.......", "step": 0.5, "decay": 1.2}},
 "cross2": {"fx": "fill", "on": "rim2", "pal": "signal", "c": 0.9, "gain": 0.5,
            "gate": {"pat": "....x...", "step": 0.5, "decay": 1.2}},
 "cross": [{"use": "cross1"}, {"use": "cross2"}],
 # the rails singing: a thin shimmer running along the tubes
 "rails": {"fx": "grad", "on": "tubes", "axis": "al", "scale": 3, "speed": -1, "lo": 0, "hi": 0.8,
           "pal": "steel", "gain": 0.16},
 # the train going past: lit windows across the face
 "train": {"fx": "grad", "on": "shell", "axis": "x", "scale": 5, "speed": 1, "lo": 0, "hi": 1,
           "pal": "windows", "gain": 0.16},
 "rimsK": {"fx": "fill", "on": "rims", "pal": "lamp", "c": 0.8, "gain": 0.32,
           "gate": {"pat": KICK, "step": 0.25, "decay": 0.5}},
 "snare": {"fx": "blades", "on": "tubes", "seq": ["012"], "step": 1, "rise": 0.1, "keep": 0, "pal": "lamp",
           "c": 0.7, "ctip": 1, "gain": 0.32, "gate": {"pat": SNARE, "step": 0.25, "decay": 0.8}},
 "ring": {"fx": "sweep", "on": "shell", "axis": "r", "shape": "p", "mode": "band", "from": 0, "to": 1.2, "width": 0.25}},
"scenes": []}
S = tr["scenes"].append
PUMP = {"pat": KICK, "step": 0.25, "depth": 0.2, "decay": 0.4}

S({"name": "dark", "from": -1, "to": 0, "pal": "lamp", "layers": [{"use": "lamp", "gain": [0, 0.2]}]})
S({"name": "far", "from": 0, "to": "bell", "pal": "lamp", "layers": [
  {"use": "lamp", "rad": [5, 16], "gain": [0.25, 0.45]},
  {"use": "rails", "gain": 0.05}]})
S({"name": "bell", "from": "bell", "to": "drums", "pal": "signal", "layers": [
  {"use": "cross"}, {"use": "lamp", "rad": 18, "gain": 0.45}]})
S({"name": "drums", "from": "drums", "to": "bass", "pal": "lamp", "layers": [
  {"use": "lamp", "rad": [18, 28]}, {"use": "cross", "gain": 0.4},
  {"use": "rimsK", "on": "tubes", "gain": 0.12}]})
S({"name": "bass", "from": "bass", "to": "drop", "pal": "lamp", "out": 0.5, "layers": [
  {"use": "lamp", "rad": [28, 50], "gain": [0.4, 0.5]}, {"use": "cross", "gain": 0.4},
  {"use": "rails", "gain": [0.12, 0.2]}]})
DROP = [{"use": "train"}, {"use": "rimsK"}, {"use": "snare", "env": {"in": 1}},
        {"use": "lamp", "rad": 18, "gain": 0.3}, {"use": "rails", "gain": 0.1}]
S({"name": "drop", "from": "drop", "to": "back", "pal": "lamp", "pump": PUMP, "layers": DROP})
S({"name": "back", "from": "back", "to": "break", "pal": "green", "pump": PUMP, "out": 1, "layers": [
  {"use": "train", "pal": "gwindows", "speed": -1}, {"use": "rimsK", "pal": "green"},
  {"use": "snare", "pal": "green"}, {"use": "rails", "pal": "green", "gain": 0.1}]})
S({"name": "break", "from": "break", "to": "drop2", "pal": "signal", "layers": [{"use": "cross"}]})
S({"name": "drop2", "from": "drop2", "to": "tail", "pal": "lamp", "pump": PUMP, "layers": [
  {"use": "train", "gain": {"drop2": 0.16, "59": 0.04, "60": 0.16, "63.5": 0, "last": 0.16}},
  {"use": "rimsK"}, {"use": "snare"}, {"use": "cross", "gain": 0.3},
  {"use": "rails", "gain": 0.1}]})
S({"name": "tail", "from": "tail", "to": "end", "pal": "signal", "layers": [
  {"fx": "orb", "on": "shell", "x": 0, "y": 120, "rad": [26, 6], "soft": 20, "pal": "signal", "c": 0.9,
   "gain": {"tail": 0.45, "71": 0.2, "72": 0}}]})

HIT = lambda name, at, pal, c=0.8, beats=2: {"name": name, "at": at, "beats": beats, "pal": pal, "layers": [
  {"fx": "fill", "on": "rims", "c": c, "gain": [0.3, 0]}, {"use": "ring", "c": c, "gain": 0.6}]}
tr["hits"] = [
  HIT("PAST", "drop", "lamp", 0.85),
  HIT("GREEN", "back", "green", 0.8),
  {"name": "TRAIN'S COMING", "at": 0.5, "beats": 24, "layers": [
    {"fx": "preset", "name": "text", "on": "face", "fit": True, "mix": "over", "env": {"in": 2, "out": 3},
     "params": {"text": "TRAIN'S COMING", "color": "lamp@0.75"}}]},
  {"name": "DROP2", "at": "drop2", "beats": 2, "layers": [
    {"fx": "fill", "on": "rims", "pal": "white", "c": 1, "gain": [0.3, 0]},
    {"fx": "fill", "on": "shell", "pal": "white", "c": 1, "gain": [0.24, 0]},
    {"use": "ring", "pal": "white", "c": 1}]},
  HIT("LAST", "last", "lamp", 0.8)]

save(tr, os.path.join("shows", "scenes", BASE + ".scene.json"))
