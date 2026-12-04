"""Heading South (Zach Bryan): a grid for a band playing without a click.  Run from the repo root:
    python3 tools/showkit/songs/headingsouth/make_grid.py          # prints the grid.py write command
    python3 tools/showkit/songs/headingsouth/make_grid.py --write  # and runs it

The tempo wanders 105-112 BPM. A scene grid is one straight line that may only stop (a hold: the music
comes back late), so the line runs at the band's fastest tempo and holds whenever the band has fallen
STEP or more behind it (a monotone fit of its lag, so a rush is split rather than chased). Fewer than half the beats may hold: grid_of takes the base tempo from the
median beat. Beats come from a small dynamic-programming tracker over the onset envelope (grid.env_of,
which reads the cached envelopes when the MP3 is missing), smoothed over +-6 beats.
"""
import os, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.join(os.getcwd(), "tools", "showkit")); sys.path.insert(0, os.getcwd())
import grid

BASE = "Zach Bryan - Heading South"
BPM0 = 110.4        # the scan's whole-song tempo, the tracker's prior
DOWNBEAT = 1        # tracked beat 1 is a downbeat: the kick is strongest there, the snare on 3
OFFSET = 0.014      # the tracker lands this much early against grid.py check's onset comb
STEP = 0.022        # a hold is made once the band is this far behind the line


def track(d, bpm, tight=100.0):
    od = grid.onsets(d)
    tt = d["tt"]
    dt = tt[1] - tt[0]
    od = od / (od.std() + 1e-9)
    k = np.hanning(5); k /= k.sum()
    od = np.convolve(od, k, "same")
    P = 60.0 / bpm / dt
    n = len(od)
    score, back = od.copy(), -np.ones(n, int)
    lo, hi = int(P * 0.85), int(P * 1.15)
    for i in range(hi, n):
        prev = np.arange(i - hi, i - lo + 1)
        c = score[prev] - tight * np.log((i - prev) / P) ** 2
        j = int(np.argmax(c))
        score[i] = od[i] + c[j]; back[i] = prev[j]
    i = int(np.argmax(score[-int(P):])) + n - int(P)
    out = []
    while i >= 0:
        out.append(i); i = back[i]
    return np.array(out[::-1]) * dt + tt[0]


def smooth(b, half=8):
    k = np.arange(len(b))
    out = np.empty(len(b))
    for i in range(len(b)):
        a, z = max(0, i - half), min(len(b), i + half + 1)
        p = np.polyfit(k[a:z] - i, b[a:z], 2)
        out[i] = p[-1]
    return out


def main():
    d = grid.env_of(os.path.join("shows", BASE + ".mp3"))
    b = smooth(track(d, BPM0))[DOWNBEAT:] + OFFSET
    iv = np.diff(b)
    spb = float(np.percentile(iv, 5))           # the band's fastest stretch
    t0 = float(b[0])
    # The line may only stop, never catch up, so fit the band's lag behind it with a curve that never
    # falls (pool adjacent violators), then cut that into holds of at least STEP.
    lag = list(b - (t0 + np.arange(len(b)) * spb))
    blocks = []
    for v in lag:
        blocks.append([v, 1])
        while len(blocks) > 1 and blocks[-2][0] > blocks[-1][0]:
            v2, n2 = blocks.pop()
            blocks[-1] = [(blocks[-1][0] * blocks[-1][1] + v2 * n2) / (blocks[-1][1] + n2), blocks[-1][1] + n2]
    fit = np.concatenate([[v] * n for v, n in blocks])
    holds, H = [], 0.0
    for k in range(len(b)):
        if fit[k] - H >= STEP:
            s = fit[k] - H + STEP / 2               # overshoot by half a step: errors either side
            holds.append((t0 + k * spb + H - 0.001, s))
            H += s
    G = []
    H = 0.0
    hi = 0
    for k in range(len(b)):
        t = t0 + k * spb + H
        while hi < len(holds) and t >= holds[hi][0]:
            t += holds[hi][1]; H += holds[hi][1]; hi += 1
        G.append(t)
    err = (np.array(G) - b) * 1000
    print("%d beats, base %.3f BPM, %d holds (%.0f%% of beats), %.2f s held; grid - tracked beats: "
          "%+.0f..%+.0f ms, rms %.1f" % (len(b), 60 / spb, len(holds), 100.0 * len(holds) / len(b),
                                          H, err.min(), err.max(), np.sqrt((err ** 2).mean())))
    if "--profile" in sys.argv:
        for i in range(0, len(b), 8):
            print("%5.1fs %+4.0f..%+4.0f" % (b[i], err[i:i + 8].min(), err[i:i + 8].max()), end=" |")
        print()
    hs = ",".join("%.3f:%.4f" % h for h in holds)
    cmd = [sys.executable, os.path.join("tools", "showkit", "grid.py"), "write", BASE,
           "--spb", "%.6f" % spb, "--anchor", "%.3f" % t0, "--holds", hs]
    print(" ".join(c if " " not in c else '"%s"' % c for c in cmd[:8]) + " --holds <%d holds>" % len(holds))
    if "--write" in sys.argv:
        subprocess.run(cmd, check=True)


if __name__ == "__main__":
    main()
