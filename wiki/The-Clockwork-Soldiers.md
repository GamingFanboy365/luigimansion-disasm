# The Clockwork Soldiers

Three toy soldiers wait in the Clockwork Room. They wake up when all [three wind-up toys](Things-That-Wake-a-Ghost.md#instruments-and-toys) run at the
same time. They look like triplets, but the game gives each of them its own settings.

## Three different soldiers

| Soldier | Speed | Shoots from up to |
|---|---|---|
| `doll1` | 6 | 400 units |
| `doll2` | 8 | 350 units |
| `doll3` | 10 | 300 units |

So the slowest one shoots the farthest, and the fastest one has to come closest. They come nearer until Luigi is in range, and then stay about there:
at 385, 330 and 260 units in our tests. This way they often end up at three different distances from you.

## How they shoot

- **Every 3 seconds.** Once a soldier has you in range, he aims, shoots and lowers his gun again and again, once every 97 frames.
- **All three alike.** The rhythm is the same for all of them, but they don't start together. The shots can come one after the other.
- **10 HP per hit**, and Luigi does [two flips](When-Luigi-Is-Hit.md). After that he is safe for a moment, so the other two can't add to it.

A Luigi who stood still lost 10 HP about every 7 seconds. We tried two places: 10 hits in 73 seconds and 10 hits in 75 seconds.

**A Luigi who ran wasn't hit at all.** In 69 seconds, no shot touched him. He only ran back and forth, and turned about once a second. The soldiers
kept shooting the whole time. The part of the gun that can hurt is small: the game checks a cylinder with a radius of 20 units, probably the cork.

## The key

Each soldier has a wind-up key on his back. It is a separate object, and it can be pulled off with the vacuum:

- only from behind,
- only while the key turns,
- and not during an attack.

Without his key a soldier wobbles about, and his heart shows. In our test that lasted for 236 frames, about 8 seconds. Each soldier has 100 HP. The vacuum has to
point at him within [40 degrees](Vacuum-and-Damage.md).

**A plan that follows from the numbers:** keep running, and don't stop in front of a gun. The key can't be pulled off from the front, so get behind
one soldier after he has shot. Then he needs a moment to lower his gun.

## What was tested

In an emulator, with the USA version. A small program of ours put Luigi in the room, woke the soldiers with the same switch that the three toys set, and filled up his
HP when it got low. In two runs he stood still, and in one he ran. We wrote down every movement of the soldiers and every loss of HP.
The plan above wasn't played. The key was tested earlier, with real knocks on the toys and the real vacuum:
see [when a portrait ghost shows its heart](Catching-Portrait-Ghosts.md).

**Where this comes from:** the classes `EnKarakuri` (soldier), `EnAtkKarakuri` (attack) and `EnZenmai` (key), `EnAtkKarakuri_HitCylinder` (`8020C900`)
and the settings files `enatkkarakuri.prm`, `enatkkarakuri2.prm` and `enatkkarakuri3.prm`. [Karakuri and zenmai](Japanese-Names.md) are Japanese for a mechanical doll and a
clockwork spring.
