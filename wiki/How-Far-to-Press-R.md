# How far to press R

The R button on the GameCube controller is a trigger, and the vacuum notices how far down it is. The harder you press, the **farther** it reaches.

## The reach

| R pressed | Reach |
|---|---|
| just touched | 200 units |
| a quarter | 350 |
| half way | 500 |
| three quarters | 650 |
| all the way | 800 |

So all the way down reaches four times as far as a light touch.

The strength does not jump. Every frame it moves a fifth of the way to the new value, so after half a second it is as good as there.

## What it does to money

We laid single coins in front of the nozzle and gave the vacuum 110 frames, not quite four seconds:

| R pressed | Coin at 150 units | 230 units | 300 units |
|---|---|---|---|
| a tenth | 54 frames | 105 frames | not picked up |
| four tenths | 39 | 47 | 60 frames |
| six tenths | 38 | 43 | 52 |
| nine tenths | 37 | 41 | 46 |

Coins 380 units away and more were at best dragged a little in this time, however hard we pressed.

## What it does not do

**A ghost on the vacuum does not care.** Once it is caught, only [the direction of the stick](Vacuum-and-Damage.md#pulling-the-right-way) counts.
Training ghosts were in after about 95 to 105 frames, whether R was pressed a tenth, half or nine tenths of the way.

With an [element](The-Element-Meter.md) the trigger matters more: the harder you press, the faster the tank runs empty.

## The Professor used to explain it

In the finished game nobody tells you this. In the first Japanese draft of the training, the Professor does:
"How far you press R changes how hard it sucks." See [the Professor's first lesson](The-First-Lesson.md).

## What was tested

In an emulator, with the USA version. We held R at different depths and read the strength and the reach from the running game. Our trigger only
got to 88 percent, where the reach was 729 units; the values in the first table follow from the ones we measured, which lie on a straight line
exactly. The coins were made with the game's own routine, one at each spot. The ghosts: 7, 6 and 3 catches at the three depths.

**Where this comes from:** `Player_UpdateVacuum` (`0x800B3BAC`), which passes on the trigger; `PlayerVac_Update` (`0x80084550`) for the fifth;
`KtKiryuu_LerpParams` (`0x8008AF18`) for the reach. The function names are ours.
