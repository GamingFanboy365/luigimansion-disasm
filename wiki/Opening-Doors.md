# Opening doors

Luigi opens a door with **A** and walks through by himself. This page shows how close he has to be, how long it takes, and a second way to
open a door that was finished but never got a button: **peeking**.

Which doors are locked, and where the keys are, is on [Keys and doors](Keys-and-Doors.md).

## How close is close enough

We put Luigi in front of the big double door in the Foyer and pressed A:

| Distance from the door | What happened |
|---|---|
| 60, 90 and 110 units | he opened it |
| 130 units and more | nothing |

**It does not matter which way he looks.** Sideways, half turned away, even with his back to the door: he opened it every time. The program does have a
setting for this, but it is set so low that it never says no.

**He need not stand in the middle.** Even 200 units to the side he opened it. He then walks to the right spot first, which costs him up to 12 frames.

## What happens then

1. He walks to a fixed spot in front of the door.
2. The game looks if the door is locked. If it is and he has the key, [the key scene](Keys-and-Doors.md) starts.
3. If it is one of the [fake doors](Fake-Doors.md), it hits him now.
4. Otherwise he goes through, and the room changes the moment the door starts to move.

From letting go of A until he could walk again took **63 to 65 frames**, about two seconds. Standing 200 units to the side made it 77. Here Luigi had to pull; where he can
[push](Push-or-Pull.md), it takes 45.

- **Holding A does not help.** We held it and walked into the door: it stayed shut. You have to press A at the door.
- **If something is in the way**, he gives up walking after 300 frames, ten seconds, and opens the door from where he is. This one is read from the program.

## The door you can peek through

The game knows a second way to open a door: only a bit. It has four steps with names of their own: "OpenHalfway", "OpenHalfwayWait", "OpenHalfwayOpen" and
"OpenHalfwayClose". There are movements for both sides of a door, one set for pulling and one for pushing.

It can't happen in the game. When A opens a door, the game always chooses the full opening. The two buttons for "open it all the way" and "shut it again" are
set to **no button**.

**So we gave it buttons.** We took A off the full opening and put the other two on X and Y:

| Step | What happened |
|---|---|
| A at the door | Luigi set the door ajar in a bit more than a second and stopped there |
| No other button | he stood and waited. Walking and the other buttons did nothing. He is stuck there for good |
| X ("open") | after half a second he was free again, but on the **same side**, and the door shut |
| Y ("close") | the same, and the door was shut a little sooner |

So the peek works, but going on from there does not: with "open" he should end up in the next room, and he does not. It looks like the idea was
dropped before that part was done.

## What was tested

Everything in the two tables, the directions, the sides and the times: in an emulator with the USA version, at the door between the Foyer and the hallway behind it, with its
[barrier](Areas-and-Blackout.md) switched off. We changed the buttons in the memory of the running game.

The Japanese version has the same button table and the same steps.

**Where this comes from:** `PlayerDoor_FindDoorAhead` (`0x8007999C`) with `PlayerDoor_ReachDist` and `PlayerDoor_MinFacingDot`,
`PlayerDoor_StartApproach` (`0x80079C30`), `PlayerDoor_StepTowardTarget`, `PlayerDoor_CheckLockAndStartOpen`, `PlayerDoor_EnterFromHalfOpen`
(`0x8007A044`), `PlayerDoor_BackOutFromHalfOpen` (`0x8007A090`), `Door_ApplyAction` (`0x8001AD2C`) and `PlayerInput_FillDefaultConfig`
(`0x80081098`), which leaves the two buttons empty. The names of the steps are the game's own, the function names are ours.

See also: [Keys and doors](Keys-and-Doors.md), [Fake doors](Fake-Doors.md), [Hallways](Hallways.md), [More unused things](More-Unused-Things.md).
