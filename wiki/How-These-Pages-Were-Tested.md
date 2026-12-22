# How these pages were tested

Most of what the wiki says is read from the game's code and data. The parts that are easy to
get wrong were also tried in the running game. This page explains how, and what the
tests cannot show.

## Reading first

- **The code** is taken apart in this repository. It says what the rules are: how much HP a
  hit costs, or what must be true before a door opens.
- **The tables on the disc** say where things are: ghosts, chests, keys, triggers.
- **The event scripts** say what happens in a scene, step by step.

## Then running the game

The unchanged game runs in an emulator, without a picture on a screen. A small program
does three things:

1. **It plays.** It pushes the sticks and presses the buttons.
2. **It watches.** It reads the game's memory: Luigi's position and HP, which ghosts exist,
   which lights are on, which doors are locked.
3. **It takes short cuts.** It can put Luigi in any room, give him a key or a medal, switch
   on a story flag, refill his HP, or remove a ghost. For a few cut features it also changed
   a setting in memory.

Several copies run side by side, each with its own save. That way a sweep through 40 rooms
takes minutes.

## Three kinds of statement

| Kind | How sure |
|---|---|
| Played with sticks and buttons from start to end | surest, for example the [Observatory](Marios-Lost-Things.md) after Luigi was put in the room |
| Tried with short cuts | the rule works as described, but the way there was skipped |
| Only read | what the code says. Something else in the game could still get in the way |

Pages with tests have a section or a note on what was tested, and which short cuts were used.

## What the tests cannot show

- **There is no full playthrough.** Nobody has played from the first door to King Boo for
  this wiki.
- **Looks and sounds are hardly checked.** The program sees numbers, not the picture.
- **Short cuts can hide things.** A ghost removed directly does not behave like one that was
  caught, and a room reached by a jump may not load like one that was walked into.
- **Mostly one version.** The tests used the USA version. For Japan the code and tables were
  compared instead, see [release versions](Release-Versions.md). The European version was
  not studied.

## Mistakes the tests found

- The disc's table lists two Gold Ghosts for the Kitchen in the
  [blackout](Blackout-Ghosts.md). Only one can appear, because the other is placed above the
  ceiling.
- The guess from the table was that the Wardrobe Room starts with one Gold Ghost. In the
  game, two come one after the other ([lighting](Lighting-Rooms.md)).
- We had written that the path to Mario's star becomes solid at the end. It is solid all
  along, and a railing keeps Luigi off it ([Mario's lost things](Marios-Lost-Things.md)).
