"""Say My Name (ODESZA): a lighter custom treatment.  Run from the repo root:
    python3 tools/showkit/songs/saymyname/write_treatment.py
    python3 mau5scene.py compile "ODESZA - Say My Name"
"""
import os, sys
KIT = os.path.join(os.getcwd(), "tools", "showkit")
sys.path.insert(0, KIT)
from fmt import save

BASE = "ODESZA - Say My Name"
KICK = "x..x..........x."          # the drop's kick: 1, the a of 1, and a push into the next bar
CLAP = "....x.......x..."          # clap on 2 and 4
VKICK = "x..x............"         # the verses: kick on 1 and the a of 1
VSNARE = "......x.......x."        # and the snare on the and of 2 and of 4

tr = {"v": 1, "show": BASE, "lead": 0,
"about": ("Bars of a measured grid, shows/scenes/ODESZA - Say My Name.beats: bar b starts at "
 "0.040 + 2.0869 b seconds (115.003 BPM), 126 bars; at bar 8 the music comes back 45 ms late (the intro "
 "is its own piece) and the grid holds for it. Within 11 ms after that. Drops: kick on 1, the a of 1 and "
 "a push into the next bar, clap on 2 and 4. "
 "A name called into a warm evening. The motif is the call: a ring goes out from the brow and spreads "
 "over the dome like a voice carrying, slowly in the intro and on every bar in the drops. Under it a "
 "sunset aurora drifts over the shell, coral and gold, and in the drops light runs up the ear tubes with "
 "the kick on the rims and the clap fired up all three. The second half of the first drop turns gold; "
 "the silent break is the title alone; the second verse is the same evening in teal; the breakdown "
 "slows the aurora down until the final drop, which has white once on its first beat. The outro lets "
 "the aurora go, the last call fading over the brow."),
"marks": {"intro": 4, "verse": 12, "drop": 20, "lift": 36, "half": 43, "full": 44, "break": 52,
          "verse2": 56, "gap": 71, "drop2": 72, "down": 88, "build": 92, "final": 96, "outro": 112, "end": 124},
"palettes": {
 "sunset": {"stops": [[10, 0, 8], [255, 110, 60], [40, 6, 30], [230, 60, 110], [10, 0, 8]], "wrap": True},
 "gold": {"stops": [[12, 4, 0], [255, 170, 50], [40, 14, 0], [255, 110, 40], [12, 4, 0]], "wrap": True},
 "teal": {"stops": [[0, 8, 10], [0, 190, 180], [0, 20, 40], [60, 120, 220], [0, 8, 10]], "wrap": True},
 "call": [[0, 0, 0], [60, 20, 10], [255, 140, 80], [255, 220, 180]],
 "tcall": [[0, 0, 0], [0, 40, 50], [80, 220, 210], [200, 255, 245]],
 "white": [[255, 220, 190], [255, 255, 255]]},
"motifs": {
 # the call: a ring out from the brow over the dome (the middle of the face has no LEDs, so it starts on the brow)
 "call": {"fx": "sweep", "on": "shell", "axis": "r", "shape": "saw", "speed": 0.25, "mode": "band", "width": 0.14,
          "from": 0.4, "to": 1.2, "pal": "call", "c": 0.8, "gain": 0.28},
 "aurora": {"fx": "grad", "on": "shell", "axis": "x", "axis2": "y", "scale": 1.2, "speed": 0.0625, "warp": 0.35,
            "wscale": 1.5, "wspeed": 0.09375, "lo": 0, "hi": 1, "pal": "sunset", "gain": 0.13},
 "runs": {"fx": "sweep", "on": "tubes", "axis": "al", "shape": "saw", "speed": 0.5, "mode": "band", "width": 0.25,
          "from": -0.2, "to": 1.2, "pal": "call", "c": 0.7, "gain": 0.26},
 "rimsK": {"fx": "fill", "on": "rims", "pal": "call", "c": 0.8, "gain": 0.32, "gate": {"pat": KICK, "step": 0.25, "decay": 0.6}},
 "clap": {"fx": "blades", "on": "tubes", "seq": ["012"], "step": 1, "rise": 0.1, "keep": 0, "pal": "call",
          "c": 0.7, "ctip": 1, "gain": 0.3, "gate": {"pat": CLAP, "step": 0.25, "decay": 0.8}},
 "ticks": {"fx": "twinkle", "on": "shell", "rate": 1, "sharp": 10, "dens": 0.2, "pal": "call", "c": 0.7,
           "spread": 0.2, "seed": 3, "gain": 0.35},
 "ring": {"fx": "sweep", "on": "shell", "axis": "r", "shape": "p", "mode": "band", "from": 0.3, "to": 1.2, "width": 0.25}},
"scenes": []}
S = tr["scenes"].append
PUMP = {"pat": KICK, "step": 0.25, "depth": 0.18, "decay": 0.6}

