"""Sad Machine (Porter Robinson): the treatment.  Run from the repo root:
    python3 tools/showkit/songs/sadmachine/write_treatment.py
    python3 mau5scene.py compile "Porter Robinson - Sad Machine"
"""
import os, sys
KIT = os.path.join(os.getcwd(), "tools", "showkit")
sys.path.insert(0, KIT)
from fmt import save

BASE = "Porter Robinson - Sad Machine"
KICK = "x.......x......."          # half time at 177: kick on 1 and 3
SNARE = "........x......."         # snare on 3

tr = {"v": 1, "show": BASE, "lead": 0,
"about": ("Bars of a measured grid, shows/scenes/Porter Robinson - Sad Machine.beats: bar b starts at "
 "1.064 + 1.356 b seconds (177.00 BPM, drums in half time, kick on 1 and 3 and the snare on 3), 258 bars; "
 "at 289.93 s the track is edited and the music comes back 48 ms late, and the grid holds for it. "
 "Phrases turn on bars 2, 10, 18... and each drop has one silent bar before it (81, 193). "
 "Last light. The two ears are the two people in the song: the left ear is the machine, cold cyan, "
 "the right ear is the human, warm rose, and the shell between them is the dead world they reach across. "
 "The intro is a boot: one power light on the brow and the machine's tubes charging a segment at a time. "
 "In the hook the machine dreams in Worlds pastels, alone, the human's ear dark. The bare verse is grey "
 "snow with a small rose light wandering through it, and the title crosses the face once. Then they call "
 "to each other, ear to ear in turn, faster as the verse builds, and a light starts to travel between "
 "them; on the silent bar the two meet in the middle. The drops are the connection: the face filled cyan "
 "to rose with the seam swaying between them, the light passing ear to ear on the bar, the kick on both "
 "rims and the snare up both ears together. The second block is a sunrise climbing the face, the third "
 "has everything. The breakdown loses the signal to static and silence and reboots; the second verse is "
 "the memory of the first, warmer; the last drop is the same connection with white once, on its first "
 "beat. Then the song's sadness: the human's ear goes out first, the face drains back to cyan, and the "
 "machine is alone with its power light until that goes out too. Shell layers stay near the shell's "
 "budget and nothing on it pulses faster than a beat; verses and the outro are dark so the drops land."),
"marks": {"boot": 2, "dream": 18, "dream2": 26, "alone": 34, "glimmer": 38, "calls": 50, "closer": 66,
          "build": 74, "touch": 81, "drop": 82, "drop_b": 98, "drop_c": 114, "lost": 130, "reboot": 138,
          "memory": 145, "hush": 170, "longing": 177, "touch2": 193, "final": 194, "final_b": 210,
          "fade": 226, "lonely": 234, "off": 249, "end": 257},
"palettes": {
 "steel": [[0, 0, 0], [0, 18, 40], [0, 90, 150], [60, 190, 255], [200, 240, 255]],
 "rose": [[0, 0, 0], [45, 0, 22], [190, 20, 85], [255, 90, 150], [255, 200, 225]],
 "dream": {"stops": [[255, 80, 160], [140, 60, 255], [40, 190, 230], [120, 255, 200], [255, 80, 160]], "wrap": True},
 "bridge": [[30, 160, 255], [120, 160, 255], [200, 120, 230], [255, 90, 160]],
 "ash": [[0, 0, 0], [25, 26, 34], [110, 116, 132], [210, 215, 230]],
 "dawn": [[0, 0, 0], [70, 0, 50], [230, 50, 50], [255, 140, 30], [255, 225, 140]],
 "white": [[255, 160, 210], [255, 255, 255]]},
"motifs": {
 "power": {"fx": "orb", "on": "shell", "x": 0, "y": 150, "rad": 16, "soft": 18, "pal": "steel", "c": 0.75, "gain": 0.5},
 # a battery bar: the tubes fill from the bottom over the whole scene
 "charge": {"fx": "sweep", "on": "tubes1", "axis": "al", "shape": "p", "mode": "fill", "soft": 0.12,
            "from": -0.05, "to": 1.0, "pal": "steel", "c": 0.6, "cgrad": 0.3, "gain": 0.3},
 "dream": {"fx": "grad", "on": "shell", "axis": "y", "axis2": "x", "scale": 1.2, "speed": 0.03125, "warp": 0.25,
           "wscale": 1.2, "wspeed": 0.0625, "lo": 0, "hi": 1, "pal": "dream", "gain": 0.15},
 "machine": {"fx": "grad", "on": "tubes1", "axis": "al", "axis2": "al", "scale": 1.0, "speed": -0.25, "warp": 0.15,
             "wscale": 2, "wspeed": 0.125, "lo": 0.15, "hi": 0.95, "pal": "steel", "gain": 0.3},
 # in the drops the tubes breathe on the kick instead of burning flat: the motion reads, and it halves their cost
 "machineK": {"use": "machine", "gain": 0.24, "gate": {"pat": KICK, "step": 0.25, "decay": 1.2, "floor": 0.3}},
 "humanK": {"use": "human", "gain": 0.24, "gate": {"pat": KICK, "step": 0.25, "decay": 1.2, "floor": 0.3}},
 "human": {"fx": "grad", "on": "tubes2", "axis": "al", "axis2": "al", "scale": 1.0, "speed": -0.25, "warp": 0.15,
           "wscale": 2, "wspeed": 0.125, "lo": 0.15, "hi": 0.95, "pal": "rose", "gain": 0.3},
 "kickL": {"fx": "fill", "on": "rim1", "pal": "steel", "c": 0.85, "gain": 0.55, "gate": {"pat": KICK, "step": 0.25, "decay": 0.7}},
 "kickR": {"fx": "fill", "on": "rim2", "pal": "rose", "c": 0.85, "gain": 0.55, "gate": {"pat": KICK, "step": 0.25, "decay": 0.7}},
 # one layer for both rims: across the helmet, so the machine's rim is cyan and the human's rose
 "kicks": {"fx": "grad", "on": "rims", "axis": "x", "scale": 1.0, "speed": 0, "lo": 0, "hi": 1, "pal": "bridge",
           "gain": 0.4, "gate": {"pat": KICK, "step": 0.25, "decay": 0.7}},
 "snare": {"fx": "blades", "on": "tubes", "seq": ["012"], "step": 1, "rise": 0.1, "keep": 0, "pal": "bridge",
           "c": 0.5, "ctip": 1, "gain": 0.33, "gate": {"pat": SNARE, "step": 0.25, "decay": 0.9}},
 "snow": {"fx": "twinkle", "on": "shell", "rate": 0.25, "sharp": 6, "dens": 0.3, "pal": "ash", "c": 0.8,
          "spread": 0.15, "seed": 5, "gain": 0.4},
 "wander": {"fx": "orb", "on": "shell", "x": 0, "y": 110, "rad": 26, "soft": 30, "wx": 120, "wy": 40,
            "xf": 0.03125, "yf": 0.046875, "pal": "rose", "c": 0.75, "gain": 0.45},
 "callL": {"fx": "blades", "on": "ear1", "side": "ear1", "seq": ["012"], "step": 2, "rise": 0.3, "keep": 0.2,
           "pal": "steel", "c": 0.6, "ctip": 0.95, "gain": 0.4, "gate": {"pat": "x.......", "step": 0.5, "decay": 2}},
 "callR": {"fx": "blades", "on": "ear2", "side": "ear2", "seq": ["012"], "step": 2, "rise": 0.3, "keep": 0.2,
           "pal": "rose", "c": 0.6, "ctip": 0.95, "gain": 0.4, "gate": {"pat": "....x...", "step": 0.5, "decay": 2}},
 "calls": [{"use": "callL"}, {"use": "callR"}],
 "beam": {"fx": "orb", "on": "all", "x": 0, "y": 240, "rad": 70, "soft": 80, "wx": 230, "xf": 0.125,
          "pal": "bridge", "cgrad": 0.9, "c": 0.5, "gain": 0.5},
 "seam": {"fx": "grad", "on": "shell", "axis": "x", "axis2": "y", "scale": 1.0, "speed": 0, "warp": 0.18,
          "wscale": 0.8, "wspeed": 0.0625, "lo": 0, "hi": 1, "pal": "bridge", "gain": 0.2},
 "sun": {"fx": "orb", "on": "all", "x": 10, "rad": 120, "soft": 140, "pal": "dawn", "c": 0.75, "cgrad": 0.5, "gain": 0.4},
 "static": {"fx": "twinkle", "on": "shell", "rate": 3, "sharp": 2, "dens": 0.5, "pal": "ash", "c": 0.6, "seed": 9, "gain": 0.2},
 "rise": {"fx": "sweep", "on": "shell", "axis": "y", "shape": "p", "mode": "fill", "soft": 0.15, "from": -0.1, "to": 1.05},
 "front": {"fx": "sweep", "on": "shell", "axis": "y", "shape": "p", "mode": "band", "width": 0.12, "from": -0.1, "to": 1.05},
 "drain": {"fx": "sweep", "on": "shell", "axis": "y", "shape": "p", "mode": "fill", "soft": 0.2, "from": 1.1, "to": -0.15},
 "ring": {"fx": "sweep", "on": "shell", "axis": "r", "shape": "p", "mode": "band", "from": 0, "to": 1.2, "width": 0.25},
 "glints": {"fx": "twinkle", "on": "shell", "rate": 0.5, "sharp": 8, "dens": 0.35, "pal": "dream", "c": 0.5,
            "spread": 0.5, "seed": 21, "gain": 0.45}},
"scenes": []}
S = tr["scenes"].append
PUMP = {"pat": KICK, "step": 0.25, "depth": 0.22, "decay": 0.6}

