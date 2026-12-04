"""The Veldt (Tommy Trash Remix), deadmau5: a lighter custom treatment.  Run from the repo root:
    python3 tools/showkit/songs/veldttt/write_treatment.py
    python3 mau5scene.py compile "deadmau5 - The Veldt - Tommy Trash Remix"
"""
import os, sys
KIT = os.path.join(os.getcwd(), "tools", "showkit")
sys.path.insert(0, KIT)
from fmt import save

BASE = "deadmau5 - The Veldt - Tommy Trash Remix"
KICK = "x...x...x...x..."          # four on the floor
HALF = "x.......x......."          # the intro's kick on 1 and 3
CLAP = "....x.......x..."          # clap on 2 and 4

tr = {"v": 1, "show": BASE, "lead": 0,
"about": ("Bars of a measured grid, shows/scenes/deadmau5 - The Veldt - Tommy Trash Remix.beats: bar b starts "
 "at 0.199 + 1.875 b seconds (128.000 BPM, four on the floor, clap on 2 and 4), 220 bars, flat within 9 ms. "
 "Phrases turn on bars 16, 32, 36, 44, 60, 76, 92, 108, 116, 132, 148, 172, 188. "
 "The nursery at night, the walls of the story's room as screens. The savanna is drawn in scan lines that "
 "roll up the dome like a refreshing display, screen teal, with amber glints in the dark grass. Builds "
 "warm the screen from the jaw up. In the drops the herd runs: a band races ear to ear across the whole "
 "helmet every bar, the rims chase on the kick and the clap goes up the tubes, and the scan lines pump. "
 "The second drop block turns ultraviolet and the herd runs both ways. The breakdown is the bare screen "
 "with the title once. The last drop has white once on its first beat; the outro lets the screen roll "
 "down and switch off. The two scan-line and stampede motifs carry the song; it shares nothing with the "
 "original mix's sunrise show."),
"marks": {"hats": 16, "pad": 32, "voice": 36, "voice2": 44, "build": 60, "climb": 68, "drop": 76,
          "drop_b": 92, "bare": 108, "bright": 116, "kickin": 124, "build2": 132, "riser": 140,
          "drop2": 148, "pre": 168, "groove": 172, "outro": 188, "tail": 204, "end": 210},
"palettes": {
 "screen": [[0, 0, 0], [0, 22, 26], [0, 110, 120], [60, 220, 200], [200, 255, 240]],
 "amber": [[0, 0, 0], [50, 15, 0], [200, 90, 0], [255, 170, 40], [255, 230, 150]],
 "uv": [[0, 0, 0], [25, 0, 45], [110, 0, 190], [200, 80, 255], [240, 200, 255]],
 "warm": [[0, 110, 120], [120, 140, 60], [230, 120, 20], [255, 170, 40]],
 "white": [[200, 255, 240], [255, 255, 255]]},
"motifs": {
 # the walls are screens: scan lines rolling up the dome (a palette through black makes the lines)
 "scan": {"fx": "grad", "on": "shell", "axis": "y", "scale": 4, "speed": 0.125, "lo": 0, "hi": 0.75,
          "pal": "screen", "gain": 0.12},
 "glints": {"fx": "twinkle", "on": "shell", "rate": 0.5, "sharp": 8, "dens": 0.25, "pal": "amber", "c": 0.8,
            "spread": 0.2, "seed": 7, "gain": 0.4},
 # the herd: a band racing ear to ear across the whole helmet once a bar
 "herd": {"fx": "sweep", "on": "all", "axis": "x", "shape": "saw", "speed": 0.25, "mode": "band", "width": 0.14,
          "from": -0.15, "to": 1.15, "pal": "amber", "c": 0.75, "gain": 0.3},
 "herdback": {"fx": "sweep", "on": "all", "axis": "x", "shape": "saw", "speed": 0.25, "mode": "band", "width": 0.14,
              "from": 1.15, "to": -0.15, "pal": "uv", "c": 0.75, "gain": 0.26},
 "chase": {"fx": "grad", "on": "rims", "axis": "a", "scale": 2, "speed": 0.5, "lo": 0, "hi": 1,
           "pal": "screen", "gain": 0.32, "gate": {"pat": KICK, "step": 0.25, "decay": 0.7, "floor": 0.2}},
 "clap": {"fx": "blades", "on": "tubes", "seq": ["012"], "step": 1, "rise": 0.1, "keep": 0, "pal": "screen",
          "c": 0.65, "ctip": 1, "gain": 0.3, "gate": {"pat": CLAP, "step": 0.25, "decay": 0.8}},
 "rimsK": {"fx": "fill", "on": "rims", "c": 0.75, "gain": 0.3, "gate": {"pat": KICK, "step": 0.25, "decay": 0.6}},
 "warmup": {"fx": "sweep", "on": "shell", "axis": "y", "shape": "p", "mode": "fill", "soft": 0.2, "from": -0.1, "to": 1.05,
            "pal": "warm", "c": 0.7},
 "charge": {"fx": "sweep", "on": "tubes", "axis": "al", "shape": "p", "mode": "fill", "soft": 0.12, "from": -0.05,
            "to": 1.0, "pal": "amber", "c": 0.6, "cgrad": 0.3, "gain": 0.26},
 "ring": {"fx": "sweep", "on": "shell", "axis": "r", "shape": "p", "mode": "band", "from": 0, "to": 1.2, "width": 0.25}},
"scenes": []}
S = tr["scenes"].append
PUMP = {"pat": KICK, "step": 0.25, "depth": 0.2, "decay": 0.5}