S({"name": "dark", "from": -1, "to": 0, "pal": "call", "layers": [{"use": "ticks", "gain": [0, 0.2]}]})
S({"name": "ticks", "from": 0, "to": "intro", "pal": "call", "layers": [{"use": "ticks", "gain": 0.3}]})
S({"name": "intro", "from": "intro", "to": "verse", "pal": "sunset", "layers": [
  {"use": "aurora", "gain": [0.04, 0.1]}, {"use": "call", "speed": 0.125, "gain": [0.15, 0.25]},
  {"use": "ticks", "gain": [0.25, 0.1]}]})
VERSE = [{"use": "aurora", "gain": 0.09}, {"use": "call", "speed": 0.125, "gain": 0.22},
         {"use": "rimsK", "gate": {"pat": VKICK, "step": 0.25, "decay": 0.6}},
         {"use": "clap", "gate": {"pat": VSNARE, "step": 0.25, "decay": 0.8}, "gain": 0.24}]
S({"name": "verse", "from": "verse", "to": "drop", "pal": "sunset", "layers": VERSE})
DROP = [{"use": "aurora"}, {"use": "call"}, {"use": "runs", "env": {"in": 1}}, {"use": "rimsK"}, {"use": "clap"}]
S({"name": "drop", "from": "drop", "to": "lift", "pal": "sunset", "pump": PUMP, "layers": DROP})
S({"name": "lift", "from": "lift", "to": "break", "pal": "gold", "pump": PUMP, "layers": [
  {"use": "aurora", "pal": "gold", "gain": 0.13}, {"use": "call", "gain": {"lift": 0.28, "half": 0.1, "full": 0.28}},
  {"use": "runs", "gain": {"lift": 0.26, "half": 0, "full": 0.26}}, {"use": "rimsK"}, {"use": "clap"}]})
S({"name": "break", "from": "break", "to": "verse2", "pal": "call", "layers": [
  {"use": "call", "speed": 0.0625, "gain": 0.12}]})
S({"name": "verse2", "from": "verse2", "to": "drop2", "pal": "teal", "out": 4, "layers": [
  {"use": "aurora", "pal": "teal", "gain": 0.09}, {"use": "call", "pal": "tcall", "speed": 0.125, "gain": 0.22},
  {"use": "rimsK", "pal": "tcall", "gate": {"pat": VKICK, "step": 0.25, "decay": 0.6}},
  {"use": "clap", "pal": "tcall", "gate": {"pat": VSNARE, "step": 0.25, "decay": 0.8}, "gain": 0.24}]})
S({"name": "drop2", "from": "drop2", "to": "down", "pal": "sunset", "pump": PUMP, "layers": DROP})
S({"name": "down", "from": "down", "to": "final", "pal": "sunset", "out": 0.5, "layers": [
  {"use": "aurora", "speed": 0.03125, "gain": {"down": 0.06, "build": 0.09, "94": 0.13}},
  {"use": "call", "speed": {"down": 0.0625, "build": 0.125, "94": 0.25}, "gain": [0.12, 0.26]},
  {"fx": "sweep", "on": "tubes", "axis": "al", "shape": "p", "mode": "fill", "soft": 0.12, "from": -0.05,
   "to": 1.0, "pal": "call", "c": 0.6, "cgrad": 0.3, "gain": {"down": 0, "build": 0.16}}]})
S({"name": "final", "from": "final", "to": "outro", "pal": "gold", "pump": dict(PUMP, depth=0.24), "layers": [
  {"use": "aurora", "pal": "gold"}, {"use": "call"}, {"use": "runs", "env": {"in": 1}}, {"use": "rimsK"}, {"use": "clap"}]})
S({"name": "outro", "from": "outro", "to": "end", "pal": "sunset", "layers": [
  {"use": "aurora", "gain": [0.09, 0.0]}, {"use": "call", "speed": 0.0625, "gain": {"outro": 0.22, "120": 0.12, "123": 0}}]})

HIT = lambda name, at, pal, c=0.8, beats=2: {"name": name, "at": at, "beats": beats, "pal": pal, "layers": [
  {"fx": "fill", "on": "rims", "c": c, "gain": [0.3, 0]}, {"use": "ring", "c": c, "gain": 0.6}]}
tr["hits"] = [
  HIT("DROP", "drop", "call", 0.8),
  HIT("GOLD", "lift", "call", 0.9),
  {"name": "SAY MY NAME", "at": 52, "beats": 16, "layers": [
    {"fx": "preset", "name": "text", "on": "face", "fit": True, "mix": "over", "env": {"in": 2, "out": 2},
     "params": {"text": "SAY MY NAME", "color": "call@0.8"}}]},
  HIT("DROP2", "drop2", "call", 0.8),
  {"name": "FINAL", "at": "final", "beats": 2, "layers": [
    {"fx": "fill", "on": "rims", "pal": "white", "c": 1, "gain": [0.3, 0]},
    {"fx": "fill", "on": "shell", "pal": "white", "c": 1, "gain": [0.24, 0]},
    {"use": "ring", "pal": "white", "c": 1}]}]

save(tr, os.path.join("shows", "scenes", BASE + ".scene.json"))
