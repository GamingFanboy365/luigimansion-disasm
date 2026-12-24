# The Foyer

The entrance hall is the first room of the mansion, and the one Luigi keeps coming back to. It is two floors high, with stairs on both sides.

## Everything leads here

| How | When |
|---|---|
| from [the Lab](The-Lab.md) | Luigi starts here each time the mansion is loaded |
| through a [mirror](Mirrors.md) | he searches one with the Game Boy Horror |
| blown away by the Boos | he has not caught enough of them at one of the [Boo gates](The-Boo-Gates.md) |

## What stands here

| Thing | What it does | What Luigi says |
|---|---|---|
| [Chandelier](What-Falls-and-Breaks.md) (`syan`) | early in the game it can fall when he walks under it: 10 HP | "Simply delightful..." |
| Small lamp (`syan02`) | may drop something when it [swings](Things-That-Spin-and-Swing.md) | "This certainly adds to the atmosphere of the place..." |
| Sideboard with a lamp on it (`chest`) | always empty | "I could just gaze at one of these for hours..." |
| Mirror | under a [cloth](Tablecloths-and-Sheets.md). Pull it off, and it works like any other | "Looks ordinary... A little TOO ordinary." |
| 2 candle stands (`rou02_1`) | nothing | "Looks pretty normal to me..." |
| [Toad](Toad-and-Saving.md) | saves the game | he likes the red polka dots |
| The big double door | locked until Luigi has the [key](Keys-and-Doors.md) from the Nursery | "Ugggh! I don't think this door is going to open...", and later only that it looks [ordinary](Searching-Things.md) |

- **The small lamp is the only thing worth a pull.** It gives money half the time, else a small heart, a mushroom or nothing. It swings up to 24 degrees, far more than it needs.
- **Two [cobwebs](Cobwebs.md)** hang here, one by the sideboard and one high up on the right.
- **Twelve candles** burn in groups of three. Six of them go out in [the scene with the first key](The-First-Key.md).

## The light

No ghost has to be caught here. The room lights up when Luigi has cheered up [Toad](Toad-and-Saving.md), and Toad can save the game from then on.

There are no ordinary ghosts either, not even in the [blackout](Areas-and-Blackout.md), but then Toad is gone too. The orange mist with the key only plays its part in the scene and can't be caught.

No [Boo](How-Boos-Hide.md) can hide in the Foyer, because none of its furniture is marked as a hiding place.

## The doors

- **The big double door** (door 3) is below the small lamp and leads to hallway 6.
- **Upstairs**, the game counts the landing as [hallway 30](Hallways.md). It has the double door to the Parlor (door 34), which the first key opens, and a door to hallway 29 (door 33), whose
  key comes from the Wardrobe Room.

Both double doors open the other way on their [far left side](Push-or-Pull.md).

## What was tested

Most of this was tested in an emulator with the USA version, on the pages it links to. New here are the small lamp, which our program let Luigi pull on from four places, and the list of
things and words, which is read from the game's tables.

**Where this comes from:** the rows of room 2 in `furnitureinfo` (99 to 101, 207, 208, 270, 295 and 296), `characterinfo`, `observerinfo` (39 and 41), `objinfo` (fires 45 to 56, cobwebs 154
and 155) and `itemappeartable` (2 and 11) in map 2, and the lines of `event77`. Rows are counted from 0.
