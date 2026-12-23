# The Pipe Room: ice, a handle and a waterfall

The chest in the Pipe Room stands behind a waterfall. Three steps lead to it, and each one is a small check in the program.

## The steps

1. **Freeze the stream.** Spray it with ice from its edge. The [ice ghost](Fire-Water-and-Ice.md) lives in the barrel in the same room.
2. **Cross it and turn the handle** (`hundle`) in the far corner. One press of A is enough.
3. **The waterfall stops,** and the way to the [chest](Chests-and-Furniture.md) is free. The key in it opens the
   [Cold Storage](Keys-and-Doors.md).

## How much ice it takes

- The game counts every frame in which your ice touches the water. At **60** the stream starts to freeze.
- Each frame without a touch takes one off again. So short bursts with long breaks get you nowhere.
- Turning to ice takes another 60 frames, about one second. After that, you can walk on it.

In our tests it took between 59 and 71 frames when the aim was good. In other tries from nearly the same place the count rose to about 50 and
fell back again. If nothing happens after a few seconds, move or aim a little differently.

## Fire doesn't melt it

[Taps and other running water](Fire-Water-and-Ice.md#turning-a-source-off) thaw when you use fire on them. The stream doesn't: the game writes down that it is
frozen, and we found nothing in the program or the scripts that takes it back while you play. The same goes for the waterfall. You only have to do both once.

## The invisible walls

Neither the stream nor the waterfall holds Luigi back by itself. In front of each stands an [invisible wall](Floors-and-Walls.md), 450 units high:
twelve triangles along the bank, and four around the waterfall. The first wall is switched off when the ice is done, the second one when the
handle has been turned.

| | Japanese word | Script flag | Wall |
|---|---|---|---|
| Stream | `river` | 64 | group `0080` |
| Waterfall | `taki` (滝, たき, "waterfall") | 63 | group `0100` |

## What was tested

In an emulator, with the USA version. We placed Luigi at the edge of the stream, gave him the medals and an element, and used the trigger.

- **Without ice** he walked into the invisible wall and got no further.
- **Ice** froze the stream in four runs. Each time he then crossed it, turned the handle, and the waterfall's wall was gone. In a fifth run it
  began to freeze just before the test ended, and in the others the aim was not good enough.
- **Water and fire** were sprayed for 420 frames each. Neither counted even once.
- **Fire on the finished ice**, for 240 frames in two runs, changed nothing.

We did not open the chest in these runs. The numbers 60 and 60 are read from the code.

**Where this comes from:** `MdlDataRiver_UpdateElementHitRecolor` (`801786B0`), `GameFlag_SetFlag40AndMapCol` (`8003796C`),
`MdlDataCascade_Update` (`80178104`), `Furniture_UpdateOpenOnFlag3F` (`800370C8`), `GameWorld_InitMapColGroups`, the tables `objinfo` and
`furnitureinfo` in `Map/map2.szp`, and [format_mp.md](../docs/format_mp.md).
