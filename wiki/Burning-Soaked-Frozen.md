# Burning, soaked, frozen

Fire, water and ice hurt Luigi in three different ways. One lets him run, one roots him to the spot, and one keeps
hurting until he breaks free. This page is about what they do to him. How he uses them himself is on
[Fire, water and ice](Fire-Water-and-Ice.md).

## The three compared

| | Fire | Water | Ice |
|---|---|---|---|
| What happens | he burns | he is soaked | he is frozen solid |
| Can he run? | **yes, at half speed** | no | no |
| How long it lasts | 1.6 seconds | 1.3 seconds | up to 2.7 seconds |
| Extra damage | none | none | **1 HP every third of a second** |
| Until you control him again | 3.5 seconds | 3.1 seconds | up to 4.4 seconds |

The last row includes putting out the flames, shaking off the water or the cold, and taking the vacuum out again.
After that he is safe for 4 more seconds, as after [most hits](When-Luigi-Is-Hit.md). While he burns, drips or is
frozen, a second hit of this kind does nothing either.

## Break the ice

**Move the stick back and forth.** Every new direction loosens the ice, and five are enough.

| What you do | Free after | HP lost in a hit of 10 |
|---|---|---|
| stick from side to side | 1.1 seconds | 13 |
| stick in a circle | 1.3 seconds | 14 |
| press A again and again | 2.7 seconds | 18 |
| hold the stick, or do nothing | 2.7 seconds | 18 |

The A button does not help. If you do nothing, the ice waits one second and then melts by itself.

## What does it

| Source | Element | HP |
|---|---|---|
| Fire spirit | fire | 20 |
| Water spirit, ice spirit | water, ice | 10 |
| Burning [door](Keys-and-Doors.md) | fire | 10 |
| Bowser's breath | fire | 10 |
| Bowser's [loose head](Boss-Fights.md) | ice | 10 |
| Mr. Luggs' [fireballs](Dinner-with-Mr-Luggs.md) | fire | 10 |
| [Sir Weston's ice](Sir-Westons-Ice.md) | ice | 5 |
| [Bombs](Items-and-Hazards.md#bombs) | fire | 5 or 10 |

For ice, the drain comes on top.

## What was tested

In an emulator, with the USA version. Our program gave Luigi a hit of 10 HP of each element in the Foyer and noted his
HP and movements in every frame: standing still, running, and hit again after two seconds. The ice was also tried with each
kind of input in the table. The list of sources is read from the code and the settings.

**Where this comes from:** message `0x2A` of `Player_HandleMessage` (`0x800AEEA8`), `Player_UpdateHpDrainStatus`,
`Player_BurnCycles` (2), `Player_BurnSpeedScale` (0.5), `Player_DrainFrames` (5), `Player_DrainIdleFrames` (30);
`mHitDamage` in `elfire.prm`, `elwater.prm`, `elice.prm` and `eldoor01.prm`.
