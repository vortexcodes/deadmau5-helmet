"""Self Aware (Temper City): the treatment.  Run from the repo root:
    python3 tools/showkit/songs/selfaware/write_treatment.py
    python3 mau5scene.py compile "Temper City - Self Aware"
"""
import os, sys
KIT = os.path.join(os.getcwd(), "tools", "showkit")
sys.path.insert(0, KIT)
from fmt import save

BASE = "Temper City - Self Aware"
KICK = "x...x.........x."          # kick on 1 and 2, a push on the last-but-one 16th
SNARE = "........x......."         # snare on 3
EYE = {"y_lo": 30, "y_hi": 182, "x_half": 160}


def sprite(name, color, **kw):
    return {"fx": "preset", "name": "sprite", "on": "shell", "mix": "over",
            "params": dict(EYE, sprite=name, color=color, **kw)}


tr = {"v": 1, "show": BASE, "lead": 0,
"about": ("Bars of a measured grid, shows/scenes/Temper City - Self Aware.beats: bar b starts at "
 "0.125 + 1.481 b seconds (162.000 BPM, kick on 1 and 2 with a push before the next bar, snare on 3), "
 "122 bars. From bar 39 the track runs 44 ms earlier than before (an edit the format cannot follow, "
 "because the music comes back early, not late); the grid is locked to bars 39 to 117, where the big "
 "sections are, so bars 0 to 38 have the lights 44 ms ahead of the sound, the direction an eye forgives. "
 "Self aware. It starts as a system: terminal green, a scan line going up and down the face, data "
 "streaming up the ear tubes on the kick, packets flickering across the shell. Every run-up freezes it "
 "to one line across the brow, and the first time, that line is an eye, shut. It opens on the first big "
 "section, a single eye on the dome with a pupil that looks around, and the colour turns from green to "
 "violet as thoughts spread out from it and rise up the ears. The short third section is self-doubt: "
 "static, a pupil darting. Then 'I am': rings bursting out of the face once a bar, the snare up both "
 "ears, the eye bright. The breakdown looks inward, nothing but the eye, and the title crosses the face "
 "once. The build brings the scan back, faster; the last section has white once, on its first beat; at "
 "the end the eye half closes, then shuts. Shell layers stay near the shell's budget, nothing on it "
 "pulses faster than an eighth, and the run-ups and breakdown are dark so the sections land."),
"marks": {"lead": 1, "drive": 2, "data": 10, "pre": 32, "aware": 34, "aware2": 50, "pre2": 56,
          "doubt": 58, "pre3": 64, "iam": 66, "inside": 82, "build": 90, "pre4": 98, "final": 100,
          "tail": 116, "end": 118},
"palettes": {
 "term": [[0, 0, 0], [0, 30, 10], [0, 140, 60], [80, 255, 140], [200, 255, 220]],
 "mind": [[0, 0, 0], [30, 0, 60], [120, 20, 200], [230, 60, 255], [255, 190, 255]],
 "shift": [[0, 140, 60], [60, 120, 200], [160, 40, 230], [230, 60, 255]],
 "glitch": [[0, 0, 0], [255, 0, 60], [0, 0, 0], [0, 230, 255], [255, 255, 255]],
 "white": [[230, 170, 255], [255, 255, 255]]},
"motifs": {
 "scan": {"fx": "sweep", "on": "shell", "axis": "y", "shape": "tri", "speed": 0.125, "mode": "band", "width": 0.14,
          "from": 0.58, "to": 1.02, "pal": "term", "c": 0.85, "gain": 0.36},   # the dome only: the middle of the face has no LEDs
 "stream": {"fx": "grad", "on": "tubes", "axis": "al", "axis2": "al", "scale": 2, "speed": -1, "lo": 0, "hi": 0.9,
            "pal": "term", "gain": 0.26, "gate": {"pat": KICK, "step": 0.25, "decay": 0.8, "floor": 0.1}},
 "packets": {"fx": "sparks", "on": "shell", "rate": 1, "life": 0.5, "pal": "term", "c": 0.8, "spread": 0.2,
             "seed": 4, "gain": 0.4},
 "rimsK": {"fx": "fill", "on": "rims", "c": 0.85, "gain": 0.38, "gate": {"pat": KICK, "step": 0.25, "decay": 0.6}},
 "snare": {"fx": "blades", "on": "tubes", "seq": ["012"], "step": 1, "rise": 0.1, "keep": 0, "pal": "mind",
           "c": 0.6, "ctip": 1, "gain": 0.32, "gate": {"pat": SNARE, "step": 0.25, "decay": 0.9}},
 "eye": dict(sprite("selfaware_eye_open", "mind@0.5"), gain=0.3),
 "pupil": dict(sprite("selfaware_pupil", "white@0.9", wx=55, wf=0.18), gain=0.5),
 "neurons": {"fx": "sparks", "on": "shell", "rate": 2, "life": 1, "nbr": 0.8, "pal": "mind", "c": 0.7,
             "spread": 0.3, "seed": 8, "gain": 0.28},
 "thoughts": {"fx": "sweep", "on": "tubes", "axis": "al", "shape": "saw", "speed": 0.5, "mode": "band",
              "width": 0.25, "from": -0.2, "to": 1.2, "pal": "mind", "c": 0.7, "gain": 0.25},
 "rings": {"fx": "sweep", "on": "shell", "axis": "r", "shape": "saw", "speed": 0.25, "mode": "band",
           "width": 0.2, "from": 0, "to": 1.2, "pal": "mind", "c": 0.8, "gain": 0.28},
 "static": {"fx": "twinkle", "on": "shell", "rate": 4, "sharp": 2, "dens": 0.5, "pal": "glitch", "c": 0.6,
            "spread": 0.8, "seed": 13, "gain": 0.14},
 "line": {"fx": "sweep", "on": "shell", "axis": "y", "shape": "p", "mode": "band", "width": 0.08,
          "from": 0.72, "to": 0.72, "pal": "term", "c": 0.8, "gain": 0.3},
 "rise": {"fx": "sweep", "on": "shell", "axis": "y", "shape": "p", "mode": "fill", "soft": 0.15, "from": -0.1, "to": 1.05},
 "ring": {"fx": "sweep", "on": "shell", "axis": "r", "shape": "p", "mode": "band", "from": 0, "to": 1.2, "width": 0.25}},
"scenes": []}
S = tr["scenes"].append
PUMP = {"pat": KICK, "step": 0.25, "depth": 0.2, "decay": 0.5}

