# The title screen

What happens before the game starts, and a small joke most players will have missed.

## The logo blinks

The letters of the logo have eyes. In the USA version **the dot on the second "i" of "Luigi's" blinks**: twice in a row, each time
for a sixth of a second, and then again every 11 seconds. It is a picture of 16 by 16 pixels with closed eyes, laid over the dot.

In the Japanese version **two** letters blink:

| | Every | Where |
|---|---|---|
| Both versions | 11 seconds | the dot on the second "i" of "Luigi" |
| Japan only | 14 seconds | the first "a" of "Mansion" |

The USA version still has the second blink. It runs all the time, but it is fully transparent and does not sit on any letter of the
new logo. It seems to have been switched off when the logo was redrawn.

## From black to "PRESS START!"

| After | What you see |
|---|---|
| 0 seconds | the mansion fades in, over 8.5 seconds |
| 8.5 seconds | the logo fades in, over 2 seconds |
| 10.5 seconds | "PRESS START!" fades in very slowly, over another 8.5 seconds, then out and in again as long as you wait |

Start and A both work, and both work from the first moment. Pressing one early skips the fades and shows the whole screen; the
game remembers the press and goes on by itself two seconds later. There is no need to press twice.

**After 60 seconds without a press** the opening scene plays, the same one as at the start of a new game. After it the title screen comes
back and the minute starts again. The 60 seconds include the fades.

## Progressive scan

With component cables the game looks at the B button while it starts. If B is held, or if the console was already set to progressive
scan, the title screen asks which picture mode to use.

## Options

The options menu on [the file screen](The-File-Screen.md) has these rows:

- vibration, on or off (see [rumble](Rumble.md));
- sound: mono, stereo or surround;
- the [controller settings](Controls.md);
- brightness, with ghosts that should just disappear when the television is set correctly;
- in the USA version, a film with scenes from *Pikmin*. It is the only film file on the disc.

## What was tested

In an emulator, with the USA version, from the start of the program and without touching the controller.

- The fades, the 60 seconds, the opening scene and the return to the title screen happened as described.
- The first blink came 619 frames after the title screen started, for 5 frames, and again 25 frames later. The next pair followed 330
  frames after the first. The invisible second one ran every 430 frames.
- The Japanese title screen, the early press and progressive scan are read from the code and the files only.

**Where this comes from:** `SceneTitle_Init` (`0x8000ECB8`), `SceneTitle_Update` (`0x8000EDEC`), `TitleScreen_Run` (`0x8003A6FC`),
`Progressive_CheckAtBoot`, `SceneOpening_Init`, and the layout `testtitl.blo` in the archive `res_titl.szp`, which is stored inside the
program itself.
