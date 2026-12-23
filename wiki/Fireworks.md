# Fireworks

At the end of the ghost-catching game in the [Training Room](Training-Room.md), fireworks go off if Luigi has caught at least one ghost.
The more he has caught, the bigger the show. At least, that was the plan.

## Four shows, but only three sizes

| Ghosts caught | Show | Explosions | Lasts until the last one |
|---|---|---|---|
| 0 | none | - | - |
| 1 to 4 | `hanabiS`, small | 3 | 9 frames (0.3 seconds) |
| 5 to 8 | `hanabiM`, medium | 6 | 18 frames (0.6 seconds) |
| 9 | `hanabiL`, large | 9 | 31 frames (1 second) |
| 10 or more | `hanabiLL`, extra large | 9 | 31 frames (1 second) |

*Hanabi* (花火) is Japanese for fireworks: *hana* is "flower", *hi* or *bi* is "fire".

**The extra large show is exactly the same as the large one.** The same explosions, the same places, the same colors, the same moments.

It was meant to be longer. The program counts how often the show has run, and wants to stop after three rounds. But it never winds its clock back to the start.
So the first round is also the last. The counter stays at 1, and the show waits for a second round that never comes. The Japanese version has the same mistake.

Three rounds would have been 27 explosions in about 3 seconds.

**So catching a tenth ghost only changes what the Professor says.** Even the sounds in the script are the same from 8 ghosts up.

## The program

Every show is the beginning of the same list:

| Frame | Explosions | Small | Medium | Large |
|---|---|---|---|---|
| 0 | 1 that changes color | yes | yes | yes |
| 3 | 1 that changes color | yes | yes | yes |
| 9 | 1 that changes color; the bigger shows add 1 yellow | yes | yes, with the yellow one | yes, with the yellow one |
| 12 | 1 pink | - | yes | yes |
| 18 | 1 that changes color | - | yes | yes |
| 25 | 1 blue | - | - | yes |
| 27 | 1 blue | - | - | yes |
| 31 | 1 that changes color | - | - | yes |

- **Each moment has one bang.** The two explosions at frame 9 share theirs.
- **The ones that change color** go from yellow over red and purple to blue. The sparks of all kinds have a yellow glow in common.
- In an explosion, all sparks start at almost the same moment. They fly out in all directions, slow down and sink a little. They last about 2 seconds and fade in the last part.

So most of what you see comes after the last bang.

## Only in the Training Room

The files for the fireworks are only on the training room's part of the disc. Both lessons, the first and the later ones, use them. No other scene in the game asks for them.
Yet the mansion's map has a marker with the name `hanabi` as well, in the Astral Hall. We found nothing that uses it.

## What was tested

In an emulator, with the USA version:

- **Three whole training sessions.** Our program added ghosts to Luigi's list of caught ones, so that he ended with 9, 10 and 12. The Professor's scene then started the show by itself. With 9 it ended after the last explosion. With 10 and 12 nothing more came in the next 7 seconds, and the counter stayed at 1.
- **The large and the extra large show on the screen,** started by our program at the beginning of a lesson. We compared pictures of both: the same explosions in the same places at the same moments.
- Small and medium: only their steps, one at a time.

**Where this comes from:** `Effect_EmitFireworks` (`0x8016BDE4`), `Fireworks_StepLL` (`0x8016AA8C`), `Fireworks_StepL` (`0x8016B0E8`), `Fireworks_StepM` (`0x8016B72C`),
`Fireworks_StepS` (`0x8016BB78`) and the places in `Fireworks_BurstPositions`; the files `fireworks.pcr`, `fireworks_r.pcr`, `fireworks_y.pcr` and `fireworks_b.pcr`
in `Map/map3.szp`; and the scripts of events 9 and 10.
