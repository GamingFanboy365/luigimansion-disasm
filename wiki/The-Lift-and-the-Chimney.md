# The lift and the chimney

Two ways between the floors are not doors or stairs. One goes up and down, the other only down.

## The lift

The lift stands in the middle of the [Clockwork Room](The-Clockwork-Soldiers.md) and goes up to the Roof.

**Its door is closed at first.** It opens when no ghost is left in the room, which means after all three Clockwork Soldiers are caught. Light alone is not enough: we switched it on
with the soldiers still there, and Luigi could not get in.

| Ride | Takes | Luigi gets out |
|---|---|---|
| up | 172 frames, about 5.7 seconds | on the Roof, in front of the lift |
| down | 118 frames, about 3.9 seconds | in the Clockwork Room, in front of the lift |

There is no button. Luigi walks onto the platform and it starts. On the way the picture goes black, and he is
put down at the other end.

**Down always works.** The way down asks for nothing at all. In a test it ran with the door below still locked, and Luigi got out on the free side of it.

### In the blackout

During the [blackout](Areas-and-Blackout.md) the soldiers are gone, and so is the door of the lift. Luigi can walk right onto the platform. Whether it moves depends on what he did before:

| The three soldiers | The lift |
|---|---|
| were caught before the lights went out | goes up and down as always |
| were never caught | does not go up. Nothing happens on the platform |

The empty room does not help here. The game notes that the soldiers are beaten only while the lights work.

## The chimney

One chimney on the Roof is open. It drops Luigi into the **Sealed Room**, which has no door that he can come in by.

1. Luigi walks up to it and is gone after 20 frames, less than a second.
2. He stands in the Sealed Room, under the chimney. He has not lost any HP.
3. Then he gets what one gets under a chimney: he starts, the picture shakes, and **soot falls on him twice**.
4. After about 8.3 seconds in all he is free to move.

Now and then there is one more surprise near the landing spot. A pest may come out, with a chance of [one in five](Mice-Bats-and-Flying-Things.md).

## Where Luigi can be put

Both ways use a list of ten numbered spots. The other scenes that move Luigi use it too:

| Spot | Where | Used by |
|---|---|---|
| 3 | Roof | the lift, up |
| 4 | Clockwork Room | the lift, down |
| 6 | Foyer | both [Boo gates](The-Boo-Gates.md) |
| 7 | Sealed Room | the chimney |
| 8 | Armory | [Jarvis](Jarviss-Jars.md), when Luigi refuses or loses his game |

## What was tested

In an emulator, with the USA version. A small program of ours put Luigi in the room or on the Roof. He then walked by himself.

- **Up:** two games, two rides in each. For this we did not catch the soldiers. Our program told the game not to count them, and the door opened at once. Before that, he was
  stopped in front of it in every try, with and without light.
- **Down:** three rides in three games, all with the same time. In a fourth game he got out below, walked off, and could not get back in, because
  the soldiers were still there.
- **The chimney:** two timed falls with the same result to the frame, and three more before that.

- **In the blackout:** three games, one without the soldiers' mark and two with it.

**Where this comes from:** the scripts `event30` (up), `event40` (down), `event43` (chimney), `event83` (soot) and `event33` (Jarvis). The lists of map 2: `observerinfo` with the
door `otobira` and its action `OPEN`, and the `luige` entries of `characterinfo` with the numbered spots. `CondEnemyDie_ExecState` (`0x800DCC24`) and `Mission_CountEnemiesInRoom`
(`0x800E9948`) wait for the last ghost, and `Mission_GetLuigiAppearPoint` (`0x800E95C0`) looks up a spot. The names of the last two functions are ours.
