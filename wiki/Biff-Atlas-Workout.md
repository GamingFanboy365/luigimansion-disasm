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

If he isn't caught in those 4 seconds, he gets up and charges again. From then on, **one hit** is enough to knock him down.

## How dangerous is he?

His fists cost **20 HP**, twice as much as a shot from a [Clockwork Soldier](The-Clockwork-Soldiers.md), and Luigi does [two flips](When-Luigi-Is-Hit.md).
Five of those and Luigi is finished.

| Test | Hits on Luigi | Time from one to the next | Top speed |
|---|---|---|---|
| after 1 hit, Luigi stands still | 7 | 7 to 20 seconds | 8 units per frame |
| after 2 hits, Luigi stands still | 9 | 6 to 8 seconds | 10.7 |
| after 2 hits, Luigi runs in a small square | 9 | 6 to 10 seconds | 10.7 |

**Running in a small square didn't help.** He keeps turning toward Luigi while he charges.

**He pauses after every hit.** He takes about 2 seconds to show off (`TYAKASU`, "to make fun of") and backs away before he starts again.

## What follows from this

- **Take your time before the first hit.** Until then the room is safe. Look around, and choose the bags you want to use.
- **Don't stop after the second hit.** That is when he is fastest, and only one more is missing.
- **Let him come to you.** The bag has to be within 200 units of him when it swings. Once he charges, he brings himself there: stand so that a bag
  hangs between you and him.

This plan follows from the numbers. We haven't played it in one go.

He is only visible while Luigi looks away from him, as long as he hasn't been hit.

## What was tested

In an emulator, with the USA version. For these tests, a small program of ours placed the swing of a bag right next to him, and filled up
Luigi's HP when it got low. It also kept Luigi near the middle of the room. The real bags were tested earlier: three real knocks brought out the
heart, see [when a portrait ghost shows its heart](Catching-Portrait-Ghosts.md).

The rule about when he is visible and the 200 units are read from the code.

**Where this comes from:** the class `AEnBuilder` with `AEnBuilder_ExecCirclePlayer`, `AEnBuilder_ExecChase`, `AEnBuilder_ExecTyakasu` and
`AEnBuilder_CheckSwingFurnitureHit`, and the settings file `builder.prm`. The function names are ours. In the game's files he is `builder`, and his weight is
`barbell`.

See also: [things that wake a ghost](Things-That-Wake-a-Ghost.md), [the camera](The-Camera.md).
