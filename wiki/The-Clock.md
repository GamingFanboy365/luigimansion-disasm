# The clock

How the game measures time, a mansion clock that runs ten times too fast, and what happens when the console cannot keep up.

## Everything is counted in pictures

Luigi's Mansion does not look at the time while you play. It counts the pictures it has drawn. In the mansion that is 30 a second, so
"4 seconds of safety after a hit" really means 120 pictures.

| Where | Pictures per second |
|---|---|
| the mansion, the boss arenas, the opening and the films | 30 |
| title screen, file screen, staff roll, ending | 60 |
| [pause menu](The-Pause-Menu.md), map, lists, saving | 60 while they are open |

That is why the menus look smoother than the game.

## When it gets too much

If a picture is not ready in time, the game **does not skip anything**. It waits until the picture is done and goes on from there.

- **Everything gets slower together:** Luigi, the ghosts, falling coins and every countdown. Nobody gains an advantage.
- **Nothing is caught up later.** A coin that lies there for 16 seconds lies there a little longer.
- **The music should keep its speed.** Sound is made by a part of the program that runs by itself.

## What stops everything

| What happens | The mansion |
|---|---|
| pause menu, map, lists | stands still |
| a disc error ("Please close the Disc Cover.") | stands still until it is solved |
| the screen changes to another part of the game | stands still |
| the scan view of the Game Boy Horror | goes on |

## The mansion's own clock

Behind the scenes there is a second clock, with hours and minutes. It starts at 0:00 each time the mansion is loaded.

- **It runs ten times as fast as a real one.** Ten minutes pass in the mansion for every real minute.
- **It never gets past 6 in the morning.** After 36 real minutes it would be 6:00, and it jumps back to midnight.
- **It only runs while you play** or look through the scan view. Ten scenes stop it on purpose, and it is started again later.
- **It is not saved.** After loading a game, it is midnight again. Coming back from a boss arena should do the same.

| Real time | Mansion clock |
|---|---|
| 6 seconds | 1 minute |
| 6 minutes | 1 hour |
| 36 minutes | from midnight to 6 AM |

**It does nothing.** [Scenes could wait for a certain time](What-Starts-a-Scene.md#never-used-scenes-by-the-clock), but none does.

## The clock nobody sees

The game can even show this clock. The picture files are on the disc and are loaded every time: the letters **AM**, a colon, and a
frame made of 16 pieces. One piece lights up after the other, so a light runs around the time.

It would only appear when the screen display is in "mode 1". The program knows modes 3 and 4 and never sets 1. So the clock is loaded and
kept up to date in every game, and never drawn.

One more trace is left. The three [telephones](The-Telephones.md) carry a note with a kind of condition that means "between this time and that time".
The telephones ignore it. It may be that they were once meant to ring at a certain hour, but that is only a guess.

## What was tested

In an emulator:

- 180 pictures of play moved the mansion clock on by exactly 1 minute.
- We set it to just before 6:00. It jumped to 0:00.
- It stood still in the pause menu, and ran on in the scan view.
- The mansion runs at 30 pictures per second and the pause menu at 60.
- We set the display to mode 1. The clock went on counting, but we never saw it on the screen: the picture of the Game Boy Horror covered its place.

The rest is read from the code. We looked at the pictures of the hidden clock with our own tools. That the music keeps its speed, and that all things slow down evenly, is our reading of the program,
not something we have seen.

**Where this comes from:** `Game_RunScene` (`0x8000B610`), `Video_RetraceCallback` (`0x800075A0`), `Video_EndFrame` (`0x80007910`),
`Video_SetFrameInterval` (`0x80007E60`), `AudioThread_Main` (`0x8019CC40`), `PlayTime_Update` (`0x800626CC`), `PlayTime_Reset` (`0x800626B0`),
`HudTimer_Update` (`0x8004463C`), `HudTimer_Draw` (`0x80044C4C`), `SaEnCheckTime_ExecState` (`0x8014FEFC`), the script commands `TIMESTOP` and `TIMEACTIVE`, the pictures in
`kawano/newtime` and the table `teidenobserverinfo` of map 2. The function names are ours.

See also: [the pause menu](The-Pause-Menu.md), [chance and luck](Chance-and-Luck.md), [unused content](Unused-Content.md).
