# Boolossus

Boolossus is 15 Boos in one. He has no health: burst him, freeze the small Boos and catch them before they gather again. The basics and the freeze times
are in [Boss fights](Boss-Fights.md#boolossus). This page is about what happens when, and why.

## A round, step by step

1. **He bounces after Luigi.** For the first 4 seconds of every flight nothing can burst him. After that he comes straight at Luigi.
2. **He bursts** at the top of one of the two horse statues.
3. **The small Boos scatter.** For a little over a second, while they fly apart, ice does nothing to them.
4. **19 seconds after they start** a cloud of smoke shows where they will meet. One second later they set off.
5. **He grows back** in less than 2 seconds, and a new round begins.

**You choose the meeting point.** The room is divided into 7 strips from left to right. He comes back in the middle of the strip where Luigi stands when
the smoke appears. So go to a statue in time, and the next round starts near it.

**The music counts along.** While he is split it plays faster, and faster still with every Boo caught: about 1.4 times as fast for the last one.

## Bursting him

He shrinks as you catch Boos, and that makes him harder to burst:

| Boos left | His size | How high he must be |
|---|---|---|
| 10 to 15 | 8 | any height will do |
| 5 to 9 | 4 | a little above the floor |
| 2 to 4 | 2 | about 100 units above the floor |

So later on he has to be in the middle of a bounce, or lifted by your vacuum. One bounce takes about 2 seconds.

**After he has hit Luigi he is harmless for 3.3 seconds.** But then he can hardly be burst either: for that time there is nothing solid about him.

**Don't grab him too early.** In the first 4 seconds the vacuum also pushes him towards the middle of the room, away from both statues.

## Not every Boo attacks

At each split the game gives out roles. Most of the Boos only keep their distance: they come closer from 1350 units and back off from 850. Only a few
may laugh and dash:

| Boos left | Boos that can dash | Length of a dash |
|---|---|---|
| 11 to 15 | 1 or 2 | about 70 units |
| 8 to 10 | 1 | **about 1300** |
| 5 to 7 | 2 | about 900 |
| 2 to 4 | all, up to 3 | up to 550 |
| 1 | the last one | 450 to 550 |

A Boo starts its dash 300 to 700 units away from Luigi. So:

- **With 11 or more left, no dash can reach him.**
- **With 5 to 10 left, every dash is long enough.**
- **With fewer, the dash is too short** if Luigi is more than about 600 units away.

A dash goes in a straight line, and its direction is fixed when it starts. So step to the side.

**When does it laugh?** It must be on the screen, behind Luigi, and about level with his head. After a dash it waits at least 2 seconds. With 7 or fewer
left it doesn't laugh while Luigi is spraying something.

## Free chances

- **At exactly 12 and exactly 9 Boos left** all of them stop and laugh together, 6.7 seconds after the split. It lasts 2 seconds, and you can freeze them.
- **Some are shy.** While 2 or more are left, some cover their faces when Luigi looks at them from less than 600 units away. They stay where they are
  until he looks away, or comes closer than 200.
- **The light works on all of them.** A small Boo in the beam of the flashlight covers its face and stops. Spraying ice ends that at once.

## Ice

**There are two sources**, one in front of each statue. A new [ice spirit](Fire-Water-and-Ice.md#how-to-call-one) comes after a third of a second of
vacuuming, or by itself when Luigi is within 200 units. Only one is out at a time.

**When the others gather, a frozen Boo gets away even from the vacuum.** One second after the call it breaks free and leaves, unless it is the last.
Otherwise the ice holds as long as you pull. In its last second a frozen Boo shakes. It is caught as soon as it is 40 units from the nozzle.

## Never used

The opening scene still has old instructions for the big Boo: fall, laugh, move, start fighting. The first character of each line is missing, so the
game skips them, and he does it all by himself. The state that the last line would start is still in the game. We found nothing else that starts it.
[Two more unused states](Boss-Fights.md#probably-never-seen-in-the-game) are described with the other bosses.

## What was tested

In an emulator, with the USA version. We removed some of the small Boos with a small program of ours to begin a round with fewer:

- **The meeting point:** with Luigi far left, in the middle and far right, he grew back in the middle of that strip each time.
- **Laughing together:** with 12 and with 9 left, all of them laughed at once, 202 frames after the start, for 61 frames. With 15 and with 3 it never happened.
- **The dashes:** 77 units with 15 left, 1,165 and 1,346 with 9, up to 556 with 3, and 449 to 556 for the last Boo. With 12 and 6 left we saw none.

The rest is read from the code. The time of a bounce, the heights and the dash with 5 to 7 left are sums. More that was measured is under [Boss
fights](Boss-Fights.md#probably-never-seen-in-the-game).

**Where this comes from:** the big Boo `SaEnBossTelesa` with `SaEnBossTelesa_ExecFly02` (`0x80137E24`), `SaEnBossTelesa_IsTouchingSplitPoint`
(`0x80139600`), `SaEnBossTelesa_UpdateCollisionShape` (`0x80139954`), `SaEnBossTelesa_ExecTimerThenGotoSt6` (`0x8013850C`),
`SaEnBossTelesa_FlagMinisToLaugh` (`0x80138BF4`), `SaEnBossTelesa_CalcGatherPosByPlayerLane` (`0x80139B38`) and `SaEnBossTelesa_AssignMiniRoles`
(`0x80138F2C`); the small ones `SaEnBossMiniTelesa` with `SaEnBossMiniTelesa_CanLaughBehindPlayer` (`0x8013C15C`), `SaEnBossMiniTelesa_ExecNormal_S0B`
(`0x8013C458`) and `SaEnBossMiniTelesa_ExecSuction` (`0x8013B714`); the tables at `0x80379464` and `0x803794F4`; `Map/map11.szp`; `Event/event72.szp`.
The function names are ours.

See also: [Boss fights](Boss-Fights.md), [Boos](Boos.md), [Fire, water and ice](Fire-Water-and-Ice.md), [The flashlight](Flashlight.md).
