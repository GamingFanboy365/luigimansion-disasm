# Biff Atlas's workout

Biff Atlas lifts weights in the Rec Room and takes no notice of Luigi. He only gets dangerous once Luigi starts to hit him, and every hit makes it worse.

## What each hit does

The hits have to come from his own [swinging equipment](Things-That-Wake-a-Ghost.md#biff-atlas-and-his-equipment). Nothing else counts.

| Hits | What he does |
|---|---|
| 0 | Lifts his barbell. He doesn't attack, however long you wait |
| 1 | Loses the barbell, staggers for about 5 seconds, then comes after Luigi |
| 2 | Staggers again, then **charges straight at Luigi**, over and over |
| 3 | Falls down. About 2 seconds later his heart shows, for 4 seconds |

As long as he is busy with his barbell, he is only visible while Luigi looks away from him.

What happens next depends on the vacuum:

- **Nobody grabs him:** after 4 seconds he gets up and charges again.
- **The vacuum grabs him, but he gets away:** he disappears, and is back at his barbell a few seconds later. **He is calm again** and leaves Luigi alone.

Either way the three hits still count. From then on, **one hit** is enough to knock him down.

**Don't leave the room.** If Luigi steps out, even for a moment, all hits are forgotten and Biff starts again from the beginning.

## How dangerous is he?

His fists cost **20 HP**, twice as much as a shot from a [Clockwork Soldier](The-Clockwork-Soldiers.md), and Luigi does [two flips](When-Luigi-Is-Hit.md).
Five of those and Luigi is finished.

| Test | Hits on Luigi | Time from one to the next | Top speed |
|---|---|---|---|
| after 1 hit, Luigi stands still | 7 | 7 to 20 seconds | 8 units per frame |
| after 2 hits, Luigi stands still | 9 | 6 to 8 seconds | 10.7 |
| after 2 hits, Luigi runs in a small square | 9 | 6 to 10 seconds | 10.7 |

**Running in a small square didn't help.** He keeps turning toward Luigi while he charges.

**The equipment hits back, too.** It swings to Biff and then returns. If Luigi is still standing there, it costs him 5 HP.

**He pauses after every hit.** He takes about 2 seconds to show off (`TYAKASU`, "to make fun of") and backs away before he starts again.

## What follows from this

- **Take your time before the first hit.** Until then the room is safe. Look around, and choose the bags you want to use.
- **Don't stop after the second hit.** That is when he is fastest, and only one more is missing.
- **Let him come to you.** The bag has to be within 200 units of him when it swings. Once he charges, he brings himself there: stand so that a bag
  hangs between you and him.
- **Walk up to the equipment while you press A.** It is wide, and Luigi has to be right next to it. Standing a step away does nothing.

## Two complete fights

We played this plan with real knocks, the real [flashlight](Flashlight.md) and the real vacuum. In these two, Biff was caught:

| | First fight | Second fight |
|---|---|---|
| third hit | after 16 seconds | after 16 seconds |
| first time on the vacuum | 100 to 51 HP | 100 to 61 HP |
| second | 51 to 0 HP | 61 to 33 HP |
| third | | 33 to 11 HP |
| fourth | | 11 to 0 HP |
| knocks altogether | 4 | 6 |
| **caught after** | **48 seconds** | **68 seconds** |
| HP Luigi lost | 10 | 16 |

His fists didn't touch Luigi once. Nearly all of the damage came from the equipment swinging back.

It doesn't always go so smoothly. A third fight, played the same way, ended without a catch: Biff got away from the vacuum twice and still had 76 HP. In earlier attempts he hit Luigi up to five times before the third hit, because Luigi was slow to reach the next piece of equipment.

## What was tested

In an emulator, with the USA version.

- **The table of his attacks:** a small program of ours placed the swing of a bag right next to him, filled up Luigi's HP when it got low, and kept Luigi near the middle of the
  room.
- **The two complete fights:** knocks, light, vacuum and pulling were real. Our program moved Luigi quickly from one piece of equipment to the next, turned him toward Biff
  when the heart showed, and kept him from slipping out through the doors. By hand it will take longer.

The rule about when he is visible and the 200 units are read from the code.

**Where this comes from:** the class `AEnBuilder` with `AEnBuilder_ExecCirclePlayer`, `AEnBuilder_ExecChase`, `AEnBuilder_ExecTyakasu` and
`AEnBuilder_CheckSwingFurnitureHit`, and the settings file `builder.prm`. The function names are ours. In the game's files he is `builder`, and his weight is
`barbell`.

See also: [the Rec Room](The-Rec-Room.md), [things that wake a ghost](Things-That-Wake-a-Ghost.md), [the camera](The-Camera.md).
