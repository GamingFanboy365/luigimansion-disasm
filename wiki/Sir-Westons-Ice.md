# Sir Weston's ice

Sir Weston sits frozen in the Cold Storage. He never takes a step. What makes the fight dangerous is the ice he sends out,
and the [icicles](Icicles.md) above Luigi's head.

## Before the fight

While the two fires are out, he is harmless, and he can't be harmed either. Fire on him does nothing at all. He is only visible while the
[flashlight](Flashlight.md) points away from him.

Light **both** fires. He wakes up, the camera rises, and he scolds Luigi in five windows. The fight starts after that.

## His attack

He repeats the same thing over and over:

1. He looks for Luigi for about two thirds of a second and turns to him.
2. He gets ready to strike for 1 second and keeps turning with Luigi.
3. **Now the direction is fixed.** A row of ice runs across the room in a straight line, away from him.
4. Then he starts again. It takes about 2.3 seconds from one row to the next.

| | |
|---|---|
| A new piece of ice | every 4 frames, about 7 a second |
| Each one further out by | 90 units |
| The row moves at | about 22 units per frame |
| Each piece is off the line by | up to 30 units |
| A piece reaches | 100 units to every side |
| It lasts | about 1.4 seconds |
| Damage | 5 HP, and Luigi is [frozen](Burning-Soaked-Frozen.md), which costs 1 HP more every third of a second |

**Step aside when the ice starts, not before.** Until then he turns with you. Once the row runs, it can't turn any more. It is about 200 units
wide, so one step isn't enough.

**A piece of ice stays there for 1.4 seconds.** Don't walk across the row right behind its tip.

## Melting him

Fire on him takes away ice. He has 100, and each frame of fire takes 1, so a little over 3 seconds are enough. He melts at any
moment, also while he attacks, and he doesn't freeze again while you wait: do it in several short bursts if you
like.

At zero his heart shows for **2 seconds**. Only now does the light work.

| What happens then | His ice afterwards |
|---|---|
| you don't stun him in time | back to 100 |
| you stun him, but the stun runs out | back to 100 |
| the light was on him for too long | **only 10** |
| he breaks free of the vacuum | **only 10** |

So an escape from the vacuum isn't so bad. When he is back, **a third of a second of fire** is enough for the next heart.

After an escape he vanishes for 4 seconds. They only count while Luigi is more than 100 units away from his place. He comes back to the same spot, and there is
no second speech.

## Leaving the room

If Luigi goes out, both fires go out, Sir Weston freezes again, and his ice is back to 100. You have to light the fires again.

## What was tested

In an emulator, with real fire on both fires and on the ice:

- **The rows:** 23 of them, one every 67 to 70 frames. In a corner near him a row had three pieces, about 80, 175 and 265 units away from him, one every 4 frames. Each lasted 40 to 42 frames.
- **Being hit:** 5 HP at once, then 1 HP every 10 frames, 8 times in a row. So standing still cost 13 HP per hit.
- **Too much light:** he vanished, and came back with 10 of 100, all three times. With so little ice left his next heart came quickly.
- The return to 100 after a missed heart was seen in [earlier tests](Catching-Portrait-Ghosts.md#what-was-tested), like the speech and the 2 seconds of the heart.

Read from the code only: the same 10 after breaking free of the vacuum, and how the row runs across the whole room.

**Where this comes from:** the class `AISnowman` with `AISnowman_ExecFrozenWaitLamps`, `AISnowman_ExecAttack`, `AISnowman_ExecThrowIce`, `AISnowman_MeltOnFireHit`,
`AISnowman_ExecChance` and `AISnowman_ReturnToMapPos`; the pieces of ice are the class `AIIce` with `AIIce_ExecHitPlayerUntilEffectEnds`; `AILamp_LitCount` (`0x804D8768`)
counts the burning fires. The speech is `Event/event89.szp`. The function names are ours. In the game's files he is `snowman`.

See also: [icicles](Icicles.md), [what starts a scene](What-Starts-a-Scene.md#a-chain-you-can-watch), [when a portrait ghost shows its heart](Catching-Portrait-Ghosts.md).
