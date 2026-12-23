# Before a ghost appears

An [ordinary ghost](Ordinary-Ghosts.md) is in the room long before you see it. This page is about what it does there. When it shows itself is on
[When ghosts come out](When-Ghosts-Come-Out.md), and what comes next is on [How ghosts attack](How-Ghosts-Attack.md).

## The first time, it stands still

Until a ghost has shown itself once, it stays exactly where the game put it. It floats on the spot and only turns, so that it always faces Luigi.

So its first appearance always happens in the same place. If you know the room, you know where to look.

## After that, it moves

Once the ghost has vanished for the first time, it no longer stands still. It is invisible, and it goes through three steps:

1. **It wanders.** It flies straight ahead until it meets a wall, and leaves the wall in a random direction. This only
   lasts until Luigi is near enough. For most ghosts that is 900 units, so in most rooms it is over at once.
2. **It comes closer,** straight at Luigi.
3. **It circles him,** always looking at him, until [its moment](When-Ghosts-Come-Out.md) has come. At a wall it turns around and circles the other way.

That is why the second visit comes from a different side than the first.

## Close or wide

Every ghost circles at one of two distances, and it is the room that decides, not the kind of ghost.

| | Close circle | Wide circle |
|---|---|---|
| Distance in the settings | 200 | 500 |
| Distance we measured | 178 | 495 to 545 |
| Ghosts in normal play | 36 | 50 |
| Ghosts in the blackout | **106** | 7 |

**In the [blackout](Areas-and-Blackout.md) nearly all of them stay close.** A ghost that has just vanished there is soon back within 200 units of him.

In normal play, the close ones are in the Laundry Room, the Hidden Room, the Bathroom (20), the Washroom (42), the Safari Room, the Armory, the Artist's Studio and the Cellar.
The numbers are [room numbers](Rooms.md).
Garbage Can Ghosts always use the wide circle.

The wide circle is wider than many rooms. There the ghost only gets a piece of it, and goes back and forth along the walls.

## How fast they are

In units per frame. Luigi runs at 18, see [Luigi's moves](Luigis-Moves.md).

| Ghost | Wandering and coming closer, unseen | Circling | Attacking |
|---|---|---|---|
| Purple Puncher, Flash | 24 | 12 | 20 |
| Gold Ghost, Temper Terror | 24 | 12 | 14 |
| Blue Twirler, Blue Blaze | 24 | 12 | 10 |
| Garbage Can Ghost | 24 | 12 | 12 |
| Ghost Guy | 16 | 12 | 10 |
| Grabbing Ghost, both kinds | 12 | 12 | 8 |

The first and the last number change a little each time, by up to 1 up or down.

## Who does it differently

- **The 18 ghosts in [the Artist's Studio](The-Artists-Studio.md) and two Flashes in room 60** never wander. They go straight to step 2.
- **Ghosts that hide in furniture** stand still until Luigi disturbs their object. After that they circle like the others.
- **The [ghosts on the ceiling](Ghosts-on-the-Ceiling.md), [Bowling Ghosts](Bananas-and-Bowling-Balls.md) and [Speedy Spirits](Speedy-Spirits.md)** have their own ways.

## What was tested

In an emulator, with the USA version. Our program put Luigi in the Laundry Room, the Storage Room and the Pipe Room, let him stand still, and wrote down where the invisible ghosts were.

- Every ghost there stood on one spot until it first appeared, the longest for 340 frames. Then it appeared right there. The two we looked at in the Tea Room did not move either.
- After they vanished, we stopped them from coming out by changing one number of theirs. So we could watch the circling for longer than a normal game allows:
  - A Purple Puncher in the Laundry Room circled for 4,048 frames, more than two minutes. It was 178 to 179 units away almost the whole time, at a speed of 12, and turned around 86 times.
  - One in the Storage Room kept 486 to 498 units, and stayed on one side of Luigi because of the walls.
  - Two Grabbing Ghosts in the Pipe Room stayed between 501 and 546 units.
- The wandering, the other kinds of ghosts and the blackout are from the code and the tables.

**Where this comes from:** `move_type`, `search_type` and `cond_type` in the tables `enemyinfo` and `teidenenemyinfo` in `Map/map2.szp`; `mSpeedUnseen`, `mSpeedFight` and `mEyesight`
in each ghost's parameter file; and the code `EnGhostA_ExecNone_S02` (`0x800C7F64`), `EnGhostA_ExecSearch` (`0x800C8068`),
`EnGhostA_StopFacingAndForwardEvent08` (`0x800C7974`), `EnGhostA_SelectMoveStrategy` (`0x800C91A4`), `EnRandomMove_ExecMove` (`0x800D347C`),
`EnChase_ExecChase` (`0x800DB820`), `EnCircleMove_ExecCircle` (`0x800DB280`) and `EnThought_GetMoveSpeed`.
