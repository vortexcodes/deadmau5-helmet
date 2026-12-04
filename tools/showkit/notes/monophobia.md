# deadmau5 - Monophobia

Made 2026-12-04 in a cloud session with no audio, as a "lighter custom" show (one palette family, two
motifs, no sprites or story). Generator: `tools/showkit/songs/monophobia/write_treatment.py`.
Checked by simulation only; never seen on the helmet.

## Grid

- Read from the Mac's precomputed envelopes (`tools/showkit/work/deadmau5_Monophobia_mp3.env.npz`) and
  `work/prep/` pictures. `grid.py scan`: 128.037 BPM, halves 128.024 / 128.011.
- At exactly 128.000 the track is flat at -17 ms for bars 24-50 and -51 ms for bars 64-112, stepping
  down between 50 and 64: the music comes back EARLY, which a hold cannot carry. Locking to bars 64+
  (the Self Aware way) left bars 0-50 at +35 ms, worst 37.
- Instead a straight line through both: 128.040 BPM, spread 22 ms over the song.
  `grid.py write --spb 0.468604 --anchor 1.060`. `grid.py check`: worst 15 ms, mean +4 ms (positive is
  lights ahead of the sound).
- Bar line: the estimator's was right. Fold: kick on every beat, clap on 2 and 4; the drop's first kick
  is step 0 of bar 24 and the second drop's of bar 76 (scan's biggest change, 143.5 s, is beat 0).

## Form (grid bars)

intro synth alone 0-7, drums + falling vocal chops 8-21, riser 22-23, drop 24-39 (kick out in 39),
lifted drop with the high lead 40-58, one bar without kick 59, drop 60-67, breakdown 68-75 (no kick,
climbing from 72), second drop 76-99 (kick out in 83, brightest 96-99), drums only 100-107, tail 108-113.

## Concept

Fear of being alone: one small pale light wanders the dark dome (`one`, an orb). The chops fall down the
tubes once a bar (`fall`). In the drops every kick throws a ripple out from the face (`ripple`, starting at
r 0.35 because the middle of the face has no LEDs), the rims chase round on the kick and the clap fires up
the tubes, so the light has company while the music plays. The lifted drop goes violet with runs up the
tubes; the breakdown is the light alone and the title once; the second drop is warm (magenta) with white
once on its first beat; the outro keeps only the ripples, and the light goes out at the end.

## Checks

- `power.py`: mean 10.6 W, heat at the end 0%. drop2 12.4 W for 45 s; the climb 13.5 W for 8 s.
- `mau5scene.py check`: no scene at the sustained floor.
- Tube runs were a full `grad` at first (drop2 13.8 W): a moving band (`sweep saw`) costs a third of it.
- Preview: `songs/monophobia/drop.png` (intro, chops, riser, both drops on the kick and the gap after it).

## For the Mac, with the audio

The analysis was regridded without audio (`grid.py write` → `mau5show.regrid_analysis`): per-bar levels and
chroma were carried over from the old bars by time, not measured. Delete the `.analysis.npz` and run
`python3 mau5show.py build "shows/deadmau5 - Monophobia.mp3"` to measure them, then `grid.py check`.
