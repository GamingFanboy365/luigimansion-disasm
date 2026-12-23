# Icicles in the Cold Storage

Seven icicles hang from the ceiling of the Cold Storage. They seem to fall at random. They don't: **the one that falls
is always the one nearest to Luigi.**

## How one falls

| Step | Time | What happens |
|---|---|---|
| it is chosen | every 2 seconds | the game looks for the icicle nearest to Luigi, seen from above. Height does not count |
| it rattles | 1 second | you hear it |
| it falls | about 1 second | straight down from where it hung. It does not follow Luigi |
| it breaks | at the floor, or on Luigi | on him it costs **20 HP** |
| it grows back | 20 frames (0.7 seconds) | in the same place, and ready to fall again |

An icicle that is still busy when it is chosen again just carries on. For a Luigi who stands still, the same icicle
came down about every 3 seconds, for as long as we watched.

## How not to be hit

- **Don't stand under one.** That is all it takes. 100 units to the side of an icicle, Luigi was never hit in almost 2 minutes, although
  it fell again and again right next to him.
- **Under one, every fall hits.** Almost exactly under number 7, Luigi lost 20 HP ten times in 82 seconds.
- **Keep moving, and they miss too.** Luigi ran in a square for almost 2 minutes. Of 58 rattles, none
  ended in a hit. An icicle needs 2 seconds from the first rattle to the floor, and by then he was gone.

This is where they hang. For comparison, Sir Weston stands at 740, -1002, and the chest at 1450, -850.

| Icicle | x | z |
|---|---|---|
| 1 | 1015 | -753 |
| 2 | 1257 | -1061 |
| 3 | 1659 | -868 |
| 4 | 1670 | -294 |
| 5 | 1201 | -530 |
| 6 | 688 | -545 |
| 7 | 1240 | 200 |

## Fire brings them down

An icicle that is hit by fire falls at once, without the rattle. We sprayed fire at number 1, and it
came down as soon as it had grown back, 36 times in a row, about every 1.6 seconds. So take care when you aim fire upward near Sir Weston.

The vacuum does nothing to them.

## When they stop

All seven belong to one big icicle in the middle, which turns slowly and does the choosing. It goes away, and takes the seven with it, as soon
as one of these is true:

- the light in the room is on, or
- Sir Weston is caught.

They fall even while he is still frozen, so the room is dangerous before the [fight](Catching-Portrait-Ghosts.md) begins.

## What was tested

In an emulator, with the USA version. Luigi stood in four places, and once ran in a square, and we wrote down every rattle, every fall and every change of his HP.
Of 159 rattles, 148 were from the icicle nearest to him at that moment. The other 11 were all from the run, when he had already moved on by the time we looked.
Switching on the light with a small program of ours removed all eight. That they stop when Sir Weston is caught, and that the vacuum does nothing, is read from the code.

**Where this comes from:** `AITurara_ExecRambleNearestIcicle` (`8006F820`), `AITurara_ExecState` (`8006F4A0`), `AITurara_SpawnIcicleAtPath` (`8006F5E4`),
`AIFall_ExecRamble` (`80070058`), `AIFall_ExecFall` (`80070170`), `AIFall_OnPlayerContact` (`8006FD14`), `AIFall_StartFallOnFireHit` (`8006FCB8`); the path `ice0` in
`Map/map2.szp`. The game's names are `turara` for the small ones and `bturara` for the big one: つらら (*tsurara*) is
[Japanese for "icicle"](learn-japanese/Things-and-Code.md).
