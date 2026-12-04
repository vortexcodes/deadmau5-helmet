# ODESZA - Say My Name

Made 2026-12-04 in a cloud session with no audio, as a "lighter custom" show. Generator:
`tools/showkit/songs/saymyname/write_treatment.py`. Checked by simulation only; never seen on the helmet.

## Grid: a late seam after the intro

- From the precomputed envelopes and `work/prep/`. `grid.py scan`: 115.008 BPM, halves 115.019 / 114.996,
  with the first 8 bars reading -51 ms against everything else.
- Per 2 bars at 115.000: bars 0-7 at -50 ms, bar 8 onwards at -10 ms and wandering. The intro is its own
  piece, and from bar 8 the music comes back 45 ms LATE: a hold carries that.
- `grid.py write --spb 0.521726 --anchor 0.040 --holds "16.70:0.045"` (115.003 BPM, the flattest after the hold).
  `grid.py check`: worst 11 ms, mean +2.5 ms. The body wanders about ±8 ms; no straight line does better.
- Bar line: the estimator's. Every big change in the scan is on beat 0 (bars 12, 20, 36, 44, 52, 56, 64,
  96, 112). Fold: in the drops the kick is on steps 0, 3 and 14, the clap on 2 and 4; in the verses the kick
  is on 0 and 3 and the snare on 6 and 14.

## Form (grid bars)

ticks 0-3, pad and voice 4-11, verse with beat 12-19, drop 20-35, brighter 36-51 (half-bar dropout at 43),
near-silent break 52-55, verse 56-70, empty bar 71, drop 72-87, breakdown 88-95 (building from 92),
final drop 96-111, outro 112-124.

## Concept

A name called into a warm evening. Motif one, the call (`call`): a ring out from the brow over the dome,
slow in the intro and verses, once a bar in the drops (it starts at r 0.4: the middle of the face has no
LEDs). Motif two, a sunset aurora (`aurora`, a warped `grad` in coral and magenta) with dark bands in its
palette, so the shell has contrast. Drops add runs up the tubes, the kick on the rims and the clap up
all three. The second half of the first drop and the final drop are gold, the second verse teal; the break
is the title alone; the final drop has white once on its first beat.

## Checks

- `power.py`: mean 11.3 W, heat at the end 4%. Drops 12.2-12.4 W for 33 s each.
- `mau5scene.py check`: no scene at the sustained floor.
- The first aurora palettes had no dark in them, so the shell sat at its 300 mA cap even in the intro
  (11.7 W). Dark stops between the colours fixed the cost and gave the waves their shape.
- Preview: `songs/saymyname/drop.png`.

## For the Mac, with the audio

Regridded without audio: levels and chroma carried over by time. Delete the `.analysis.npz` and run
`python3 mau5show.py build "shows/ODESZA - Say My Name.mp3"`, then `grid.py check`. Worth confirming the
45 ms seam at bar 8 by ear.
