# Shivers's long walk

Shivers, the butler, paces up and down in [hallway 18](Hallways.md), next to the Washroom. Luigi can't catch him there. He has to set the butler's candles on fire, and then find him
again somewhere else.

## Lighting the candles

He carries three candles. Touch one of them with [fire](Fire-Water-and-Ice.md), and all three burn. As long as they are out, he is invisible, and the candles are all there is to see.

He is horrified for about 4 seconds. Then he runs.

## The way he takes

It is always the same way, and he doesn't care whether Luigi follows. We measured it twice:

| After the candles catch fire | Where he is |
|---|---|
| 4 seconds | starts running |
| 8 to 9 seconds | hallway 53, past the Ball Room |
| 15 to 16 seconds | hallway 6, where he first turns right and then comes back through the whole hallway |
| 32 to 33 seconds | the Laundry Room |
| 37 to 38 seconds | the Butler's Room |
| 42 to 43 seconds | sits down |
| **about 45 seconds** | **the heart shows** |

He slips through the doors of the Laundry Room and the Butler's Room without opening them.

**You don't have to run after him.** In hallway 6 he goes the wrong way at first, all the way to the other end. Luigi can go straight to the Butler's Room and wait there.

## The heart

He sits down, burns himself on his own candles and jumps up in pain. That is the moment.

| | How long the heart shows |
|---|---|
| nobody shines a light on him | about 110 frames (3.7 seconds) |
| the [flashlight](Flashlight.md) is on him the whole time | about 470 frames (15.7 seconds) |

So the light helps a lot here.

## If you miss it

He disappears, his candles go out, and **2 seconds later he is back in hallway 18**, invisible and pacing. The whole game starts again: fire, and the long way to the Butler's Room.

In the two tests, 57 and 64 seconds passed between lighting the candles and his return.

## If he breaks free

This is much better for you. If the vacuum already had hold of him, and Luigi is still in the room, he doesn't go back to the hallway:

1. His candles go out and he disappears.
2. About 2 seconds later he comes in through the door of the Butler's Room, **with his candles burning**.
3. He sits down again, and **13 seconds after he broke free, the heart shows once more**.

He also keeps the HP he has left. So stay in the room and wait next to his seat.

## Is he dangerous?

- Touching him hurts, but only while he is visible. After a touch he does nothing for 4 seconds.
- He has 100 HP, and the vacuum may be up to [60 degrees](Vacuum-and-Damage.md#pulling-the-right-way) off.

Catch him, and the light in the Butler's Room goes on, [wherever he was caught](Lighting-Rooms.md).

## What was tested

In an emulator, with the USA version. A small program of ours put Luigi in the hallway and aimed real fire at a candle. In one run Luigi followed the butler closely, with the flashlight on, and in
the other he stayed in the hallway. We wrote down where Shivers was, and when. We didn't use the vacuum in these two runs.

Then we caught him, in three runs out of three, with real fire, light and vacuum. Our program lit the candles, waited, put Luigi into the Butler's Room and turned him toward Shivers:

| Run | Heart shows after | HP after each pull | Caught after |
|---|---|---|---|
| 1 | 46 seconds | 33, 0 | 80 seconds |
| 2 | 44 seconds | 80, 34, 0 | 95 seconds |
| 3 | 50 seconds | 0 | 68 seconds |

All times count from the moment the candles caught fire. The one pull in the third run took 14.5 seconds.

The rule about touching him is read from the code.

**Where this comes from:** the class `SaEnSituji`, with `SaEnSituji_TryLightCandles`, `SaEnSituji_ExecMoveToPathPoint`, `SaEnSituji_ExecHetaru` (the fright) and
`SaEnSituji_ExecWaitThenRespawnOnPath`. The function names are ours. [Situji](Japanese-Names.md) is Japanese for butler, and his way consists of the eight
paths `s0` to `s7`. The map has 26 more, `situji0` to `situji25`, but we found no other mention of them.

See also: [reading a ghost's heart](Reading-a-Ghosts-Heart.md), [what exists when](What-Exists-When.md).
