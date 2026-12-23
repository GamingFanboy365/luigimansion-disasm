# The pause menu

START opens it: an old photo with a Boo peeking over the top, and four things to choose from.

| Where | What | How to choose |
|---|---|---|
| middle | Continue, Quit | Control Stick up and down, then A |
| left and right | Control Style: Standard, Sidestep | Control Stick left and right. It counts at once, without A |

B and START close it from both rows. What the two styles do is on [controls](Controls.md).

## Quit

The game asks "Do you want to quit?" and adds "You'll be back..." The photo is now surrounded by laughing ghosts. The pointer starts on **No**, and
B goes back as well. Yes leads to [the title screen](The-Title-Screen.md). It does **not save**, and it does not warn you about that.

## What stops, and what goes on

| Screen | Button | The mansion |
|---|---|---|
| Pause menu | START | stands still |
| [Map](Game-Boy-Horror.md#map) | Y | stands still |
| [Lists](The-Item-and-Ghost-Lists.md) | Z | stands still |
| [Scan view](Game-Boy-Horror.md#scan-view) | X | **goes on** |

So the map and the lists are just as safe as the pause menu. In the scan view, ghosts can still get to Luigi. The game's own clock also only runs
in play and in the scan view.

## When it opens

- Only one screen at a time. START does nothing in the map, in the lists or in the scan view.
- All four buttons also work with the vacuum running.
- START, the map and the lists are locked during a scene, such as the camera's flight through the Foyer when a game is loaded, and while the
  picture fades to another place.
- START works from the beginning. The other three need the Game Boy Horror.
- Nothing in the code looks at ghosts: a fight does not lock the menus.

## What was tested

In an emulator, with the USA version, in the Foyer. We tried every button in every screen, went through both rows and the question, and followed Yes
to the title screen. The test save was from before Luigi gets the Game Boy Horror, so our program gave it to him.

Only read from the code: the clock, the lock on the map and the lists during scenes, and that a fight does not matter.

**Where this comes from:** `PauseMenu_Run` (`0x80038744`), `MainGame_UpdatePause` (`0x8000C784`), `SceneMainGame_Update` (`0x8000BA4C`), `MainGame_CanOpenMenu` (`0x8000C8D8`),
`MainGame_TryOpenMap` (`0x8000C3C0`) and `MainGame_TryOpenList` (`0x8000C90C`).
