# Porter Robinson - Sad Machine

Made 2026-12-04, the first hand-made show for a song the wall learned rather than one with an MP3
in the repo. Generator: `tools/showkit/songs/sadmachine/write_treatment.py`.

## Where the audio came from

The learn queue (mau5home) played it muted in Spotify on the Mac with `_keep` set, so mau5learn kept
an MP3 aligned to the track in `data/home/audio/`; `python3 mau5learn.py promote "Porter Robinson -
Sad Machine"` moved the show, analysis and MP3 into `shows/`. The MP3 is gitignored like the others.
Its bar 0 matched the original recording's analysis to the millisecond (encoder priming did not shift it).

## Grid

- `grid.py scan`: 177.000 BPM, both halves agree (177.000 / 177.053). Drums in half time: kick on 1
  and 3, snare on 3, so a 4-beat bar at 177 (1.356 s) is the drum loop.
- Phase flat at about -12 ms, then +36 ms from bar 213 (289.9 s): an edit, music 48 ms late. Bar by
  bar: 212 is -14 ms, 213 is +36 ms.
- Written: `grid.py write --spb 0.338983 --anchor 3.776 --holds "289.87:0.048"` (bar 0 lands at 1.064 s).
  `grid.py check`: worst 6 ms, mean -1.1 ms.
- Bar line: the estimator's was right. The biggest changes fall on beat 0 (bars 2, 34, 130, 226); the
  drops come in on 82 and 194 after a fully silent bar (81, 193), checked on the spectrogram.

## Form (grid bars)

intro 2-17, hook 18-33, bare verse 34-48, verse building 49-80 (phrases 50/58/66/74), silent 81,
drop 82-129 in three 16-bar blocks with half-bar dropouts at 97 and 113, breakdown 130-137, climb
138-144, second verse 145-192 (dip at 170), silent 193, final drop 194-225 (dropout 209, the edit at
213), outro 226-248, silence from 249.

## Concept

Last light: the left ear is the machine (cyan), the right ear the human (rose), the shell the dead world
between them. Boot with a battery bar filling the machine's tubes; the machine dreams alone in pastels;
snow and a wandering rose light, the title once; calls ear to ear and a light travelling between them;
they meet on the silent bar; the drops are the connection (face cyan to rose, rims on the kick in each
side's colour, snare up both ears), then a sunrise, then everything; signal lost and reboot; the final
drop with white once on its first beat; the human's ear goes out first and the machine is left with its
power light. A heart was left out on purpose: I Remember already has one.

## Checks

- `power.py`: mean 11.5 W, heat at the end 8%. Drops 12.4-13.0 W for 22 s each.
- `mau5scene.py check`: heat peaks 9.8%, no scene at the sustained floor, worst frame 0.62 ms.
- Drop starts give the shell the moment: the ears' tube layers come in a beat late (`env in:1`) and the
  hits light only the rims, otherwise the governor shed the shell to black on the first beat.
- Not yet seen on the helmet: the learn queue had Spotify (muted) the whole time.
