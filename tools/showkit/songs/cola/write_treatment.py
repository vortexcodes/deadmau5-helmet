"""Cola (CAMELPHAT): a lighter custom treatment.  Run from the repo root:
    python3 tools/showkit/songs/cola/write_treatment.py
    python3 mau5scene.py compile "CAMELPHAT - Cola"
"""
import os, sys
KIT = os.path.join(os.getcwd(), "tools", "showkit")
sys.path.insert(0, KIT)
from fmt import save

BASE = "CAMELPHAT - Cola"
KICK = "x...x...x...x..."          # four on the floor
OFF = "..x...x...x...x."           # the open hat (and the bass) on every off-beat

tr = {"v": 1, "show": BASE, "lead": 0,
"about": ("Bars of a measured grid, shows/scenes/CAMELPHAT - Cola.beats: bar b starts at "
 "0.726 + 1.9672 b seconds (122.000 BPM, kick on every beat, open hat and bass on every off-beat), 113 "
 "bars, flat within 1 ms. The estimator had the beat an eighth early, on the open hats. "
 "Last call in a dark bar, a glass on the counter. Two motifs. The fizz: bubbles running up the ear tubes "
 "on every off-beat, with the open hat, and later glints rising in the shell. The pour: in each "
 "breakdown the shell fills from the jaw up, ice blue, like a glass being filled, until the drop. The "
 "groove is amber with the kick pumping the shell and the rims on the off-beat; the drops add neon red "
 "bands that sway across the face. The title crosses the face once in the second breakdown, the silent "
 "bar before the last drop is dark, and the last drop has white once on its first beat."),
"marks": {"groove": 4, "hats": 20, "pour": 32, "drop": 40, "gap": 54, "groove2": 56, "pour2": 76,
          "fill": 84, "silent": 91, "drop2": 92, "end": 113},
"palettes": {
 "cola": [[0, 0, 0], [40, 8, 0], [150, 50, 5], [235, 120, 30], [255, 205, 130]],
 "neon": [[0, 0, 0], [40, 0, 6], [200, 0, 35], [255, 60, 80], [0, 0, 0]],
 "ice": [[0, 0, 0], [8, 18, 32], [70, 130, 200], [190, 225, 255]],
 "white": [[255, 220, 190], [255, 255, 255]]},
"motifs": {
 # the fizz: bubbles up the tubes on every off-beat
 "fizz": {"fx": "sweep", "on": "tubes", "axis": "al", "shape": "saw", "speed": 1, "mode": "band", "width": 0.18,
          "from": -0.1, "to": 1.15, "pal": "cola", "c": 0.8, "gain": 0.26,
          "gate": {"pat": OFF, "step": 0.25, "decay": 0.5, "floor": 0.2}},
 "glints": {"fx": "twinkle", "on": "shell", "rate": 1, "sharp": 9, "dens": 0.3, "pal": "cola", "c": 0.85,
            "spread": 0.2, "seed": 11, "gain": 0.4},
 "rimsOff": {"fx": "fill", "on": "rims", "pal": "cola", "c": 0.75, "gain": 0.3,
             "gate": {"pat": OFF, "step": 0.25, "decay": 0.4}},
 "rimsK": {"fx": "fill", "on": "rims", "pal": "cola", "c": 0.6, "gain": 0.22,
           "gate": {"pat": KICK, "step": 0.25, "decay": 0.5}},
 "amber": {"fx": "grad", "on": "shell", "axis": "y", "axis2": "x", "scale": 0.8, "speed": 0.03125, "warp": 0.2,
           "wscale": 1, "wspeed": 0.0625, "lo": 0.05, "hi": 0.55, "pal": "cola", "gain": 0.1},
 "neon": {"fx": "grad", "on": "shell", "axis": "x", "axis2": "y", "scale": 2, "speed": 0.125, "warp": 0.3,
          "wscale": 1, "wspeed": 0.0625, "lo": 0, "hi": 1, "pal": "neon", "gain": 0.12},
 # the pour: the shell fills from the jaw up over the scene
 "pour": {"fx": "sweep", "on": "shell", "axis": "y", "shape": "p", "mode": "fill", "soft": 0.12,
          "from": -0.1, "to": 1.05, "pal": "ice", "c": 0.55, "gain": 0.12},
 "ring": {"fx": "sweep", "on": "shell", "axis": "r", "shape": "p", "mode": "band", "from": 0.3, "to": 1.2, "width": 0.25}},
"scenes": []}
S = tr["scenes"].append
PUMP = {"pat": KICK, "step": 0.25, "depth": 0.22, "decay": 0.5}

