"""Heading South (Zach Bryan): a lighter custom treatment.  Run from the repo root:
    python3 tools/showkit/songs/headingsouth/make_grid.py --write     # the grid (once)
    python3 tools/showkit/songs/headingsouth/write_treatment.py
    python3 mau5scene.py compile "Zach Bryan - Heading South"
"""
import os, sys
KIT = os.path.join(os.getcwd(), "tools", "showkit")
sys.path.insert(0, KIT)
from fmt import save

BASE = "Zach Bryan - Heading South"
KICK = "x.......x......."          # kick on 1 and 3
SNARE = "........x......."         # the snare leans on 3

tr = {"v": 1, "show": BASE, "lead": 0,
"about": ("Bars of a measured grid, shows/scenes/Zach Bryan - Heading South.beats: a band without a click, "
 "105 to 112 BPM. The grid runs at 112.316 BPM from 0.787 s and holds 97 times wherever the band has "
 "fallen behind (tools/showkit/songs/headingsouth/make_grid.py), within 10 ms except the stop-time "
 "bridge (bars 48-57), where the band rushes and then drags and no beat-gated layer is used. 79 bars, "
 "kick on 1 and 3, the snare leaning on 3. "
 "Driving south through the night. The sky is the shell: dusk orange low on the face and blue above, "
 "with a low sun. The road is the ears: centre-line dashes running down the tubes toward you, slow "
 "with the guitar, on the beat once the band comes in, the kick on the rims and the snare up the tubes "
 "in the choruses. The second verse is night, stars come out and the title crosses the face once; the "
 "second chorus drives under the stars with headlights sweeping across the face. The bridge lets go of "
 "the beat: the sky slowly turning, the road coasting. One silent bar, then the last chorus is the "
 "dawn, gold, with white once on its first beat; the outro slows the road to a stop under the stars."),
"marks": {"verse": 8, "fill": 15, "chorus": 16, "night": 29, "fill2": 36, "chorus2": 37, "bridge": 50,
          "stop": 58, "dawn": 59, "outro": 67, "end": 76},
"palettes": {
 "dusk": [[0, 0, 0], [10, 10, 50], [80, 30, 90], [230, 80, 40], [255, 170, 80]],
 "night": [[0, 0, 0], [0, 6, 30], [20, 40, 120], [80, 120, 220], [180, 210, 255]],
 "dawn": [[0, 0, 0], [60, 20, 40], [240, 110, 50], [255, 190, 90], [255, 235, 180]],
 "lamp": [[0, 0, 0], [60, 50, 30], [255, 230, 170], [255, 250, 230]],
 "white": [[255, 230, 190], [255, 255, 255]]},
"motifs": {
 # the sky: warm low on the face, dark above (y runs up the shell)
 "sky": {"fx": "grad", "on": "shell", "axis": "y", "axis2": "x", "scale": 1, "speed": 0, "warp": 0.08,
         "wscale": 1, "wspeed": 0.03125, "lo": 0.7, "hi": 0.1, "pal": "dusk", "gain": 0.1},
 "sun": {"fx": "orb", "on": "shell", "x": 0, "y": 75, "rad": 60, "soft": 70, "pal": "dawn", "c": 0.7, "gain": 0.35},
 # the road: centre-line dashes running down the tubes
 "road": {"fx": "sweep", "on": "tubes", "axis": "al", "shape": "saw", "speed": 0.5, "mode": "band", "width": 0.16,
          "from": 1.0, "to": -0.3, "pal": "lamp", "c": 0.75, "gain": 0.3},
 "rimsK": {"fx": "fill", "on": "rims", "pal": "dusk", "c": 0.85, "gain": 0.32,
           "gate": {"pat": KICK, "step": 0.25, "decay": 0.8}},
 "snare": {"fx": "blades", "on": "tubes", "seq": ["012"], "step": 1, "rise": 0.1, "keep": 0, "pal": "dusk",
           "c": 0.8, "ctip": 1, "gain": 0.26, "gate": {"pat": SNARE, "step": 0.25, "decay": 0.9}},
 "stars": {"fx": "twinkle", "on": "shell", "rate": 0.25, "sharp": 8, "dens": 0.35, "pal": "night", "c": 0.85,
           "spread": 0.15, "seed": 31, "gain": 0.45},
 "beams": {"fx": "sweep", "on": "shell", "axis": "x", "shape": "tri", "speed": 0.125, "mode": "band", "width": 0.18,
           "from": -0.1, "to": 1.1, "pal": "lamp", "c": 0.7, "gain": 0.2},
 "ring": {"fx": "sweep", "on": "shell", "axis": "r", "shape": "p", "mode": "band", "from": 0.3, "to": 1.2, "width": 0.25}},
"scenes": []}
S = tr["scenes"].append
PUMP = {"pat": KICK, "step": 0.25, "depth": 0.15, "decay": 0.8}

