"""WannaCry (Ninajirachi): a lighter custom treatment.  Run from the repo root:
    python3 tools/showkit/songs/wannacry/write_treatment.py
    python3 mau5scene.py compile "Ninajirachi - WannaCry"
"""
import os, sys
KIT = os.path.join(os.getcwd(), "tools", "showkit")
sys.path.insert(0, KIT)
from fmt import save

BASE = "Ninajirachi - WannaCry"
KICK = "x...x...x...x..."          # four on the floor
SNARE = "....x.......x..."         # snare on 2 and 4

tr = {"v": 1, "show": BASE, "lead": 0,
"about": ("Bars of a measured grid, shows/scenes/Ninajirachi - WannaCry.beats: bar b starts at "
 "0.237 + 1.7656 b seconds (135.930 BPM, four on the floor, snare on 2 and 4), 124 bars, within 13 ms. "
 "The worm. A cursor blinks on the brow. When the drums hit, the infection spreads: green sparks that "
 "jump from LED to their neighbours across the shell, the kick on the rims, the snare up the tubes. After "
 "the first gap the infection turns red. Every breakdown is the ransom: the shell dark, a slow red pulse "
 "round the rims, and the tubes fill bottom to top like an encryption bar, the title once in the second. "
 "The second main section is all red with static over it; the heaviest drop has white once on its first "
 "beat and the infection everywhere; the last section flips green and red every four bars; at the end "
 "the cursor blinks alone and stops. The two motifs are the spreading sparks and the progress bar."),
"marks": {"main": 4, "red": 20, "ransom": 28, "verse": 36, "kicks": 48, "stutter": 52, "main2": 54,
          "sparse": 72, "ransom2": 80, "drop": 88, "final": 104, "outro": 120, "end": 124},
"palettes": {
 "term": [[0, 0, 0], [0, 30, 6], [0, 150, 40], [90, 255, 110], [210, 255, 210]],
 "ransom": [[0, 0, 0], [50, 0, 0], [200, 0, 10], [255, 60, 30], [255, 190, 160]],
 "mix": [[0, 150, 40], [140, 140, 0], [230, 40, 0], [255, 0, 20]],
 "static": [[0, 0, 0], [255, 0, 30], [0, 0, 0], [90, 255, 110], [255, 255, 255]],
 "white": [[255, 200, 200], [255, 255, 255]]},
"motifs": {
 "cursor": {"fx": "orb", "on": "shell", "x": 0, "y": 140, "rad": 10, "soft": 12, "pal": "term", "c": 0.9,
            "gain": 0.5, "gate": {"pat": "x.", "step": 0.5, "decay": 0.3, "floor": 0}},
 # the worm: sparks that spread to their neighbours
 "worm": {"fx": "sparks", "on": "shell", "rate": 6, "life": 1.2, "nbr": 0.9, "pal": "term", "c": 0.75,
          "spread": 0.25, "seed": 17, "gain": 0.5},
 # encryption: the tubes fill bottom to top over the scene
 "encrypt": {"fx": "sweep", "on": "tubes", "axis": "al", "shape": "p", "mode": "fill", "soft": 0.1,
             "from": -0.05, "to": 1.0, "pal": "ransom", "c": 0.6, "cgrad": 0.3, "gain": 0.28},
 "rimsK": {"fx": "fill", "on": "rims", "c": 0.8, "gain": 0.32, "gate": {"pat": KICK, "step": 0.25, "decay": 0.6}},
 "snare": {"fx": "blades", "on": "tubes", "seq": ["0", "1", "2", "012"], "step": 1, "rise": 0.1, "keep": 0,
           "c": 0.65, "ctip": 1, "gain": 0.3, "gate": {"pat": SNARE, "step": 0.25, "decay": 0.8}},
 "pulse": {"fx": "fill", "on": "rims", "pal": "ransom", "c": 0.6, "gain": 0.2,
           "gate": {"pat": "x", "step": 2, "decay": 1.8, "floor": 0.15}},
 "static": {"fx": "twinkle", "on": "shell", "rate": 4, "sharp": 3, "dens": 0.4, "pal": "static", "c": 0.6,
            "spread": 0.8, "seed": 23, "gain": 0.1},
 "lines": {"fx": "grad", "on": "shell", "axis": "y", "scale": 3, "speed": -0.25, "lo": 0, "hi": 0.7,
           "pal": "term", "gain": 0.045},
 "ring": {"fx": "sweep", "on": "shell", "axis": "r", "shape": "p", "mode": "band", "from": 0, "to": 1.2, "width": 0.25}},
"scenes": []}
S = tr["scenes"].append
PUMP = {"pat": KICK, "step": 0.25, "depth": 0.2, "decay": 0.5}

S({"name": "dark", "from": -1, "to": 0, "pal": "term", "layers": [{"use": "cursor", "gain": [0, 0.4]}]})
S({"name": "boot", "from": 0, "to": "main", "pal": "term", "layers": [
  {"use": "cursor"}, {"use": "lines", "gain": [0.0, 0.06]}]})
MAIN = [{"use": "worm"}, {"use": "rimsK", "pal": "term"}, {"use": "snare", "pal": "term", "env": {"in": 1}},
        {"use": "lines"}, {"use": "cursor", "gain": 0.3}]
