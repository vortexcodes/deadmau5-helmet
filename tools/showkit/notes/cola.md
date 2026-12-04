# CAMELPHAT - Cola

Made 2026-12-04 in a cloud session with no audio, as a "lighter custom" show. Generator:
`tools/showkit/songs/cola/write_treatment.py`. Checked by simulation only; never seen on the helmet.

## Grid: the beat was an eighth early

- From the precomputed envelopes and `work/prep/`. `grid.py scan`: 121.998 BPM, halves agree exactly;
  122.000 flat within 4 ms over the song.
- The fold at the estimator's phase (anchor 0.480) put the sub (the kick) on step 2 of every beat and
  the air band (the open hat) on step 0, and the intro's one sound on step 2: kick on the off-beat,
  which tech house never does. The phase table cannot see this, because it measures modulo a 16th.
  Shifted by half a beat (anchor 0.726) the fold reads kick on 0, 4, 8, 12 and open hat on 2, 6, 10, 14.
- `grid.py write --spb 0.491803 --anchor 0.726`. `grid.py check`: within 1 ms for bars 0-111; the last
  partial bar (221 s to the end, the fade) reads -61 ms at contrast 1.40, which is noise, and is what
  the reported "worst 61 ms" is.
- Bar line: the drop's first kick sits on bar 40's line in the spectrogram, so the bar numbering was kept.
  The loudest clap is on beat 3 (step 8); claps are not used as a gate for that reason.

## Form (grid bars)

intro kick and bass 0-3, groove 4-19, hats and percussion in 20-31, breakdown without kick 32-39 (riser
38-39), drop 40-53, bass out 54-55, groove 56-75, breakdown 76-90 (building from 84), silent bar 91,
last drop 92-112 (a sub gap at 100), end 113.

## Concept

Last call in a dark bar, a glass on the counter. Motif one, the fizz (`fizz`): bubbles running up the ear
tubes, gated to flash on every off-beat with the open hat; glints in the shell. Motif two, the pour
(`pour`): in each breakdown the shell fills from the jaw up in ice blue like a glass being filled, until
the drop. The groove is amber with the kick pumping the shell and the rims on the off-beat; the drops add
neon red bands swaying across the face; the title crosses the face once in the second breakdown; the
silent bar is dark; white once on the last drop's first beat.

## Checks

- `power.py`: mean 9.8 W, heat at the end 0%. Hottest the drops, 10.6-10.7 W.
- `mau5scene.py check`: no scene at the sustained floor.
- Preview: `songs/cola/drop.png` (bar 92 exactly renders the silent scene by a float tie; 92.01 is the drop).

## For the Mac, with the audio

Regridded without audio: levels and chroma carried over by time. Delete the `.analysis.npz` and run
`python3 mau5show.py build "shows/CAMELPHAT - Cola.mp3"`, then `grid.py check`. Please confirm by ear that
the rims hit on the off-beats with the hats (the half-beat shift above): if they land on the kick, the
anchor goes back to 0.480.