# --- the boot
S({"name": "dark", "from": -1, "to": "boot", "layers": [{"use": "power", "gain": [0, 0.3], "env": {"in": 4}}]})
S({"name": "boot", "from": "boot", "to": "dream", "pal": "steel", "out": 0.5, "layers": [
  {"use": "power", "gain": {"boot": 0.35, "10": 0.5},
   "gate": {"pat": "x...", "step": 1, "decay": 3, "floor": 0.4}},
  {"use": "charge", "gain": [0.15, 0.35]},
  {"use": "snow", "gain": [0.15, 0.3], "env": {"in": 8}},
  {"use": "dream", "gain": {"boot": 0, "10": 0.04, "14": 0.08}, "env": {"in": 4}},
  {"use": "front", "pal": "steel", "c": [0.4, 0.8], "gain": {"boot": 0, "16": 0.3}}]})
# --- the machine dreams, alone
DREAM = [{"use": "dream"}, {"use": "machine"}, {"use": "kickL"}, {"use": "power", "gain": 0.3},
         {"fx": "blades", "on": "ear1", "side": "ear1", "seq": ["012"], "step": 1, "rise": 0.1, "keep": 0, "pal": "steel",
          "c": 0.6, "ctip": 1, "gain": 0.45, "gate": {"pat": SNARE, "step": 0.25, "decay": 0.9}}]