S({"name": "main", "from": "main", "to": "red", "pal": "term", "pump": PUMP, "layers": MAIN})
S({"name": "red", "from": "red", "to": "ransom", "pal": "mix", "pump": PUMP, "layers": [
  {"use": "worm", "pal": "mix", "c": [0.1, 0.9]}, {"use": "rimsK", "pal": "mix", "c": [0.1, 0.9]},
  {"use": "snare", "pal": "mix", "c": [0.1, 0.9]}, {"use": "lines", "pal": "mix"}]})
S({"name": "ransom", "from": "ransom", "to": "verse", "pal": "ransom", "layers": [
  {"use": "pulse"}, {"use": "encrypt"}]})
S({"name": "verse", "from": "verse", "to": "kicks", "pal": "term", "layers": [
  {"use": "cursor", "gain": 0.4}, {"use": "lines", "gain": 0.06},
  {"use": "worm", "rate": 1, "gain": 0.22},
  {"fx": "fill", "on": "rims", "pal": "term", "c": 0.7, "gain": 0.3,
   "gate": {"pat": "x", "step": 32, "decay": 3}}]})
S({"name": "kicks", "from": "kicks", "to": "main2", "pal": "mix", "out": 0.5, "layers": [
  {"use": "rimsK", "pal": "mix", "c": [0.1, 0.9], "gate": {"pat": "x.......x.......", "step": 0.25, "decay": 0.6}},
  {"use": "worm", "pal": "mix", "c": [0.2, 0.9], "rate": {"kicks": 1, "50": 2, "stutter": 4}, "gain": 0.26},
  {"use": "encrypt", "on": "tubes", "pal": "mix", "gain": 0.24}]})
S({"name": "main2", "from": "main2", "to": "sparse", "pal": "ransom", "pump": PUMP, "layers": [
  {"use": "worm", "pal": "ransom"}, {"use": "rimsK", "pal": "ransom"}, {"use": "snare", "pal": "ransom"},
  {"use": "static"}, {"use": "lines", "pal": "ransom"}]})
S({"name": "sparse", "from": "sparse", "to": "drop", "pal": "ransom", "out": 0.5, "layers": [
  {"use": "pulse", "gain": {"sparse": 0.25, "ransom2": 0.18}},
  {"use": "encrypt", "gain": {"sparse": 0, "ransom2": 0.28}, "from": {"sparse": -0.05}},
  {"use": "cursor", "pal": "ransom", "gain": {"sparse": 0.4, "ransom2": 0}},
  {"use": "static", "gain": {"sparse": 0.06, "ransom2": 0.0, "86": 0.08}}]})
S({"name": "drop", "from": "drop", "to": "final", "pal": "ransom", "pump": dict(PUMP, depth=0.26), "layers": [
  {"use": "worm", "pal": "ransom", "rate": 6.5, "life": 1.2}, {"use": "rimsK", "pal": "ransom"},
  {"use": "snare", "pal": "ransom", "env": {"in": 1}}, {"use": "static", "gain": 0.08},
  {"use": "lines", "pal": "ransom", "speed": -0.5}]})
S({"name": "final", "from": "final", "to": "outro", "pal": "mix", "pump": PUMP, "layers": [
  {"use": "worm", "pal": "mix", "c": {"final": 0.1, "108": 0.9, "112": 0.1, "116": 0.9}},
  {"use": "rimsK", "pal": "mix", "c": {"final": 0.1, "108": 0.9, "112": 0.1, "116": 0.9}},
  {"use": "snare", "pal": "mix", "c": {"final": 0.1, "108": 0.9, "112": 0.1, "116": 0.9}},
  {"use": "lines", "pal": "term"}]})
S({"name": "outro", "from": "outro", "to": "end", "pal": "term", "layers": [
  {"use": "cursor", "gain": {"outro": 0.45, "122": 0.25, "123.5": 0}}]})

HIT = lambda name, at, pal, c=0.8, beats=2: {"name": name, "at": at, "beats": beats, "pal": pal, "layers": [
  {"fx": "fill", "on": "rims", "c": c, "gain": [0.3, 0]}, {"use": "ring", "c": c, "gain": 0.6}]}
tr["hits"] = [
  HIT("INFECT", "main", "term", 0.85),
  HIT("RED", "red", "ransom", 0.75),
  HIT("AGAIN", "main2", "ransom", 0.8),
  {"name": "WANNACRY", "at": 81, "beats": 20, "layers": [
    {"fx": "preset", "name": "text", "on": "face", "fit": True, "mix": "over", "env": {"in": 2, "out": 3},
     "params": {"text": "WANNACRY", "color": "ransom@0.75"}}]},
  {"name": "DROP", "at": "drop", "beats": 2, "layers": [
    {"fx": "fill", "on": "rims", "pal": "white", "c": 1, "gain": [0.3, 0]},
    {"fx": "fill", "on": "shell", "pal": "white", "c": 1, "gain": [0.24, 0]},
    {"use": "ring", "pal": "white", "c": 1}]},
  HIT("FINAL", "final", "term", 0.85)]

save(tr, os.path.join("shows", "scenes", BASE + ".scene.json"))