S({"name": "dark", "from": -1, "to": 0, "pal": "screen", "layers": [{"use": "scan", "gain": [0, 0.06]}]})
S({"name": "intro", "from": 0, "to": "pad", "pal": "screen", "layers": [
  {"use": "scan", "gain": {"0": 0.05, "hats": 0.08}},
  {"use": "rimsK", "gate": {"pat": HALF, "step": 0.25, "decay": 0.6}, "gain": {"0": 0.22, "hats": 0.3}},
  {"use": "glints", "gain": {"0": 0, "hats": 0.3}, "env": {"in": 4}}]})
S({"name": "pad", "from": "pad", "to": "voice", "pal": "screen", "layers": [
  {"use": "scan", "speed": -0.0625, "gain": [0.08, 0.02]}, {"use": "glints", "gain": [0.3, 0.1]}]})
S({"name": "voice", "from": "voice", "to": "build", "pal": "screen", "layers": [
  {"use": "scan", "speed": 0.0625, "gain": {"voice": 0.06, "voice2": 0.09}},
  {"use": "glints", "gain": 0.3},
  {"fx": "sweep", "on": "tubes", "axis": "al", "shape": "saw", "speed": 0.25, "mode": "band", "width": 0.3,
   "from": -0.2, "to": 1.2, "pal": "screen", "c": 0.7, "gain": {"voice": 0, "voice2": 0.24}},
  {"fx": "fill", "on": "rims", "c": 0.6, "gain": 0.1, "gate": {"pat": "x", "step": 4, "decay": 3, "floor": 0.3}}]})
S({"name": "build", "from": "build", "to": "drop", "pal": "warm", "out": 0.5, "layers": [
  {"use": "scan", "pal": "warm", "speed": {"build": 0.125, "climb": 0.25, "72": 0.5}, "gain": 0.09},
  {"use": "warmup", "gain": {"build": 0, "climb": 0.03, "72": 0.06, "74": 0.1}},
  {"use": "charge", "gain": {"build": 0, "72": 0.26}},
  {"use": "rimsK", "gain": {"build": 0, "climb": 0.2, "72": 0.32}}]})
DROP = [{"use": "scan", "gain": 0.1}, {"use": "herd"}, {"use": "chase"}, {"use": "clap", "env": {"in": 1}},
        {"use": "glints", "gain": 0.25}]
S({"name": "drop", "from": "drop", "to": "drop_b", "pal": "screen", "pump": PUMP, "layers": DROP})
S({"name": "drop_b", "from": "drop_b", "to": "bare", "pal": "uv", "pump": PUMP, "layers": [
  {"use": "scan", "pal": "uv", "gain": 0.09}, {"use": "herd", "gain": 0.22}, {"use": "herdback", "gain": 0.22},
  {"use": "chase", "pal": "uv"}, {"use": "clap", "pal": "uv"}]})