S({"name": "dream", "from": "dream", "to": "dream2", "pal": "dream", "pump": PUMP, "layers": DREAM})
S({"name": "dream2", "from": "dream2", "to": "alone", "pal": "dream", "pump": PUMP, "layers": DREAM + [{"use": "glints"}]})
# --- alone in the snow; a rose light; the title
S({"name": "alone", "from": "alone", "to": "calls", "pal": "ash", "layers": [
  {"use": "snow", "gain": 0.35},
  {"use": "power", "gain": 0.25},
  {"use": "wander", "gain": {"alone": 0, "glimmer": 0.4}, "env": {"in": 6}},
  {"fx": "fill", "on": "rim2", "pal": "rose", "c": 0.6, "gain": {"alone": 0, "glimmer": 0.12, "44": 0.2},
   "gate": {"pat": "x", "step": 4, "decay": 3, "floor": 0.3}}]})
# --- calling across
S({"name": "calls", "from": "calls", "to": "closer", "pal": "bridge", "layers": [
  {"use": "snow", "gain": 0.15},
  {"use": "calls"},
  {"use": "wander", "gain": 0.3},
  {"use": "seam", "gain": [0.02, 0.07]},
  {"use": "kicks", "gain": 0.25}]})
S({"name": "closer", "from": "closer", "to": "touch", "pal": "bridge", "out": 0.5, "layers": [
  {"use": "callL", "gate": {"pat": "x...", "step": 0.5, "decay": 1}},
  {"use": "callR", "gate": {"pat": "..x.", "step": 0.5, "decay": 1}},
  {"use": "beam", "xf": {"closer": 0.0625, "build": 0.125}, "gain": [0.15, 0.4]},
  {"use": "seam", "gain": [0.04, 0.09]},
  {"use": "kicks", "gain": [0.22, 0.38]},
  {"use": "rise", "pal": "bridge", "c": [0.3, 0.7], "gain": {"closer": 0, "build": 0.03, "77": 0.06, "79": 0.09}}]})