S({"name": "dark", "from": -1, "to": 0, "pal": "dusk", "layers": [{"use": "sky", "gain": [0, 0.05]}]})
S({"name": "intro", "from": 0, "to": "verse", "pal": "dusk", "layers": [
  {"use": "sky", "gain": [0.05, 0.08]}, {"use": "sun", "gain": [0.15, 0.3]}, {"use": "road", "speed": 0.25, "gain": [0.1, 0.2]}]})
S({"name": "verse", "from": "verse", "to": "chorus", "pal": "dusk", "layers": [
  {"use": "sky", "gain": 0.08}, {"use": "sun", "gain": 0.3}, {"use": "road", "speed": 0.25, "gain": 0.24},
  {"use": "rimsK", "gain": {"verse": 0.14, "fill": 0.3}}]})
S({"name": "chorus", "from": "chorus", "to": "night", "pal": "dusk", "pump": PUMP, "layers": [
  {"use": "sky"}, {"use": "sun", "gain": 0.3}, {"use": "road", "gate": {"pat": "x...", "step": 0.25, "decay": 1, "floor": 0.4}},
  {"use": "rimsK"}, {"use": "snare", "env": {"in": 1}}]})
S({"name": "night", "from": "night", "to": "chorus2", "pal": "night", "layers": [
  {"use": "sky", "pal": "night", "gain": 0.06}, {"use": "stars", "gain": [0.15, 0.4], "env": {"in": 4}},
  {"use": "road", "speed": 0.25, "gain": 0.2},
  {"use": "rimsK", "pal": "night", "gain": {"night": 0.12, "fill2": 0.3}}]})
S({"name": "chorus2", "from": "chorus2", "to": "bridge", "pal": "night", "pump": PUMP, "layers": [
  {"use": "sky", "pal": "night", "gain": 0.07}, {"use": "stars", "gain": 0.35}, {"use": "beams"},
  {"use": "road", "gate": {"pat": "x...", "step": 0.25, "decay": 1, "floor": 0.4}},
  {"use": "rimsK", "pal": "night"}, {"use": "snare", "pal": "night", "env": {"in": 1}}]})
# the bridge: the band rushes and drags here, so nothing follows the grid
S({"name": "bridge", "from": "bridge", "to": "stop", "pal": "night", "out": 2, "layers": [
  {"use": "sky", "pal": "night", "speed": 0.03125, "gain": [0.07, 0.03]}, {"use": "stars", "gain": 0.4},
  {"use": "road", "speed": 0.125, "gain": [0.2, 0.08]},
  {"fx": "fill", "on": "rims", "pal": "night", "c": 0.6, "gain": [0.12, 0.04]}]})
S({"name": "stop", "from": "stop", "to": "dawn", "pal": "night", "layers": [{"use": "stars", "gain": [0.3, 0.1]}]})
S({"name": "dawn", "from": "dawn", "to": "outro", "pal": "dawn", "pump": PUMP, "layers": [
  {"use": "sky", "pal": "dawn", "gain": 0.1}, {"use": "sun", "y": [40, 110], "gain": 0.35},
  {"use": "road", "gate": {"pat": "x...", "step": 0.25, "decay": 1, "floor": 0.4}},
  {"use": "rimsK", "pal": "dawn"}, {"use": "snare", "pal": "dawn", "env": {"in": 1}}]})
S({"name": "outro", "from": "outro", "to": "end", "pal": "night", "layers": [
  {"use": "sky", "pal": "dawn", "gain": [0.08, 0.0]}, {"use": "stars", "gain": {"outro": 0.15, "70": 0.35, "74": 0.15, "75.5": 0}},
  {"use": "road", "speed": [0.25, 0.0], "gain": {"outro": 0.22, "73": 0.1, "75.5": 0}}]})

HIT = lambda name, at, pal, c=0.8, beats=2: {"name": name, "at": at, "beats": beats, "pal": pal, "layers": [
  {"fx": "fill", "on": "rims", "c": c, "gain": [0.3, 0]}, {"use": "ring", "c": c, "gain": 0.6}]}
tr["hits"] = [
  HIT("CHORUS", "chorus", "dusk", 0.85),
  {"name": "HEADING SOUTH", "at": 30, "beats": 22, "layers": [
    {"fx": "preset", "name": "text", "on": "face", "fit": True, "mix": "over", "env": {"in": 2, "out": 3},
     "params": {"text": "HEADING SOUTH", "color": "dusk@0.85"}}]},
  HIT("NIGHT DRIVE", "chorus2", "night", 0.85),
  {"name": "DAWN", "at": "dawn", "beats": 2, "layers": [
    {"fx": "fill", "on": "rims", "pal": "white", "c": 1, "gain": [0.3, 0]},
    {"fx": "fill", "on": "shell", "pal": "white", "c": 1, "gain": [0.24, 0]},
    {"use": "ring", "pal": "white", "c": 1}]}]

save(tr, os.path.join("shows", "scenes", BASE + ".scene.json"))
