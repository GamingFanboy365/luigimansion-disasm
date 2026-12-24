# The talking pictures

Five [pictures](Pictures-on-the-Walls.md) hang in the Parlor. When Luigi has put out all six [candles](Candles.md) there, they start to talk.

## What they say

| | Who | What about |
|---|---|---|
| 1 | the picture in front | "WHO put out my candles?!" |
| 2 | first picture | dark rooms are dangerous |
| 3 | second picture | THEY love the dark |
| 4 | third picture | now Luigi is in for it |
| 5 | fourth picture | a "little Red-Cap" was here before him |
| 6 | a murmur of ghosts | may he wander lost in the dark |
| 7 | the picture in front | is he afraid of the dark? |
| 8 | the picture in front | "Here THEY are now!" |

The screen does not say who is speaking. The speakers come from staff notes in the script.

THEY are three Gold Ghosts, who come one after another. When the last one is gone, the room [lights up](Lighting-Rooms.md).

## They all rock together

The pictures swing from side to side, by about 3 degrees, and rattle.

- **All five move alike**, no matter whose line it is.
- **They only move while letters are being typed.** As soon as a line is complete, they hang still. That makes eight short bursts, each less than
  a second long.

Three more pictures, in the Ballroom, the Billiards Room and the Mirror Room, have the same code. No scene there makes use of it.

## Slips in the script

- A staff note says the scene starts when all candles are *lit*. In the game it starts when all are out, and the first line says so too.
- The script asks for a ninth line, but the command is misspelled. There are only eight lines anyway.

## What was tested

In an emulator, with the USA version. For this page our program started the scene itself and read the angle of all five pictures. The
scene took 32 seconds, and a Gold Ghost was there afterwards. Putting out the candles for real was tested for the [candles](Candles.md) page.

**Where this comes from:** `event61`, `Furniture_UpdateRockWhileFlag5E` (`0x80034B6C`), `MsgPrintingFlag` (`0x804D8600`), and the rows with `move` 14
in `furnitureinfo` in `Map/map2.szp`.
