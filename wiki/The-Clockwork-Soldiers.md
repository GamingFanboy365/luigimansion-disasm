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

- only while the key turns,
- and only if the vacuum reaches it. Suck for about a second.

**Behind him is a good place, but not the only one.** In our fights the key came off 57 times: 48 times from behind, 8 times from the front and once from the side.
These numbers aren't a fair race, because our program put Luigi behind them most of the time. But they show that the front works too.

Without his key a soldier wobbles about, and his heart shows. In one test that lasted for 236 frames, about 8 seconds. **You don't need the flashlight then:**
if the vacuum is still running, it grabs him at once.

If he gets away, he disappears, comes back at his starting place and has a new key. He keeps the HP he has lost, so it is worth trying again.

## A whole fight

Each soldier has 100 HP, and the vacuum has to point within [40 degrees](Vacuum-and-Damage.md#pulling-the-right-way) of the right direction. We caught all three in one fight:

| Soldier | Pulls | Caught after |
|---|---|---|
| first | 4 | 1 minute 56 seconds |
| second | 3 | 3 minutes 36 seconds |
| third | 1 | 4 minutes 31 seconds |

- **The others are the real problem.** A shot from another soldier ends the pull. That is why the first one took four pulls.
- **The last one is easy.** Nobody was left to disturb us, and he went from 96 HP to 0 in a single pull of 31 seconds.
- **It costs HP.** Luigi was hit about a dozen times and lost 122 HP. That is more than he has, so our program had to fill him up. A player who dodges better will lose less.

Two more fights of the same length ended with one and two soldiers caught.

**The prize is the lift.** Once all three are gone, its door opens and Luigi can [ride up to the Roof](The-Lift-and-the-Chimney.md).

## What was tested

In an emulator, with the USA version. A small program of ours put Luigi in the room, woke the soldiers with the same switch that the three toys set, and filled up his
HP when it got low. In two runs he stood still, and in one he ran. We wrote down every movement of the soldiers and every loss of HP.

For the whole fights, our program also placed Luigi near a soldier, turned him and put him back, very often, when he got too close to the walls. The vacuum and
the pulling were real. The key was also tested with real knocks on the toys: see [when a portrait ghost shows its heart](Catching-Portrait-Ghosts.md).

**Where this comes from:** the classes `EnKarakuri` (soldier), `EnAtkKarakuri` (attack) and `EnZenmai` (key), `EnAtkKarakuri_HitCylinder` (`8020C900`)
and the settings files `enatkkarakuri.prm`, `enatkkarakuri2.prm` and `enatkkarakuri3.prm`. [Karakuri and zenmai](Japanese-Names.md) are Japanese for a mechanical doll and a
clockwork spring.
