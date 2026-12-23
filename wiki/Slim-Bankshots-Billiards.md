# Slim Bankshot's billiards

Slim Bankshot flies around the table in the Billiards Room and plays on his own. To get at his heart, Luigi has to join in: catch a ball with
the vacuum, and hit Slim with it three times.

## One round

1. **He flies around the table**, above the floor, along a fixed path.
2. **He stops and aims.** In all our tests he did this at nearly the same place beside the table.
3. **He shoots.** About 3 seconds after he starts to aim, the cue ball hits the three balls on the table. The cue ball disappears.
4. **The three balls fly off**, each in its own random direction. The game rolls a number from 0 to 359 degrees for every ball.
5. **They bounce** off the walls. After 6 bounces, a ball vanishes. In our tests that took between 5 and 14 seconds.
6. **They come back.** All three lie on the table again before the next shot.

The whole round takes about **18 seconds**, as steadily as a clock. Hitting him upsets the rhythm.

## How dangerous are the balls?

One ball costs **5 HP**. We let him play against a Luigi who only stood there, at three places in the room:

| Luigi stood | Shots | Balls | Hits |
|---|---|---|---|
| about 400 units from the table, near the place where Slim shoots | 8 | 24 | 0 |
| about 400 units from the table, at another side | 7 | 21 | 4 |
| about 600 units from the table | 7 | 21 | 1 |

That is 5 hits from 66 balls. The balls aren't aimed at Luigi, so where you stand is mostly luck.

**Touching Slim himself never hurts.**

## Catching a ball

- **Luigi can hold one ball at a time.** If the vacuum reaches a second one, that ball just vanishes.
- **He can hold it as long as he likes.** We held balls for 14 seconds, and they stayed until we let go. Slim goes on playing meanwhile.
- **A hit makes him lose it.** When another ball hit Luigi, the one on the nozzle was gone in the same moment.
- **Letting go shoots it.** It flies where the nozzle points, as fast as when Slim shot it.

## Hitting Slim

- **Three hits** are needed, and a miss doesn't take one away.
- **His own shots don't count.** Only a ball that Luigi has thrown can hurt him. In 22 shots, he never hit himself.
- **A thrown ball counts until it vanishes.** It doesn't have to be a direct hit. One of ours bounced around for 5 seconds and then hit him.
- **Not twice in a row.** For 50 frames (1.7 seconds) after a hit, another one does nothing.

After the third hit he goes down. Two seconds later his heart shows, for 4 seconds. If he gets away, one more hit is enough.

**The best moment:** hold a ball and wait until he aims. He stays at the same place from then until after the shot, about 4 seconds in all.

**Finding him:** he is only visible while Luigi looks away from him. His cue and the balls give him away.

## What was tested

In an emulator, with the USA version. A small program of ours put Luigi in the room and wrote down every shot, ball and loss of HP. In three runs he
stood still. In five more he used the real vacuum, and we filled up his HP when it got low. In three of those five, the balls were held on purpose.
In the other two, a few balls left the nozzle after less than a second, although we hadn't let go. We don't know why. Our program was turning Luigi and the
nozzle at that time, so it may be to blame.

The random directions, the number of bounces, the second ball and the moment when he is visible are read from the code.

**Where this comes from:** `SplitBallAngle` and the other functions of the class `AEnHustler`, the ball class `AEnBeam1` with `AEnBeam1_TryHandToPlayer`,
`AEnBeam1_ExecFly` and `AEnBeam1_MaxBounceCounts` (`804D4230`). In the game's files he is `hustler`, the balls are `htama1` to `htama3`, the cue
ball is `htama4` and the cue is `hcue`.

See also: [when a portrait ghost shows its heart](Catching-Portrait-Ghosts.md), [things that wake a ghost](Things-That-Wake-a-Ghost.md).