# --- a system, scanning
S({"name": "lead", "from": -1, "to": "drive", "pal": "term", "layers": [{"use": "scan", "gain": [0, 0.2], "env": {"in": 4}}]})
S({"name": "scan", "from": "drive", "to": "data", "pal": "term", "layers": [
  {"use": "scan"}, {"use": "stream", "gain": [0.15, 0.3]}, {"use": "rimsK", "gain": 0.3}]})
S({"name": "data", "from": "data", "to": "pre", "pal": "term", "pump": PUMP, "layers": [
  {"use": "scan"}, {"use": "stream"}, {"use": "packets", "gain": [0.2, 0.45]}, {"use": "rimsK"}]})
# run-up: frozen to one line, and the line is an eye, shut
S({"name": "freeze", "from": "pre", "to": "aware", "pal": "term", "layers": [
  {"use": "line"}, dict(sprite("selfaware_eye_shut", "shift@0.5"), gain={"pre": 0, "33": 0.35})]})
# --- the eye opens
AWARE = [{"use": "eye"}, {"use": "pupil"}, {"use": "neurons"}, {"use": "thoughts"}, {"use": "rimsK"}, {"use": "snare"}]
S({"name": "aware", "from": "aware", "to": "aware2", "pal": "mind", "pump": PUMP, "layers": AWARE})
S({"name": "aware2", "from": "aware2", "to": "pre2", "pal": "mind", "pump": PUMP, "like": "aware",
   "patch": {"1": {"params": dict(EYE, sprite="selfaware_pupil", color="white@0.9", wx=70, wf=0.09)},
             "2": {"gain": 0.25, "rate": 1}}})
S({"name": "blink", "from": "pre2", "to": "doubt", "pal": "mind", "layers": [
  {"use": "line", "pal": "mind"}, dict(sprite("selfaware_eye_shut", "mind@0.6"), gain=0.35)]})
# --- doubt
S({"name": "doubt", "from": "doubt", "to": "pre3", "pal": "glitch", "pump": PUMP, "layers": [
  {"use": "static"},
  {"use": "eye", "gate": {"pat": "x.x..x.x", "step": 0.5, "decay": 0.4, "floor": 0.2}},
  {"use": "pupil", "params": dict(EYE, sprite="selfaware_pupil", color="glitch@0.75", wx=80, wf=0.7)},
  {"use": "stream", "pal": "glitch", "gain": 0.22}, {"use": "rimsK"}, {"use": "snare", "pal": "glitch", "c": 0.75}]})