S({"name": "touch", "from": "touch", "to": "drop", "pal": "bridge", "layers": [
  {"use": "beam", "wx": 0, "y": 150, "rad": 20, "soft": 30, "c": 0.5, "gain": 0.45, "env": {"in": 2}}]})
# --- the connection
CONNECT = [{"use": "seam"}, {"use": "machineK", "env": {"in": 1}}, {"use": "humanK", "env": {"in": 1}},
           {"use": "kicks"}, {"use": "snare"}, {"use": "beam", "xf": 0.125, "gain": 0.35}]
S({"name": "connect", "from": "drop", "to": "drop_b", "pal": "bridge", "pump": PUMP, "out": 2, "layers": CONNECT})
S({"name": "sunrise", "from": "drop_b", "to": "drop_c", "pal": "dawn", "pump": PUMP, "out": 2, "layers": [
  {"use": "sun", "y": [-140, 230]}, {"use": "machineK", "gain": 0.18}, {"use": "humanK", "gain": 0.18},
  {"use": "kicks"}, {"use": "snare", "pal": "dawn", "c": 0.7}, {"use": "seam", "gain": 0.07}]})
S({"name": "together", "from": "drop_c", "to": "lost", "pal": "bridge", "pump": PUMP, "layers": [
  {"use": "seam", "gain": 0.16}, {"use": "sun", "y": 230, "gain": 0.25}, {"use": "machineK"}, {"use": "humanK"},
  {"use": "kicks"}, {"use": "snare"}]})
# --- the signal is lost, and comes back
S({"name": "lost", "from": "lost", "to": "reboot", "pal": "ash", "layers": [
  {"use": "static", "gain": [0.22, 0.0]},
  {"use": "drain", "pal": "bridge", "c": 0.5, "gain": 0.08},
  {"use": "power", "gain": {"lost": 0.0, "133": 0.3},
   "gate": {"pat": "x.x...x.", "step": 0.5, "decay": 0.3, "floor": 0.0}}]})
S({"name": "reboot", "from": "reboot", "to": "memory", "pal": "steel", "layers": [
  {"use": "charge", "gain": [0.15, 0.35]},
  {"use": "charge", "on": "tubes2", "pal": "rose", "gain": [0.12, 0.32]},
  {"use": "power", "gain": [0.3, 0.5]},
  {"use": "rise", "pal": "bridge", "c": [0.3, 0.6], "gain": [0.0, 0.06]}]})
# --- the memory of it
S({"name": "memory", "from": "memory", "to": "hush", "pal": "dream", "pump": dict(PUMP, depth=0.12), "layers": [
  {"use": "dream", "gain": 0.08, "speed": 0.015625},
  {"use": "calls", "gain": 0.26},
  {"use": "beam", "xf": 0.0625, "gain": 0.24},
  {"use": "kicks", "gain": 0.28},
  {"use": "snow", "pal": "dream", "gain": 0.12}]})
S({"name": "hush", "from": "hush", "to": "longing", "pal": "dream", "layers": [
  {"use": "dream", "gain": [0.06, 0.03]}, {"use": "wander", "gain": 0.32}, {"use": "snow", "gain": 0.16}]})