S({"name": "bare", "from": "bare", "to": "bright", "pal": "screen", "layers": [
  {"use": "scan", "speed": 0.03125, "gain": 0.045}, {"use": "glints", "gain": 0.2}]})
S({"name": "bright", "from": "bright", "to": "build2", "pal": "screen", "layers": [
  {"use": "scan", "gain": 0.09}, {"use": "glints", "gain": 0.3},
  {"fx": "sweep", "on": "tubes", "axis": "al", "shape": "saw", "speed": 0.5, "mode": "band", "width": 0.25,
   "from": -0.2, "to": 1.2, "pal": "screen", "c": 0.7, "gain": 0.24},
  {"use": "rimsK", "gain": {"bright": 0, "kickin": 0.28}}]})
S({"name": "build2", "from": "build2", "to": "drop2", "pal": "warm", "out": 0.5, "layers": [
  {"use": "scan", "pal": "warm", "speed": {"build2": 0.125, "riser": 0.25, "144": 0.5}, "gain": [0.05, 0.1]},
  {"use": "glints", "gain": [0.3, 0.1]},
  {"use": "warmup", "gain": {"build2": 0, "riser": 0.03, "144": 0.06, "146": 0.1}},
  {"use": "charge", "gain": {"build2": 0, "144": 0.26}},
  {"use": "rimsK", "gain": {"build2": 0, "140": 0.22, "144": 0.32}}]})
S({"name": "drop2", "from": "drop2", "to": "pre", "pal": "screen", "pump": dict(PUMP, depth=0.26), "layers": DROP})
S({"name": "pre", "from": "pre", "to": "groove", "pal": "uv", "out": 0.5, "layers": [
  {"use": "scan", "pal": "uv", "speed": 0.5, "gain": 0.09}, {"use": "charge", "pal": "uv", "gain": 0.2},
  {"use": "rimsK", "gate": {"pat": HALF, "step": 0.25, "decay": 0.6}}]})
S({"name": "groove", "from": "groove", "to": "outro", "pal": "uv", "pump": PUMP, "layers": [
  {"use": "scan", "pal": "uv", "gain": 0.09}, {"use": "herd", "gain": 0.2}, {"use": "herdback", "gain": 0.2},
  {"use": "chase", "pal": "uv"}, {"use": "clap", "pal": "uv", "gain": 0.26}]})
S({"name": "outro", "from": "outro", "to": "tail", "pal": "screen", "layers": [
  {"use": "scan", "speed": -0.125, "gain": [0.09, 0.03]}, {"use": "rimsK", "gain": [0.3, 0.15]},
  {"use": "glints", "gain": [0.25, 0.1]}]})
S({"name": "tail", "from": "tail", "to": "end", "pal": "screen", "layers": [
  {"fx": "sweep", "on": "shell", "axis": "y", "shape": "p", "mode": "band", "width": 0.1, "from": 0.95,
   "to": 0.55, "pal": "screen", "c": 0.8, "gain": {"tail": 0.3, "207": 0.15, "209": 0}}]})

HIT = lambda name, at, pal, c=0.8, beats=2: {"name": name, "at": at, "beats": beats, "pal": pal, "layers": [
  {"fx": "fill", "on": "rims", "c": c, "gain": [0.3, 0]}, {"use": "ring", "c": c, "gain": 0.6}]}
tr["hits"] = [
  HIT("DROP", "drop", "screen", 0.8),
  HIT("UV", "drop_b", "uv", 0.8),
  {"name": "THE VELDT", "at": 109, "beats": 22, "layers": [
    {"fx": "preset", "name": "text", "on": "face", "fit": True, "mix": "over", "env": {"in": 2, "out": 3},
     "params": {"text": "THE VELDT", "color": "screen@0.8"}}]},
  {"name": "DROP2", "at": "drop2", "beats": 2, "layers": [
    {"fx": "fill", "on": "rims", "pal": "white", "c": 1, "gain": [0.3, 0]},
    {"fx": "fill", "on": "shell", "pal": "white", "c": 1, "gain": [0.24, 0]},
    {"use": "ring", "pal": "white", "c": 1}]},
  HIT("GROOVE", "groove", "uv", 0.7)]

save(tr, os.path.join("shows", "scenes", BASE + ".scene.json"))
