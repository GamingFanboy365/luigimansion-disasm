# Maps

The game has 14 maps, numbered 0 to 13. Almost everything happens in map 2, the
mansion. The game never loads four of the others.

| Map | What it is | Collision triangles |
|---|---|---|
| 0 | test house, **unused** | 746 |
| 1 | the Professor's [lab](The-Lab.md) | 292 |
| 2 | the mansion, 72 [rooms](Rooms.md) | 11,829 |
| 3 | Training Room | 766 |
| 4 | room of the Ghost Portrificationizer | 174 |
| 5 | Gallery hall, short, **unused** | 743 |
| 6 | [Gallery](Gallery.md) | 1,472 |
| 7 | Gallery hall, long, **unused** | 871 |
| 8 | Gallery hall, longest, **unused** | 792 |
| 9 | the roof, where Bowser is fought | 338 |
| 10 | the baby boss's giant room | 38 |
| 11 | the balcony of the boss Boo | 46 |
| 12 | the machine's room again, for the scene where Mario comes out | 174 |
| 13 | the shadow boss's arena | 168 |

Maps 4 and 12 are the same room: their collision files are identical.

Triangle counts are for the [invisible floors and walls](Floors-and-Walls.md). The
boss arenas are little more than a floor with a wall around it.

## Maps the game never loads

Maps 0, 5, 7 and 8 are complete, but no code and no script asks for them. When an
emulator is told to start a new game in one of them, it loads and Luigi can walk
around.

- **Map 0, the test house.** A small house with four rooms, stairs, rugs and
  tables. Its models date from February 2001, the oldest of the four. Near the
  start are a lone green-sleeved arm, a Boo and a burning fire, and the fire hurts.
- **Maps 5 and 7, stone halls.** They look like the real Gallery, one shorter and
  one longer. They may have been meant for a different number of portraits, but
  nothing on the disc says so.
- **Map 8, the wooden hall.** The longest one, with a wooden look and hanging
  lamps, and the Professor standing in it. It is older than the others in its
  technical details too.

**Where this comes from:** `MapData_DescTable` (`0x802FF218`), the `<WARP>` commands
of all 99 [event scripts](Events.md), and a test in an emulator with the USA
version. More in [unused.md](../docs/unused.md).
