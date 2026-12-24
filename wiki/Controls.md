# Controls

The game has two control settings, Standard and Sidestep. You can switch between them in [the pause menu](The-Pause-Menu.md) and in [the options](The-Options-Menu.md). In the program there are three.

## What the setting changes

It changes one thing only: whether Luigi turns to where he walks.

| | Standard | Sidestep |
|---|---|---|
| Main stick, vacuum off | walks, and turns to face that way | walks, but goes on facing the same way |
| Main stick, vacuum on | walks, goes on facing the same way | the same |
| C-stick left or right, vacuum off | turns him, 160 degrees a second | turns him, **316 degrees a second** |
| C-stick left or right, vacuum on | turns him, 160 degrees a second | the same |

So with the vacuum on, the two settings are the same. With the vacuum off, Sidestep turns Luigi twice as fast with the C-stick: a full
circle takes a bit more than a second instead of more than two.

Pushing the C-stick harder does not help. Half way to the side turned him as fast as all the way.

## The third setting

The program calls the settings 1 (Standard) and 2 (Sidestep). There is also a **0**. It is Standard with the two sticks swapped: the
C-stick walks and the main stick aims.

In [the first draft of the training](The-First-Lesson.md) the Professor describes what looks like these controls: the main stick aims the light, the C-stick pulls.

It still works, but you can't choose it. The controller screen and the pause menu only know 1 and 2, and the saved
options turn into 1 or 2 as well.

## With a ghost on the vacuum, both sticks pull

As long as a ghost hangs on the vacuum, the game **adds the two sticks together**. So you can pull with the main stick, with the C-stick or with
both, and it makes no difference to the ghost. This is true in every setting. Together they are not stronger than one stick pushed all the way.

It means that the third setting plays the same as the others during a catch. Only walking and aiming are swapped.

## What was tested

In an emulator, with the USA version. Our program sent Luigi the game's own message for changing the setting and then pushed the sticks.
We tried all three settings, both sticks, left and right, with the vacuum on and off, and read where he stood and where he faced. The
turning speed was read in every frame for 44 frames.

For the catches we played the first round of the [Training Room](Training-Room.md) with the real flashlight and vacuum, nine times: with the main stick in all three settings,
with the C-stick in all three, and once with both. Every time at least five ghosts were caught. A catch mostly took 105 to 120 frames, whichever stick we used.

The tables behind the settings and the two menus are the same in the Japanese version.

**Where this comes from:** `PlayerInput_FillDefaultConfig` (`0x80081098`), which sets up the three layouts; `Player_UpdateInput` (`0x800B2084`)
and `Player_UpdateBodyRotation`, which read the difference between 1 and 2, and the first of them adds the sticks; `ControllerScreen_Run` (`0x80051380`),
`PauseMenu_Run` and `GameOptions_SendSettingToPlayer`, which send only 1 and 2.
