# The heart on the screen

The heart in the corner shows Luigi's HP. It was once meant to show something else as well: how frightened he is.

## The number and the size

The number does not jump. It moves by 1 every frame until it is right, so losing 60 HP takes two seconds to count down.

The heart shrinks with the number, but not evenly. It loses size slowly at first and quickly at the end.

| HP | Size of the heart |
|---|---|
| 100 | 100 % |
| 75 | 81 % |
| 50 | 60 % |
| 25 | 38 % |
| 10 | 21 % |

## The beat

The heart beats 60 times a minute. **It beats at the same speed whether Luigi has 100 HP or 5.** What sets the speed is not his HP but
a fright level, and in the finished game that level never changes.

## The fright that was cut

The program knows four levels. They are complete enough to have speeds, times and effects:

| Level | Heartbeats a minute | Lasts | Highest HP | Speed |
|---|---|---|---|---|
| calm | 60 | always | normal | normal |
| 1 | 90 | 10 seconds | normal | normal |
| 2 | 120 | 10 seconds | × 0.7 | × 0.9 |
| 3 | 180 | 5 seconds | × 0.5 | × 1.5 |

There were three kinds of fright. The first brought Luigi from calm to level 1. The other two took him straight to level 3. The game
also remembered what had frightened him, so that he could look at it.

None of this happens. The routine is still called in two places, when Luigi is hurt and when he gets a certain message, but both times
only to calm him down. Nothing frightens him any more. No kind of fright leads to level 2 either.

The jump Luigi makes when a ghost appears in front of him is a different thing. It works, and it is described under
[the fright](Lightning-Breath-and-Scares.md#the-fright).

## What happens if you bring it back

We called the routine ourselves.

- **Level 1** does what the table says. The heart speeds up, and after 10 seconds it calms down.
- **Levels 2 and 3 kill Luigi.** His highest HP is multiplied by 0.7 or 0.5 again on *every frame*, not once. After about a second it
  is 0. So this part was never finished, or it was broken later, when nothing used it any more.

## What was tested

In an emulator, with the USA version.

- We set Luigi's HP to 25 values from 100 down to 1. The fright level stayed at calm for all of them. At 55, 45, 25 and 5 HP we also read the
  speed of the beat, and it was always the slowest one.
- Going from 100 to 40 HP, the number needed 60 frames.
- Level 1 ended after 304 frames, level 3 after 152. The heart reached its fastest speed for the level each time.
- For level 2 we set the level by hand, because nothing leads there.
- The sizes are worked out from the formula in the code. We did not measure the picture.
- In the Japanese version the same two places call the routine, also only to calm him down.

**Where this comes from:** `LifeMeter_Update` and `LifeMeter_Draw` for the heart; `Player_RefreshPlayerData`, which passes the level on;
`PlayerTimedMode_HandleEvent` (`0x8007CE04`), its table `PlayerTimedModeTable_PlayerTypeRecords` (`0x80354B9C`),
`Player_UpdateTimedMode` (`0x800B61C8`) and `Player_GetMoveSpeed` (`0x800B9848`). The two callers are `Player_ApplyHitDamage`
(`0x800B9124`) and `Player_HandleMessage` (`0x800AEEA8`).
