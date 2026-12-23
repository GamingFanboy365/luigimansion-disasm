# Fireplaces and flames

Hold the vacuum against a fire, and it flares up. That works even before Luigi has the fire medal. This page is about the flames themselves. How to
get the fire ghost out of them is on [fire, water and ice](Fire-Water-and-Ice.md).

## Three kinds of flame

| Kind | Where | What the vacuum does |
|---|---|---|
| big fire | Mirror Room, Dining Room (2), Graveyard (2), Study, Cold Storage, place 60 | the fire grows, see below |
| small flame that can send a fire ghost | Butler's Room, Sitting Room, hallways 6, 31, 43 and 53 | it [becomes taller](#the-small-flames) while it is pulled |
| [candles](Candles.md) | 100 flames in 20 places | see their own page |

In the files the big fire is always called `danro_fire`, and its sparks `danro_hinoko`. 暖炉 (*danro*) means "fireplace", and 火の粉 (*hinoko*) means
"sparks". The same fireplace fire also burns on the torches, the gas burner and the burning bowl.

**There can only be two big fires at a time.** That is just enough: the Dining Room and the Graveyard have two each, and the others have one.

## How much a fire grows

While the vacuum pulls, the game works out how strongly it reaches the fire: from the distance, the direction of the nozzle, and the power of the vacuum. We
measured it in the Study:

| Luigi stands | Flames | Size of a flame | Sparks |
|---|---|---|---|
| vacuum off | 3.5 per frame | 0.6 | 2 per frame |
| 150 units away | 7.6 | 1.2 | 8.1 |
| 250 units away | 5.2 | 0.85 | 5.7 |
| 350 units away | 3.8 | 0.65 | 4.3 |

- **Pulling always gives at least twice the sparks,** however weakly it reaches the fire.
- **The nozzle's direction counts too,** not just the distance. On a second try from 150 units we got only a third of the pull, probably because the nozzle pointed
  elsewhere.
- **It ends at once.** Without the vacuum, the fire is back to normal.
- The crackling changes too: the game has a second sound for a fire that is being pulled strongly.

None of this uses up the fire, and it does Luigi no harm. What burns him is the fire ghost, see [burning, soaked, frozen](Burning-Soaked-Frozen.md).

## The small flames

These look like candles, but they are fires that can send out a fire ghost.

- **Pulled, the flame becomes a tall one.** It happens at once, and it goes back to normal as soon as the vacuum stops or points elsewhere.
- **Water puts it out.** 5 seconds later it lights itself again. Nothing keeps it out for longer.
- **Fire lights it again** without the wait.

The big fires can be put out in the same way, and they come back after the same time.

## What was tested

In an emulator, with the USA version: the big fires in the Study and the Dining Room, without the medal, at several distances. We put Luigi in front of the fire and
read the numbers from memory. The small flames in the Butler's Room and in hallway 53 were pulled, and then put out with water: both
were dark for 152 frames, the 5 seconds in the code. Water on a big fire, lighting a flame again with fire, the sound and the limit of two are read from the code.

**Where this comes from:** `PEFirepMgr_UpdateFires` (`8016D2E0`), `PEFirepMgr_Init` (`8016DAEC`), `khGenElFire_ExecSetupFire` (`8017D8B0`),
`khGenElFire_SwitchToHighCandleFlame` (`8017E160`), `khGenElFire_PlayFlameSe` (`8017E0DC`); `generatorinfo` and `objinfo` in `Map/map2.szp`.
