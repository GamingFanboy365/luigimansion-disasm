# Debug features

## The hidden crash screen

If the game crashes, it waits about three seconds and then listens to the
controller. Entering

**X, X, Y, Y, A, B, D-pad Down**

shows a crash report. The first line is the date and time the program was built.
A wrong button starts the sequence over, and entering it again hides the screen.

This works in the retail game. We checked it in an emulator by forcing a crash:
the code behind the sequence ran only when the buttons were entered.

## Overlays nobody can turn on

- **Luigi's counters.** A text display for what the vacuum holds: dust in
  milligrams, spirit energy in cubic centimetres, water in millilitres, and
  hearts.
- **Furniture boxes.** Draws the boxes the game uses for furniture.
- **Rails.** Draws the paths that ghosts and objects follow.

Their switches are never set in the retail game.

**Details:** the "Debug features" and "Dead debug output" sections of
[unused.md](../docs/unused.md).
