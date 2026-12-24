# Chauncey

Chauncey is the first boss, and his fight always runs in the same order. The short version is under [boss fights](Boss-Fights.md#chauncey). This page
tells what he does next, and why. The scenes before it are under [how the boss fights begin](How-the-Boss-Fights-Begin.md).

## One round

| Step | How long |
|---|---|
| 1. Rocking horses, one turn after the other | two turns, or three below 50 HP |
| 2. Five balls, one per second | about 7 seconds |
| 3. He sinks and floats low: throw the ball | up to 13 seconds |
| 4. After a hit he is dizzy: pull | up to 10 seconds |
| 5. He breaks free, sulks for 7 seconds, then hops around the arena | about 15 seconds |

If you miss, or never throw, he goes straight back to the horses. **You get one shot per round.**

Until he hops, he floats behind the back wall. You can't reach him there, and he can't reach you. The invisible walls leave Luigi a field of 2,200 by 1,800 units.

## The rocking horses

A horse appears far behind Chauncey, on the right first, then on the left. It flies sideways in a big arc and **stops as soon as it has passed Luigi's place,
left or right**. It turns for about a quarter of a second, then charges straight at the front.

- **You decide when it comes.** Near the side where it starts, it stops after 1.4 seconds. On the far side it takes 4.6 seconds.
- **It doesn't follow you.** Once it charges, it can't turn. By our sums, 185 units to the side are enough: a third of a second of running.
- It moves 150 units per frame, eight times as fast as Luigi. So step aside while it turns, not when it comes.
- The next horse waits until the last one is gone.

## What changes below 50 HP

The game looks at his HP when the horses begin. Now there are three turns: left, right, then **both at once**.

| | 50 HP or more | below 50 HP |
|---|---|---|
| Time until the horse stops | 1.4 to 4.6 seconds | 0.8 to 2.6 seconds |
| Speed of the charge | 150 | 250 |

**The two horses together don't aim at you.** They always charge 480 units left and right of the middle. Luigi is safe if he just stands in the middle.

He can lose about 35 HP per round, so with good pulls he has 100, 65 and 30 HP. Only the third round is the fast one.

## The balls

They come in this order: left, right, middle, left, right. Each ball aims once, **at the moment it lands**, and then rolls straight on. So keep walking, and
change direction when it touches the floor.

- **Only the third ball counts.** The others burst at the wall. The third bounces back from it and stays.
- **Don't let the first two hit you.** He stops at once to laugh for 5 seconds, and the third ball never comes. The round is lost, and the horses start again.
- If the third ball itself hits you, it still stays.
- Even lying on the floor it costs 2 HP to touch. Suck it in from a distance.

Hold the vacuum on the ball until it sticks to the nozzle, and let go of the button to throw. It flies 100 units per frame in a straight line and never drops.
You can't keep it for the next round: when his time is up he shakes his rattle, and the ball disappears, even from the nozzle.

## Catching him

He is dizzy for 10.4 seconds. The horses and balls are gone, and you don't need the light.

- **At most about 35 HP per pull.** Then he wriggles for 2 seconds, in which he can still lose a few HP, and gets away.
- **If he slips away early, he does the same,** even after 1 HP. So [hold on well](Vacuum-and-Damage.md#pulling-the-right-way).
- At 0 HP he can't break free any more.

## When he hops

He hops from corner to corner, once around and back to the first one. If he floats on the right half, he starts at the back right, otherwise at the back left.
Each hop takes 1 second.

This is the only time he can touch you himself, for 10 HP. His corners lie 550 units to the side and 450 to the front or back. **In the middle he never
reaches you.** At the top of a hop you can also run under him.

## Left over

His figure can also walk (`aruku`), and has a second movement for the opening, almost 32 seconds long (`syutuge2`). The game only plays the first one, of 22 seconds.
There are [more like these](More-Unused-Things.md#movements-never-seen).

## What was tested

In an emulator, with the USA version:

- **The horses:** Luigi was held on one spot near each side. The horse stopped after 51 frames on the near side and after 132 on the far side, always in
  line with him, whichever side it came from.
- **Both horses at once,** with Chauncey's HP set to 49: they came at 480 left and right. A Luigi in the middle was not hit, one standing at 400 was.
- **A hit by one of the first two balls** ended the round every time, and no third ball came.
- **The hops:** Luigi stood in the middle for one full lap. Chauncey never came closer than 450 units and did no damage. This lap started at the back left.
- His HP after each round (100, 65, 30, 0) are from the full fight for [boss fights](Boss-Fights.md).

The rest is read from the code. The 185 units are only a sum.

**Where this comes from:** `KtEnBaby_EnterGarawait_S02` (`0x8009EB8C`) and `KtEnBaby_ExecGarawait_S02` (`0x8009EC34`) for the order of the horses,
`KtEnMoku_ExecSwoop` (`0x800A13C0`) and `KtEnMoku_EnterCharge` (`0x800A16C0`) for their flight, `KtEnBaby_ExecGarafire_S08` (`0x8009F1DC`),
`KtEnBabyball_RollTowardPlayer` (`0x800A2A1C`) and `KtEnBabyball_ExecThrown` (`0x800A3518`) for the balls,
`KtEnBaby_ExecRunSubStrategy_S0D` (`0x8009F808`) for the 35 HP, `KtEnBaby_ExecPoyon` (`0x8009FD54`) for the hops; `bbaby.prm`; the lengths of his
movements in `model/baby.szp`; the walls of map 10. The function names are ours. In the game's files he is `bbaby`, the horses are `moku` and the balls `babyball`.

See also: [boss fights](Boss-Fights.md), [the camera](The-Camera.md#boss-fights), [Bogmire](Bogmire.md).
