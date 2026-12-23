# Bananas and bowling balls

Two ghosts would rather throw things than come close. The Garbage Can Ghost eats bananas and drops the peels. The Bowling Ghost stands
in a dark hallway and bowls straight at Luigi. Both are easy once you know how their things move.

## The banana peel

| Age of the peel | What it does |
|---|---|
| up to 1 second | nothing, it is still landing |
| from 1 second on | Luigi slips on it |
| from 3 seconds on | the vacuum can take it away |
| the last 1.7 seconds | it flickers |
| 10 seconds | it is gone |

**Between the first and the third second you can slip on a peel, but not vacuum it.** So don't rush at a fresh one with the vacuum running. Give it a
moment, or walk around it.

- **He eats at a steady pace.** While Luigi keeps away, a new peel falls every 6.1 seconds, right in front of the ghost. So each ghost has one or two
  peels on the floor, never more.
- **He doesn't aim.** The peel leaves his hand mostly upwards and lands at his feet. It is dangerous where he is, not where Luigi is.
- **Slipping costs 5 HP,** and the HP are gone only [once Luigi lands](When-Luigi-Is-Hit.md#how-far-he-flies), about 0.8 seconds after his foot
  touches the peel. The peel stays for one more second and fades.
- **On the vacuum** he [drops one every 2 seconds](What-Ghosts-Leave-Behind.md).

## The bowling ball

He appears at his place in the hallway, makes a ball, and throws it. If he vanishes, he comes back to the same place.

| | |
|---|---|
| From appearing to the throw | 1.5 seconds with the ball in his hand |
| Speed | 40 units per frame, or 1,200 per second. That is a third of a second for 400 units |
| Damage | 5 HP |
| Time between two balls | 8.3 seconds after a hit, 8.3 to 9.6 after a miss |

- **He aims once.** At the moment the ball leaves his hand, it is sent to where Luigi is standing. After that it flies dead straight, at the same height,
  and never turns.
- **So step aside when he lets go, not before.** While he holds the ball he turns with you.
- **It breaks at the first wall.** It doesn't bounce back. In a long hallway it flies on for about two seconds.
- **He only throws while he is on the screen.** If he isn't, he circles Luigi at 450 to 550 units until he is.
- **Any touch of fire, water, ice or the vacuum makes him drop the ball.** It falls straight down.
- **He has no HP.** Stun him with the [flashlight](Flashlight.md) and the vacuum has him at once.

Where he waits and how often he is there is on [Hallways](Hallways.md).

## The ball that was a tomato

Inside the game the bowling ball is called `tomato`. That is no accident: the disc still holds an older copy of its file, in a folder
the game [no longer reads](Unused-Content.md), and there it is a small, slightly flattened red ball with a yellowish end. In the final file it is purple, half again as
big, has three finger holes, and carries the words "10 Round2".

So at some point a ghost in the hallway seems to have thrown tomatoes. Nothing else of that idea is left.

## What was tested

In an emulator, with the USA version, during the blackout:

- **Bananas,** in the Laundry Room with its three ghosts: peels lay there for 300 or 301 frames. One ghost dropped his at frames 34, 218, 402, 586 and 770, exactly 184
  apart. We put Luigi on fresh peels: the earliest slip came 46 frames after the peel had been dropped. With the vacuum held on
  one from the start, it began to move after 92 frames.
- **Balls,** in hallway 58: Luigi stood still, and four of four balls hit, 8 frames after the throw. Then we moved him 130 units aside at the moment of the throw, and
  three of four missed. The speed measured was 37 to 39 units per frame.
- **The tomato:** we looked at both models with our own tools.

Read from the code only: the circling, dropping the ball, and that he waits until he is on the screen.

**Where this comes from:** `EnAtkBanaoba_ThrowProjectile` (`0x800DF404`), `EnBanana_ExecIdle` (`0x800DFBF0`), `EnBanana_OnTouchPlayer`
(`0x800DF628`) and `enbanana.prm`; `AEnAtThrow_ExecCreate` (`0x800FE068`), `AEnAtThrow_ExecChase` (`0x800FE1F8`), `AEnAtThrow_ExecCast` (`0x800FE604`),
`AEnBeamBase_ExecState`; `putcher1.prm`, `tomato.prm`; `model/tomato.szp` and `tomato.arc` in `Game/game_usa.szp`.
