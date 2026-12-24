# How big the rooms are

For the game, a room is a simple box. When it wants to know where Luigi is, it looks which box he is in. These boxes give the size of every room.

## Units

Sizes are in the game's own units. Luigi's top speed makes them easier to picture: he runs **about 540 units a second**. A hallway
is about 500 wide, so he crosses it in one second.

- **Every floor indoors is 550 high,** from the basement to the third.
- **The Foyer is two floors high.** So are hallway 37 and the stairways 19, 32 and 65.
- **The boxes are a little bigger than the rooms.** They reach about 50 units into the walls. The sizes below are the floor you can stand on.

## The biggest rooms indoors

| Room | Length | Width | Running along it |
|---|---|---|---|
| Clockwork Room | 2960 | 1530 | 5.5 seconds |
| Telephone Room | 2960 | 1510 | 5.5 seconds |
| Sealed Room | 2460 | 1560 | 4.6 seconds |
| Ball Room | 2460 | 1470 | 4.6 seconds |
| Armory | 2000 | 1550 | 3.7 seconds |

The Dining Room is narrower, but longer than the Ball Room: 2710 by 960.

## The smallest rooms

| Room | Length | Width | Running along it |
|---|---|---|---|
| Washroom, both floors | 970 | 490 | 1.8 seconds |
| Laundry Room | 1460 | 470 | 2.7 seconds |
| Bathroom, both floors | 970 | 960 | 1.8 seconds |

Nearly ten Washrooms would fit on the floor of the Clockwork Room.

## Outdoors and hallways

| Place | Length | Width | Running along it |
|---|---|---|---|
| Courtyard | 6690 | 920 | 12.5 seconds |
| Balcony | 6570 | 2560 | 12.2 seconds |
| Hallway 6, behind the Foyer | 5060 | 470 | 9.4 seconds |
| Hallways 18 and 43 | 3730 | 520 | 6.9 seconds |

The Courtyard is the longest place of all, and the Balcony is almost as long. Hallway 6 is the longest hallway.

## Rooms from one set

Many rooms have the same box. A room is usually about 1050 or 1550 deep, and about 1050, 1550, 2050 or 2550 wide. So the mansion fits together like
building blocks:

| Size of the box | Rooms |
|---|---|
| 1550 x 1050 | Hidden Room, Fortune-teller's Room, The Twins' Room, Sitting Room, Wardrobe Room, Astral Hall |
| 1575 x 1050 | Butler's Room, Mirror Room, Nursery, Guest Room, Cellar |
| 2050 x 1550 | Billiards Room, Parlor |
| 2575 x 1550 | Ball Room, and the Sealed Room right above it |

## Odd boxes

- **Two boxes for one room:** the Observatory has one for the room and one for the path to the star. Stairway 65 has one for each floor.
- **Rooms 72 and 73** have a box each, outside the walls at the two ends of the ground floor. They have no name, and [the list of rooms](Rooms.md) ends at 71. We don't know what they are for.
- **The border by the Secret Altar** is not the same everywhere. In the Japanese version the end of hallway 68 lies 50 units farther along. All other boxes are equal.

## What was tested

- **By program:** all 74 boxes in both versions, and the floor of every room from the [invisible shapes](Floors-and-Walls.md) of the USA version.
- **In an emulator, USA version:** Luigi's speed, in hallways 6, 29 and 43. He was at full speed after a few frames and then ran 17.9 units a frame, at 30 frames a second.
- **The running times** are worked out from this speed. Furniture and doors are not counted.

**Where this comes from:** `MapData_Map2RoomRecords` (`0x803021A0`), 74 records of 0x30 bytes; `Room_ContainsPoint` (`0x80017FB4`) and `Room_FindAtPos` (`0x80017ADC`);
the collision file `col.mp` of map 2. The function names are ours.
