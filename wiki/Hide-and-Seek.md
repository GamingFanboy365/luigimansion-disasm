# Hide-and-seek with the twins

Henry and Orville will only fight after a game of hide-and-seek. This page explains the
rules the game uses, and how to find them without guessing.

## How to find them

**Use the vacuum on the boxes.** There are five, and only the two with a twin inside shake when they
feel the suction. The other three do not move at all.

Fire, water and ice give them away in the same way, just as [Neville's diary](Books-and-Diaries.md) says. One hit is enough.

**The Game Boy Horror does not help.** No heart shows while the twins are hidden, and searching a box with a twin
brings no answer. The heart comes up only once a twin is out of his box.

## The game, step by step

1. **Say yes.** The twins ask Luigi to play. If he says no, they simply disappear for the moment.
2. **Leave the room.** They tell you to wait outside, and they mean it: the boxes are only put out
   while the room is out of sight.
3. **Come back.** Five boxes stand in the room. The twins have picked two of them at random.
4. **Open a box with a twin, then the other one.** Which twin pops out first does not
   depend on the box: it is always the same one.
5. **The fight starts.** The doors lock. About 3 seconds later the twins vanish, their boxes shut and open once
   more, and after 6 seconds they come out with [their toys](The-Twins-Toys.md), a car and a plane.

From here on it is a normal catch. Hold the vacuum on a toy for about 20 frames (0.7 seconds) without a break and
it comes loose. Its owner falls, and his [heart shows](Catching-Portrait-Ghosts.md) for about 2 seconds. Switch to the ghost
in that time. If he gets away, he gets his toy back and tries again.

## If you open an empty box

It does not matter whether you had already found one twin: the round is lost.

| Time after the mistake | What happens |
|---|---|
| 1 second | the boxes that are still closed begin to shake |
| 2.7 seconds | all of them open, and any twin still hidden pops out |
| 5.7 seconds | the twins vanish |

Then you have to leave the room again. When it is out of sight, everything is reset and the
twins choose two new boxes.

Leaving in the middle also starts the round again, even if you had already found one.

## Small print

The game keeps apart four cases: a right or a wrong box, as your first or as your second. Each has
its own flag, and event 49 uses them to choose what the twins say.

## What was tested

In an emulator, with the USA version. A small program of ours put Luigi in the room and in the corridor
outside and kept his health up. Everything else was done with the game's own controls: A to say yes and
to knock on the boxes, the vacuum for the toys and the ghosts.

- **Boxes:** all five appeared only after Luigi had been in the corridor, and the pair with the twins
  changed whenever the room was out of sight.
- **Vacuum:** we held the real vacuum next to each box. The two with a twin shook, the three empty ones stayed
  perfectly still.
- **The elements:** fire, water and ice were sprayed at the boxes with the L button. Ten of twelve boxes with a twin rattled, and none of eleven empty ones.
- **The Game Boy Horror:** in four games with all boxes closed, no heart showed in the scan view. Twelve searches aimed at the boxes, with and
  without a twin, got no answer from any box. In two more games, a heart showed on each twin as soon as his box was open.
- **Right boxes:** both twins came out, then the car and the plane, and the fight ran as described.
- **The fight, start to finish:** each toy was pulled off with the vacuum, and both twins were caught from
  100 HP down to 0. One took three pulls (67, 21 and 0 HP left), the other two (17 and 0), about 95 seconds in all.
  Then the boxes and toys disappeared.
- **Empty box**, opened directly by our program: all five boxes opened and both twins came out. After a trip to the corridor there was a
  new round with a new pair.

Only read from the code: the locked doors, leaving during the fight, and opening an empty box as the
second one.

**Where this comes from:** `AGeHideSeek_ExecSpawnBoxes` (`0x801129C0`), `AGeHideSeek_EnterHideTwinsInBoxes`
(`0x80112ABC`), `AGeHideSeek_ExecCheckOpenedBoxes` (`0x80112BFC`), `AGeHideSeek_ExecTwinsFightSequence`
(`0x80112DC8`), `AGeHideSeek_ExecWrongBoxSequence` (`0x80113000`), `EnThought_UpdateSinpakuShow` for the hearts, and events 24 and 49.
