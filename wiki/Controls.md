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

## What was tested

In an emulator, with the USA version. Our program sent Luigi the game's own message for changing the setting and then pushed the sticks.
We tried all three settings, both sticks, left and right, with the vacuum on and off, and read where he stood and where he faced. The
turning speed was read in every frame for 44 frames.

The tables behind the settings and the two menus are the same in the Japanese version.

**Where this comes from:** `PlayerInput_FillDefaultConfig` (`0x80081098`), which sets up the three layouts; `Player_UpdateInput`
and `Player_UpdateBodyRotation`, which read the difference between 1 and 2; `ControllerScreen_Run` (`0x80051380`),
`PauseMenu_Run` and `GameOptions_SendSettingToPlayer`, which send only 1 and 2.
