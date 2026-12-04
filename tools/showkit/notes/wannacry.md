# Ninajirachi - WannaCry

Made 2026-12-04 in a cloud session with no audio, as a "lighter custom" show. Generator:
`tools/showkit/songs/wannacry/write_treatment.py`. Checked by simulation only; never seen on the helmet.

## Grid

- From the precomputed envelopes and `work/prep/`. `grid.py scan`: 135.924 BPM, halves agree exactly.
- 135.930 is flattest (bars 0-112 within -5..+9 ms; 136.000 walks 100 ms). `grid.py write --spb 0.441404
  --anchor 0.237`. `grid.py check`: worst 13 ms (the outro, bar 120), mean -1 ms.
- Bar line: the estimator's. The scan's big changes are on beat 0 (bars 4, 19-20, 28, 44, 72, 88, 104, 120)
  and the strongest phrase positions are beats 0 and 16 of 32. Fold: four on the floor, snare on 2 and 4.

## Form (grid bars)

intro 0-3, main 4-27 (a gap at the end of 19), breakdown without kick 28-35, verse 36-47 (impacts at 36
and 44), half-time kicks 48-51, stutter 52-53, main 54-71 (riser in 71), sparse 72-79, breakdown 80-87,
heaviest drop 88-103 (big sub, a high whine), final 104-119, outro 120-124.

## Concept

The worm. A cursor blinks on the brow. Motif one, the infection (`worm`): sparks that spread to their
neighbours (`nbr` 0.9) across the shell, green at first, turning red after the gap at bar 20. Motif two,
the ransom (`encrypt`): in each breakdown the tubes fill bottom to top like an encryption progress bar
while a slow red pulse goes round the rims. Kick on the rims, snare up the tubes (one tube at a time,
then all three). The second main section is red under static; the heaviest drop has white once on its
first beat; the final section flips green and red every four bars; the cursor blinks out at the end.
The title crosses the face once in the second breakdown.

## Checks

- `power.py`: mean 9.5 W, heat at the end 0%. Hottest the second breakdown, 10.7 W (the title and the
  full progress bar).
- `mau5scene.py check`: no scene at the sustained floor.
- First draft had the worm at rate 3 under brighter scan lines and it vanished in `sheet.py`; rate 6,
  gain 0.5 and the lines at 0.045 make it the picture.
- Preview: `songs/wannacry/drop.png`.

## For the Mac, with the audio

Regridded without audio: levels and chroma carried over by time. Delete the `.analysis.npz` and run
`python3 mau5show.py build "shows/Ninajirachi - WannaCry.mp3"`, then `grid.py check`.
