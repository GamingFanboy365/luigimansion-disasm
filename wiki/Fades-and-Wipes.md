# Fades and wipes

When the game jumps from one place to another, it first covers the screen, changes the scene behind the cover, and then uncovers it again. The
program can do this in seven ways. You only ever see one of them, in two colours.

## What you see

It is a plain fade. A coloured sheet lies over the picture and gets denser until nothing shows through.

| Kind | Fade | Used by |
|---|---|---|
| 2 | to **black** | the start value of every scene; Madame Clairvoya's first visit (`event09`), the lift up to the Roof (`event30`) and down (`event40`), the way to Bogmire (`event65`) |
| 3 | to **white** | the way back from a boss (`event67`, `event90`), the release of the Boos (`event69`), the Boo who turns around before Boolossus (`event71`) |
| 1 | in the last colour used | `event01`, `event43`, `event85` |

The way to the last fight (`event74`) asks for both, black first and white later.

- **Half a second is normal.** An event can ask for another time. Madame Clairvoya's scene takes one second, and the slowest, in `event01` and
  `event43`, take 2.1 seconds.
- **It covers everything,** the heart and the small Game Boy Horror included.
- **No menu meanwhile.** While a fade is running, the game doesn't let you open the menus.

## Four that nobody can see

Four more kinds are complete, but the function that starts a fade turns every number above 3 into the plain fade.

| Kind | What it does |
|---|---|
| 4 | **A curtain.** A black edge moves in from the left until all is covered, and then leaves to the right. |
| 5 | **A zoom.** The picture fades to black while faint, growing copies of it lie on top. |
| 6 | **A picture.** One picture fills the screen at once and then fades away. |
| 7 | **Switching off.** The last picture shrinks to the middle of the screen, a bit like an old television. Then the new scene fades in from black. |

Kind 6 is missing its picture: no part of the program ever gives it one. In our test it showed a big white star, but that is only the texture
the game had used last.

## What was tested

In an emulator, with the USA version. A small program of ours started a normal fade of 30 ticks (half a second) in the Billiards Room and then
changed its number to 4, 5, 6 or 7. All four ran to the end. The times and events are read from the code and the scripts.

**Where this comes from:** `ScreenWipe_StartOut` (`800395BC`), `ScreenWipe_StartIn` (`80039628`), `ScreenWipe_Update` (`80039770`),
`ScreenWipe_Draw` (`80039C74`), `Wipe_Draw` (`800081A8`), `Game_SceneLoop` (`8000B7F4`), `Game_RunScene`, and the commands `WIPEKIND`,
`WIPETIME` and `WARPMOVE` in the [event scripts](../docs/event_scripts.md).