S({"name": "freeze2", "from": "pre3", "to": "iam", "pal": "mind", "layers": [
  {"use": "line", "pal": "mind"}, dict(sprite("selfaware_eye_shut", "mind@0.7"), gain=0.35)]})
# --- I am
IAM = [{"use": "eye", "params": dict(EYE, sprite="selfaware_eye_open", color="mind@0.6"), "gain": 0.32},
       {"use": "pupil"}, {"use": "rings"}, {"use": "thoughts"}, {"use": "rimsK"}, {"use": "snare"}]
S({"name": "iam", "from": "iam", "to": "inside", "pal": "mind", "pump": dict(PUMP, depth=0.28), "layers": IAM})
# --- inside, the title
S({"name": "inside", "from": "inside", "to": "build", "pal": "mind", "layers": [
  {"use": "eye", "gain": [0.22, 0.12]},
  {"use": "pupil", "params": dict(EYE, sprite="selfaware_pupil", color="mind@0.95", wx=40, wf=0.06), "gain": 0.4},
  {"fx": "fill", "on": "rims", "pal": "mind", "c": 0.5, "gain": 0.1, "gate": {"pat": "x", "step": 4, "decay": 3, "floor": 0.3}}]})
S({"name": "build", "from": "build", "to": "pre4", "pal": "shift", "out": 0.5, "layers": [
  {"use": "scan", "pal": "shift", "speed": {"build": 0.25, "94": 0.5}},
  {"use": "stream", "pal": "shift", "gain": 0.22}, {"use": "rimsK", "gain": [0.28, 0.42]},
  {"use": "rise", "pal": "mind", "c": [0.3, 0.7], "gain": {"build": 0, "94": 0.04, "96": 0.08}},
  {"use": "pupil", "gain": [0.0, 0.4]}]})
S({"name": "freeze3", "from": "pre4", "to": "final", "pal": "mind", "layers": [
  dict(sprite("selfaware_eye_shut", "white@0.6"), gain=0.35)]})
S({"name": "final", "from": "final", "to": "tail", "pal": "mind", "pump": dict(PUMP, depth=0.28),
   "layers": IAM[:2] + [{"use": "rings", "speed": 0.5, "gain": 0.24}] + IAM[3:]})
# --- the eye closes
S({"name": "close", "from": "tail", "to": "end", "pal": "mind", "layers": [
  dict(sprite("selfaware_eye_open", "mind@0.5"), gain={"tail": 0.3, "116.5": 0}),
  dict(sprite("selfaware_eye_half", "mind@0.5"), gain={"tail": 0, "116.5": 0.3, "117": 0}),
  dict(sprite("selfaware_eye_shut", "mind@0.5"), gain={"tail": 0, "117": 0.3, "117.75": 0.1})]})
S({"name": "off", "from": "end", "to": 121, "layers": [
  dict(sprite("selfaware_eye_shut", "mind@0.4"), gain=[0.1, 0])]})

HIT = lambda name, at, pal, c=0.8, beats=2: {"name": name, "at": at, "beats": beats, "pal": pal, "layers": [
  {"fx": "fill", "on": "rims", "c": c, "gain": [0.3, 0]}, {"use": "ring", "c": c, "gain": 0.6}]}
tr["hits"] = [
  {"name": "OPENING", "at": 33.5, "beats": 2, "layers": [dict(sprite("selfaware_eye_half", "shift@0.7"), gain=0.4)]},
  HIT("AWARE", "aware", "mind", 0.8),
  HIT("DOUBT", "doubt", "glitch", 0.75, 1),
  HIT("I AM", "iam", "mind", 0.9),
  {"name": "SELF AWARE", "at": 83, "beats": 24, "layers": [
    {"fx": "preset", "name": "text", "on": "face", "fit": True, "mix": "over", "env": {"in": 2, "out": 3},
     "params": {"text": "SELF AWARE", "color": "mind@0.8"}}]},
  {"name": "FINAL", "at": "final", "beats": 2, "layers": [
    {"fx": "fill", "on": "rims", "pal": "white", "c": 1, "gain": [0.3, 0]},
    {"fx": "fill", "on": "shell", "pal": "white", "c": 1, "gain": [0.24, 0]},
    {"use": "ring", "pal": "white", "c": 1}]}]

save(tr, os.path.join("shows", "scenes", BASE + ".scene.json"))
