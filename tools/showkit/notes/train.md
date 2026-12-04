# Aloboi - Train's Coming

Made 2026-12-04 in a cloud session with no audio, as a "lighter custom" show. Generator:
`tools/showkit/songs/train/write_treatment.py`. Checked by simulation only; never seen on the helmet.

## Grid

- From the precomputed envelopes and `work/prep/`. `grid.py scan`: 170.006 BPM over the song, both halves
  170.023. 170.020 is flattest (spread 18 ms per 4 bars against 24 at 170.000).
- `grid.py write --spb 0.352900 --anchor 0.203`. `grid.py check`: worst 6 ms, mean -2 ms.
- Bar line: the estimator's. Every big change in the scan is on beat 0 (bars 11, 12, 19, 20, 23, 39, 59, 63),
  phrases are 8 bars and each breaks on its last bar (the scan's strongest phrase position is beat 28 of 32).
- Drums are a broken beat, not four on the floor. Fold over 24-48: kick on steps 0, 3 and 10, the loudest
  snare on step 12. Written `KICK = "x..x......x....."`, `SNARE = "............x..."`.

## Form (grid bars)

melodic intro 0-6, gap 7, drums without sub 8-15 (breaks in 11 and 15), sub in 16-23 (breaks 19, 23),
drop 24-39, second half 40-54 (riser in 47), one-bar break 55, drop 56-63 (stutters at 59 and the end of 63),
last run 64-67, melodic outro 68-71.

## Concept

A night train. Motif one, the headlight (`lamp`): a small orb on the brow that grows as the train comes
(it began on the jaw, but the jaw has no LEDs within 91 mm of the centre, so it was invisible there).
Motif two, the crossing lights (`cross`): red rims swinging ear to ear every two beats, alone on the
breaks and under the drums before the drop. On the drops the carriage windows flick across the face
(`train`, a `grad` on x through a palette with black between the panes), the kick shakes the rims and the
snare fires up the tubes; the second half runs the other way in signal green; the last run has white
once on its first beat and goes dark where the track stutters; the outro is the red tail light going out.
The title crosses the face once in the intro.

## Checks

- `power.py`: mean 11.0 W, heat at the end 1%. Drops 12.2-12.3 W for 17-23 s.
- `mau5scene.py check`: no scene at the sustained floor.
- Preview: `songs/train/drop.png`.

## For the Mac, with the audio

Regridded without audio: levels and chroma carried over by time. Delete the `.analysis.npz` and run
`python3 mau5show.py build "shows/Aloboi - Train's Coming.mp3"`, then `grid.py check`. Worth checking by
ear that the kick pattern above is right; it was read off the fold only.