S({"name": "longing", "from": "longing", "to": "touch2", "pal": "bridge", "out": 0.5, "layers": [
  {"use": "callL", "gate": {"pat": "x...", "step": 0.5, "decay": 1}},
  {"use": "callR", "gate": {"pat": "..x.", "step": 0.5, "decay": 1}},
  {"use": "beam", "xf": {"longing": 0.125, "185": 0.25}, "gain": [0.25, 0.42]},
  {"use": "seam", "gain": [0.04, 0.1]},
  {"use": "kicks", "gain": [0.25, 0.4]},
  {"use": "rise", "pal": "bridge", "c": [0.3, 0.8], "gain": {"longing": 0, "185": 0.03, "189": 0.07, "191": 0.1}}]})
S({"name": "touch2", "from": "touch2", "to": "final", "like": "touch"})
# --- the last connection
S({"name": "final", "from": "final", "to": "final_b", "pal": "bridge", "pump": dict(PUMP, depth=0.3), "out": 2,
   "layers": CONNECT[:5] + [{"use": "sun", "y": [-140, 230], "gain": 0.3}]})
S({"name": "final_b", "from": "final_b", "to": "fade", "pal": "bridge", "pump": dict(PUMP, depth=0.3), "layers": [
  {"use": "seam", "gain": 0.16}, {"use": "sun", "y": 230, "gain": 0.25}, {"use": "machineK"}, {"use": "humanK"},
  {"use": "kicks"}, {"use": "snare"}]})
# --- the human goes first, then the machine
S({"name": "fade", "from": "fade", "to": "lonely", "pal": "bridge", "layers": [
  {"use": "seam", "gain": [0.1, 0.0]},
  {"use": "human", "gain": [0.22, 0.0]},
  {"use": "machine", "gain": [0.22, 0.15]},
  {"use": "snow", "gain": [0.0, 0.3], "env": {"in": 4}}]})
S({"name": "lonely", "from": "lonely", "to": "off", "pal": "steel", "layers": [
  {"use": "machine", "gain": [0.2, 0.08], "speed": -0.0625},
  {"use": "power", "gain": 0.4, "gate": {"pat": "x...", "step": 1, "decay": 3, "floor": 0.4}},
  {"use": "snow", "gain": [0.3, 0.15]}]})
S({"name": "off", "from": "off", "to": "end", "pal": "steel", "layers": [
  {"use": "power", "gain": {"off": 0.35, "251": 0.25, "253": 0.12, "255": 0.05, "256": 0}, "gate": {"pat": "x...", "step": 1, "decay": 3, "floor": 0.3}}]})

HIT = lambda name, at, pal, c=0.8, beats=2: {"name": name, "at": at, "beats": beats, "pal": pal, "layers": [
  {"fx": "fill", "on": "rims", "c": c, "gain": [0.3, 0]}, {"use": "ring", "c": c, "gain": 0.6}]}
tr["hits"] = [
  HIT("DREAM", "dream", "dream", 0.6),
  {"name": "SAD MACHINE", "at": 35, "beats": 20, "layers": [
    {"fx": "preset", "name": "text", "on": "face", "fit": True, "mix": "over", "env": {"in": 2, "out": 3},
     "params": {"text": "SAD MACHINE", "color": "ash@0.8"}}]},
  HIT("CONNECT", "drop", "bridge", 0.6),
  HIT("SUN", "drop_b", "dawn", 0.8),
  HIT("TOGETHER", "drop_c", "bridge", 0.5),
  {"name": "FINAL", "at": "final", "beats": 2, "layers": [
    {"fx": "fill", "on": "rims", "pal": "white", "c": 1, "gain": [0.3, 0]},
    {"fx": "fill", "on": "shell", "pal": "white", "c": 1, "gain": [0.24, 0]},
    {"use": "ring", "pal": "white", "c": 1}]},
  HIT("AGAIN", "final_b", "bridge", 0.6)]

save(tr, os.path.join("shows", "scenes", BASE + ".scene.json"))
