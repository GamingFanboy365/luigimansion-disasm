# Hallways

The mansion's hallways and stairs have [room numbers](Rooms.md) but no names in the game, so these pages call them "hallway 6" or
"corridor 6". This is the list: where each one leads, and what can wait in it.

| Number | Floor | Leads to | Normal | Blackout |
|---|---|---|---|---|
| 6 | 1F | Fortune-teller's Room, Foyer, Laundry Room, hallway 53, hallway 65 | 3 Ceiling Surprises (33 % each), fake door | Ceiling Surprise (50 %), Purple Bomber (50 %), Purple Bomber, 2 fake doors |
| 7 | 1F | Bathroom, Courtyard, hallway 18 | Bowling Ghost (33 %) | Bowling Ghost (50 %), fake door |
| 18 | 1F | Billiards Room, Conservatory, Washroom, hallway 7, hallway 19, hallway 53 | Ceiling Surprise (33 %) | Ceiling Surprise, Purple Bomber |
| 53 | 1F | Ball Room, Dining Room, hallway 6, hallway 18 | Bowling Ghost (33 %), Purple Bomber (33 %) | Bowling Ghost (50 %), 2 Purple Bombers, 2 fake doors |
| 19 | 1F to 2F | Rec Room, Tea Room, hallway 18, hallway 43 | - | - |
| 26 | 2F | Astral Hall, hallway 43, hallway 64 | - | Purple Bomber (50 %), fake door |
| 29 | 2F | Master Bedroom, Nursery, Study, The Twins' Room, hallway 30 | 2 fake doors | Ceiling Surprise (50 %), 2 Purple Bombers (50 % each), 2 fake doors |
| 30 | 2F | Foyer, Parlor, hallway 29 | - | - |
| 31 | 2F | Sitting Room, hallway 32, hallway 64 | - | - |
| 37 | 2F | Master Bedroom, Wardrobe Room | - | 2 Gold Ghosts |
| 43 | 2F | Washroom, hallway 19, hallway 26, hallway 44 | Bowling Ghost (33 %), 2 Ceiling Surprises (33 % each), Purple Bomber (33 %) | Bowling Ghost (50 %), 2 Purple Bombers (50 % each) |
| 44 | 2F | Bathroom, Nana's Room, hallway 43 | - | Purple Bomber (50 %) |
| 64 | 2F | hallway 26, hallway 31 | 2 Bowling Ghosts (33 % each) | Bowling Ghost (50 %), Ceiling Surprise (50 %), Purple Bomber (50 %), fake door |
| 32 | 2F to 3F | hallway 15, hallway 31 | - | - |
| 15 | 3F | Safari Room, hallway 32 | fake door | fake door |
| 49 | 3F | Armory, Telephone Room, hallway 54 | - | Bowling Ghost |
| 51 | 3F | Safari Room, hallway 58 | fake door | fake door |
| 54 | 3F | Balcony, hallway 49 | Bowling Ghost (33 %), 2 fake doors | 2 Ceiling Surprises ([they never come](Ghosts-on-the-Ceiling.md#two-that-never-come)), 2 fake doors |
| 58 | 3F | Balcony, The Artist's Studio, hallway 51 | fake door | Bowling Ghost, fake door |
| 65 | 1F to basement | Breaker Room, Cellar, hallway 6 | - | - |
| 62 | basement | Cellar, Cold Storage, hallway 71 | Ceiling Surprise (33 %), Purple Bomber (33 %) | - |
| 68 | basement | Secret Altar, hallway 71 | - | - |
| 71 | basement | Pipe Room, hallway 62, hallway 68 | - | - |

Room 60 has no name either, but it is an open-air room and not a hallway.

Ghosts with a percentage are there only with that chance. The others are always there. Mice and bats come on top of this; they have
[their own page](Mice-Bats-and-Flying-Things.md).

A few things stand out:

- **The stairs** are hallway 65 (first floor to basement), 19 (first to second floor) and 32 (second to third floor). The Foyer has its
  own stairs.
- **Hallways 49 and 58 are the only ones with a Bowling Ghost for certain,** and only in the blackout.
- **The [fake doors](Fake-Doors.md)** are the only things in this table that light does not keep away.

## When the game rolls the dice

The chance is rolled when the hallway is loaded, not each time Luigi steps into it. The game keeps the rooms around him loaded
([what exists when](What-Exists-When.md)). Stepping into the room next door and back changes nothing: the same ghosts are there
again, or still missing. After a longer way, the game rolls again.

If the hallway is lit at that moment, the ghosts are left out altogether. Fake doors are the exception.

## What was tested

In an emulator, with the USA version, during the blackout. Our program sent Luigi into the six places of the Bowling Ghost again and
again.

| Hallway | Table says | There / entries |
|---|---|---|
| 53 | 50 % | 32 of 75 |
| 7 | 50 % | 56 of 90 |
| 64 | 50 % | 42 of 75 |
| 43 | 50 % | 73 of 144 |
| 58 | always | 64 of 64 |
| 49 | always | 64 of 64 |

- The four hallways together gave 53 %.
- With a stop close by instead of far away, the four stayed empty 175 times in a row. That is how we noticed that the roll belongs to the
  loading.
- The Purple Bombers and Ceiling Surprises were counted too. The numbers are on [their page](Ghosts-on-the-Ceiling.md#what-was-tested).
- We asked the game which room each place belongs to, because the table's own
  room number is wrong for two of the fake doors.

**Where this comes from:** the list of doors at `0x80302F80`; `enemyinfo` and `teidenenemyinfo` in `Map/map2.szp`;
`EnManager_AddCharacterEntry` (`0x800E4A80`, with the light and `appear_percent`) and
`JmpMessageSender_UpdateTablePlacements` (`0x800EB634`), which adds and removes the ghosts as rooms are loaded.