S({"name": "dark", "from": -1, "to": 0, "pal": "cola", "layers": [{"use": "rimsK", "gain": [0, 0.12]}]})
S({"name": "intro", "from": 0, "to": "groove", "pal": "cola", "layers": [
  {"use": "rimsK", "gain": 0.22}, {"use": "amber", "gain": [0.0, 0.05]}]})
S({"name": "groove", "from": "groove", "to": "hats", "pal": "cola", "pump": PUMP, "layers": [
  {"use": "amber", "gain": 0.07}, {"use": "fizz"}, {"use": "rimsOff"}]})
S({"name": "hats", "from": "hats", "to": "pour", "pal": "cola", "pump": PUMP, "layers": [
  {"use": "amber", "gain": 0.08}, {"use": "fizz"}, {"use": "rimsOff"}, {"use": "glints", "gain": [0.15, 0.35]}]})
S({"name": "pour", "from": "pour", "to": "drop", "pal": "ice", "out": 0.5, "layers": [
  {"use": "pour"}, {"use": "glints", "pal": "ice", "gain": 0.25},
  {"use": "fizz", "pal": "ice", "gate": None, "speed": 0.5, "gain": [0.1, 0.24]}]})
DROP = [{"use": "neon"}, {"use": "amber", "gain": 0.06}, {"use": "fizz", "env": {"in": 1}}, {"use": "rimsOff"},
        {"use": "glints", "gain": 0.3}]
S({"name": "drop", "from": "drop", "to": "gap", "pal": "neon", "pump": PUMP, "layers": DROP})
S({"name": "gap", "from": "gap", "to": "groove2", "pal": "cola", "layers": [
  {"use": "glints", "gain": 0.3}, {"use": "fizz", "gain": 0.2}, {"use": "rimsK", "gain": 0.15}]})
S({"name": "groove2", "from": "groove2", "to": "pour2", "pal": "cola", "pump": PUMP, "layers": [
  {"use": "amber", "gain": 0.09, "speed": -0.03125}, {"use": "fizz"}, {"use": "rimsOff"},
  {"use": "glints", "gain": 0.3}, {"use": "neon", "gain": {"groove2": 0, "68": 0.08}}]})
S({"name": "pour2", "from": "pour2", "to": "silent", "pal": "ice", "layers": [
  {"use": "pour", "gain": {"pour2": 0.06, "fill": 0.12}}, {"use": "glints", "pal": "ice", "gain": 0.22},
  {"use": "fizz", "pal": "ice", "gate": None, "speed": {"pour2": 0.25, "fill": 0.5, "88": 1}, "gain": [0.1, 0.26]}]})
S({"name": "silent", "from": "silent", "to": "drop2", "pal": "ice", "layers": [
  {"use": "glints", "pal": "ice", "gain": [0.2, 0.0]}]})
S({"name": "drop2", "from": "drop2", "to": "end", "pal": "neon", "pump": dict(PUMP, depth=0.26), "layers": [
  {"use": "neon"}, {"use": "amber", "gain": 0.06}, {"use": "fizz", "env": {"in": 1}}, {"use": "rimsOff"},
  {"use": "glints", "gain": {"drop2": 0.3, "110": 0.1}}]})

HIT = lambda name, at, pal, c=0.8, beats=2: {"name": name, "at": at, "beats": beats, "pal": pal, "layers": [
  {"fx": "fill", "on": "rims", "c": c, "gain": [0.3, 0]}, {"use": "ring", "c": c, "gain": 0.6}]}
tr["hits"] = [
  HIT("DROP", "drop", "neon", 0.75),
  HIT("BACK", "groove2", "cola", 0.85),
  {"name": "COLA", "at": 78, "beats": 16, "layers": [
    {"fx": "preset", "name": "text", "on": "face", "fit": True, "mix": "over", "env": {"in": 2, "out": 2},
     "params": {"text": "COLA", "color": "cola@0.8"}}]},
  {"name": "DROP2", "at": "drop2", "beats": 2, "layers": [
    {"fx": "fill", "on": "rims", "pal": "white", "c": 1, "gain": [0.3, 0]},
    {"fx": "fill", "on": "shell", "pal": "white", "c": 1, "gain": [0.24, 0]},
    {"use": "ring", "pal": "white", "c": 1}]}]

save(tr, os.path.join("shows", "scenes", BASE + ".scene.json"))
