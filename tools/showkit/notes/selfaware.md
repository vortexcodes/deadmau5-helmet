# Temper City - Self Aware

Made 2026-12-04, the second hand-made show for a song the wall learned. Generator:
`tools/showkit/songs/selfaware/write_treatment.py`; sprites `shows/scenes/Temper City - Self Aware.sprites.json`.
Audio kept by the learn queue (`_keep`), then `python3 mau5learn.py promote "Temper City - Self Aware"`.

## Grid: one early seam the format cannot carry

- `grid.py scan` said 162.06 BPM, with the halves disagreeing by 0.1 BPM. At exactly 162.000 every
  stretch is flat: the creep was the tempo estimate, not the music.
- At 162.000, shifted to unwrap: bars 0-38 at +20 ms, bars 39-117 at -24 ms. From bar 39 (57.98 s)
  the music comes 44 ms EARLY. A hold only carries music that comes back late (mau5scene.grid_of
  refuses an early one, since time would have to run backwards). Bars 118+ are too sparse to read.
- Decision: lock the grid to bars 39-117, where every big section is:
  `grid.py write --spb 0.370370 --anchor 0.125` (no holds). `grid.py check` then reads +40..+46 ms for
  bars 0-38 and within 4 ms after; its "worst 46 ms" is that first stretch, on purpose. There the
  lights lead the sound by 44 ms, the direction viewers tolerate (sound after picture), not the reverse.
- Drums: kick on 1 and 2 with a push on the 15th 16th, snare on 3, every bar (`x...x.........x.`).

## Form

drive 2-31 (fuller from 10), run-up 32-33, big 34-55, run-up 56-57, short big 58-63, run-up 64-65,
biggest 66-81, breakdown 82-89 (no drums), build 90-97, run-up 98-99, final 100-115, tail 116-117,
silence from 118. Each run-up is the bass dropping out for two bars.

## Concept

A system becoming aware. Terminal green: a scan line sweeping the dome (kept to y 0.58-1.02, because
the middle of the face has no LEDs and a full-height scan vanished there), data streaming up the
tubes on the kick, packets on the shell. Run-ups freeze to one line across the brow, which is the eye,
shut. It opens (half, then open) into the first big section: one eye drawn for the dome, violet, with
a pale pupil sprite that looks side to side; neurons spreading, thoughts rising up the tubes. The short
section is doubt (static, glitch colours, the pupil darting); the biggest is "I am" (rings out of the
face once a bar); the breakdown is just the eye, with the title once; the final section has white
once; the eye half closes, then shuts. The eyes preset was left alone on purpose: both Strobe shows use it.

## Checks

- `power.py`: mean 11.5 W, heat at the end 3%. `mau5scene.py check`: worst frame 0.58 ms, no scene
  at the sustained floor.
- Not yet seen on the helmet.
