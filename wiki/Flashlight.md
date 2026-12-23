# The flashlight

The flashlight stuns a ghost so that the vacuum can take hold of it. How long that
lasts depends on the ghost, on the distance and on the mansion.

## How a stun works

1. The light touches a ghost whose heart can be reached. The ghost stops and shakes.
2. **While the light stays on it,** the stun does not run out, but the game counts. Once
   the ghost has been lit for longer than its stun time, it fades away and escapes.
3. **When the light leaves it,** the ghost stays stunned for its stun time, and then
   recovers.

So the same number works twice: it is how long you may keep the light on, and how long you
have left after that. Start the vacuum early and neither matters.

## Stun times

| Ghost | Full stun time |
|---|---|
| Most [portrait ghosts](Catching-Portrait-Ghosts.md) | 4 seconds |
| Mr. Bones | 2 seconds |
| Temper Terror, Flash, Blue Blaze | 1.3 seconds |
| Blue Twirler | 1 second |
| Gold Ghost, Grabbing Ghosts, Mirror and Cinema Ghost, Ghost Guys, Garbage Can Ghost, Bowling Ghost, Speedy Spirits | 0.8 seconds |
| Purple Puncher | 0.7 seconds |

Among the portrait ghosts, Sue Pea, Henry and Orville, Jarvis and the Clockwork Soldiers have
only 1 second.

## Distance matters

The time above is for a ghost up to 100 units from the light. Farther away it shrinks
evenly, and from 400 units on almost nothing is left: a single frame, a thirtieth of a
second. For a Gold Ghost that means:

| Distance | Stun |
|---|---|
| 100 or less | 0.8 seconds |
| 200 | about 0.55 seconds |
| 300 | about 0.3 seconds |
| 400 or more | 1 frame |

The beam itself reaches much farther, up to 1000 units. A ghost at that distance is hit by
the light, but it is free again as soon as the light moves on. If the light stays on it, it fades away after two frames. For
a [Speedy Spirit](Speedy-Spirits.md#get-close-before-you-light-him) that means it is lost for good.

**Portrait ghosts are the exception.** They always get their full time, near or far.

In the [Hidden Mansion](Hidden-Mansion.md) the time is cut in half. Again, portrait ghosts are
the exception.

## When the light does not count

- **In a lit room** the flashlight is off.
- **Behind something.** The ghost must be on the screen and in a clear line from the light.
- **While the heart is hidden.** Many ghosts ignore the light until something has happened to
  them. For the portrait ghosts that is a [page of its own](Catching-Portrait-Ghosts.md).

## What was tested

In an emulator, with the USA version, one ghost of each kind. A small program aimed Luigi and
switched the light.

| Ghost | Test | Expected | Measured |
|---|---|---|---|
| Neville | light kept on him | escapes after 120 frames | 121 |
| Neville | light off, 325 units away | free after 120 frames | 122 |
| Neville | the same in the Hidden Mansion | 120 | 121 |
| Bowling Ghost | light kept on it, close | escapes after 25 frames | 26 |
| Bowling Ghost | light off, 220 units away | about 15 | 17 |
| Bowling Ghost | the same in the Hidden Mansion, 211 units away | about 8 | 9 |

The game runs at 30 frames per second. The times of the other ghosts are read from their
parameter files, not measured.

**Where this comes from:** `EnLight_CalcBindFrames` (`0x800DBE8C`), `EnLight_ExecBind`
(`0x800DBBAC`), `HandLight_HitEnemiesInView` (`0x800859EC`), `HandLight_TestSphere`
(`0x80085544`), `Player_UpdateHandLight` (`0x800B82A8`), and `mLightBindFrame`,
`mMinLightBindRange` and `mMaxLightBindRange` in the ghosts' parameter files.
