# deadmau5 - The Veldt - Tommy Trash Remix

Made 2026-12-04 in a cloud session with no audio, as a "lighter custom" show. Generator:
`tools/showkit/songs/veldttt/write_treatment.py`. Checked by simulation only; never seen on the helmet.
Not to be confused with `songs/veldt/` (the original mix, a savanna sunrise show).

## Grid

- From the precomputed envelopes and `work/prep/`. `grid.py scan`: 127.998 BPM, halves agree exactly.
  Bar lock was low (0.12), but every big change the scan lists is on beat 0 of the estimator's bars.
- 128.000 is flattest (spread 14 ms against 16 at 127.998). `grid.py write --spb 0.46875 --anchor 0.199`.
  `grid.py check`: worst 9 ms, mean +1 ms.
- Fold: four on the floor in the drops with a rolling off-beat bass; the intro kick on 1 and 3. The drop's
  first kick is step 0 of bar 76 (142.7 s), the second drop's of bar 148 (277.7 s).

## Form (grid bars)

drums 0-15, hats in 16-31, pad without drums 32-35, vocal 36-43 then fuller 44-59, bright build 60-75
(light kick from 68, riser into 76), drop 76-91, drop continued 92-107, breakdown (voice only) 108-115,
bright section 116-131 (kick from 124), build 132-147 (no kick 132-139, riser from 140), drop 148-167,
half-kick turn 168-171, groove 172-187, outro (kick, fading) 188-203, tail 204-210.

## Concept

The nursery at night, its walls as screens: scan lines roll up the dome in screen teal (`scan`, a `grad`
on y through black), amber glints in the grass (`glints`). In the drops the herd runs: a band races ear to
ear across the whole helmet each bar (`herd`, a `sweep` on x over `all`), with the rims chasing on the kick
and the clap up the tubes. The second block and the groove go ultraviolet with the herd running both
ways; builds warm the screen from the jaw up and charge the tubes; the breakdown is the bare screen and
the title once; white once on the last drop's first beat; the outro rolls the screen down and off.

## Checks

- `power.py`: mean 10.7 W, heat at the end 2%. Hottest: builds 12.1-12.4 W and drop blocks 11.7-12.3 W,
  30-38 s each.
- `mau5scene.py check`: no scene at the sustained floor.
- First draft was 11.7 W with the shell regulated 100% of the time: the scan lines reached the palette's
  near-white end. `hi` 0.75 and gains near 0.09 fixed it without losing the lines.
- 15 scenes (one over the 14 asked) because the song is 220 bars long.
- Preview: `songs/veldttt/drop.png`.

## For the Mac, with the audio

Regridded without audio: levels and chroma carried over by time. Delete the `.analysis.npz` and run
`python3 mau5show.py build "shows/deadmau5 - The Veldt - Tommy Trash Remix.mp3"`, then `grid.py check`.
