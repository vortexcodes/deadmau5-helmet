# Zach Bryan - Heading South

Made 2026-12-04 in a cloud session with no audio, as a "lighter custom" show. Generator:
`tools/showkit/songs/headingsouth/write_treatment.py`; grid: `songs/headingsouth/make_grid.py`.
Checked by simulation only; never seen on the helmet.

## Grid: a band without a click

- `grid.py scan` gave up politely: tempo lock 0.027, halves 110.50 / 110.24, phase jumping ±60 ms. Windows
  of 20 s read 105.5 to 112.3 BPM. It speeds up and slows down, so no straight line fits, and the format
  only carries a straight line that may stop (a hold: music coming back late).
- `make_grid.py`: a small dynamic-programming beat tracker over the cached onset envelope (prior 110.4 BPM,
  beats land on the onsets: every band is 1.5-4x stronger on them than between), smoothed over ±8 beats,
  shifted 14 ms later (the tracker's bias against `grid.py check`'s onset comb). The line runs at the
  band's fast end (112.316 BPM, the 5th percentile beat) and holds wherever a never-falling fit of the
  band's lag has fallen 22 ms behind (overshooting by half that, so errors fall either side). 97 holds on
  313 beats (31%: under half, because `grid_of` takes the base tempo from the median beat).
- Bar line: kick strongest on tracked beat 1 (mod 4), the snare leaning on 3, and the biggest change in the
  song (drums back after the silent bar, 129.7 s) also on beat 1: bar 0 starts there (0.787 s).
- `grid.py check`: within 9 ms for bars 0-47 and 56-78, 29 ms at bars 48-55. In the stop-time bridge
  (about 103-120 s) the band rushes ~190 ms in seven seconds and then drags; a grid that can only stop
  cannot follow a rush, so it splits the difference there, and the bridge scene uses no beat-gated layer.
- `grid.py check` itself needed a fix for this: its `late(t)` compared hold times (which `write` gives in
  held time) with an unheld time. Right for one hold, wrong once 97 add up (it read +38 ms). Now
  `grid.held` applies holds the way `write` does; Sad Machine still reads 6 ms, Say My Name 11.

## Form (grid bars)

guitar intro 0-7, verse 8-14 (fill 15), chorus with drums 16-28, verse without drums 29-35 (fill 36),
chorus 37-49, stop-time bridge 50-57, silent bar 58, last chorus 59-66, guitar outro 67-75, end 76.

## Concept

Driving south through the night. Motif one, the sky (`sky`, the shell as a gradient from dusk orange low
to blue above, with a low sun): dusk in the intro and first chorus, night with stars in the second verse
and chorus, dawn in gold for the last chorus. Motif two, the road (`road`): a centre-line dash running down
each tube toward you, slow with the guitar, every two beats in the choruses with the kick on the rims and
the snare up the tubes. Headlights sweep across the face in the night chorus; the title crosses the face
once in the second verse; the silent bar is dark but for fading stars; white once on the dawn's first beat;
the road coasts to a stop in the outro.

## Checks

- `power.py`: mean 10.4 W, heat at the end 0%. Hottest the dawn, 11.9 W for 17 s.
- `mau5scene.py check`: no scene at the sustained floor.
- The first road was a full `grad` on all six tubes (13.0 W mean, ears at 12-20 constantly); one dash per
  tube costs a fraction and reads better.
- Preview: `songs/headingsouth/drop.png`.

## For the Mac, with the audio

- Delete the `.analysis.npz` and run `python3 mau5show.py build "shows/Zach Bryan - Heading South.mp3"` to
  measure levels and chroma (carried over by time here). The `.beats` stays.
- With the MP3, `make_grid.py` reads the audio instead of the cached envelopes; rerunning it should give
  nearly the same grid. Worth watching the chorus kicks on the helmet: this is the one grid here that was
  tracked rather than measured, and the 14 ms offset was judged from the onset comb, not by eye.
