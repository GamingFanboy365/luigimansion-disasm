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
- **A row of faces.** Portrait icons of Luigi, a Boo, Bowser, Mario, Toad and others on
  coloured, see-through panels across the top of the screen.

Their switches are never set in the retail game. With a small patch of our own in an
emulator, three of them still work: the counters appear at the top left, orange boxes cover
the lamp, the curtains and the door in the Foyer, and the faces show up. We did not try the
rails.

The counters have Japanese labels: ホコリ (dust), れいき (spirit energy), みず (water) and
ハート (hearts). Below them, the game would list what the vacuum holds by internal name.

## Switches for testing

Each of these is read by the code and never set:

- **Bowser breathes fire** at every chance, whatever he was about to do.
- **A minigame opens every gate** instead of the few it picked.
- **The light that casts the [shadows](Shadows.md)** can be turned with the controller. Setting the
  switch in the emulator showed nothing, so this one is not certain.

## A test script

`event26` is a copy of the script for [the Lab](The-Lab.md), marked "for debugging". It
switches on the story flags by itself, so that every part of the menu can be tried.

**Details:** the "Debug features" and "Dead debug output" sections of
[unused.md](../docs/unused.md).
