# Push or pull

Every door in the mansion swings to one side only. From that side Luigi has to pull it, from the other side he pushes. Pushing is faster.

| | Luigi pulls | Luigi pushes |
|---|---|---|
| How long | 64 frames, 2.1 seconds | 45 frames, 1.5 seconds |
| When the door starts to move | after 11 frames | at once |
| How far it opens | 66 degrees | 80 degrees |

So a door costs about two thirds of a second more when it opens toward you. In a chase you will not have a choice, except at three doors.

## The three double doors: you can choose

The two halves of a double door open to **opposite** sides. One is always a push and one a pull, and only one of them moves. Which one depends on where Luigi stands when you press A:

- The game asks the halves one after the other and takes the **first one within reach**. In the middle, that is always the same half.
- Only at the far end of the other half is the first one out of reach. There Luigi takes the other half.

| Double door | Going | In the middle | To get the other half |
|---|---|---|---|
| 3 | from the Foyer to hallway 6 | pull | far left: **push** |
| 3 | from hallway 6 to the Foyer | push | far left: pull |
| 34 | from hallway 30 (above the Foyer) to the Parlor | pull | far left: **push** |
| 34 | from the Parlor to hallway 30 | push | far left: pull |
| 11 | from the Kitchen to the Dining Room | pull | at the back: **push** |
| 11 | from the Dining Room to the Kitchen | push | at the back: pull |

"Left" and "back" are meant as you see them on the screen. 100 units from the middle was not enough, 150 was.

It saves a little time: 49 to 51 frames instead of 71, with the steps to the door.

## Which way every door opens

Pull in the place on the left, push in the place on the right.

**First floor**

| Door | Opens into | Push from |
|---|---|---|
| 1 | Butler's Room | Laundry Room |
| 4 | Fortune-teller's Room | hallway 6 |
| 5 | Fortune-teller's Room | Mirror Room |
| 7 | Laundry Room | hallway 6 |
| 9 | hallway 6 | hallway 65 (stairs) |
| 10 | Kitchen | Boneyard |
| 14 | Dining Room | hallway 53 |
| 15 | hallway 53 | Ball Room |
| 16 | Ball Room | Storage Room |
| 17 | Billiards Room | hallway 18 |
| 18 | Billiards Room | Projection Room |
| 20 | Washroom | hallway 18 |
| 21 | hallway 18 | Conservatory |
| 23 | Bathroom | hallway 7 |
| 24 | hallway 19 (stairs) | Rec Room |
| 25 | Rec Room | Courtyard |
| 42 | hallway 7 | Courtyard |
| 74 | hallway 18 | hallway 19 (stairs) |

**Second floor**

| Door | Opens into | Push from |
|---|---|---|
| 27 | Nursery | hallway 29 |
| 28 | The Twins' Room | hallway 29 |
| 29 | Sitting Room | hallway 31 |
| 30 | Sitting Room | Guest Room |
| 31 | hallway 29 | Master Bedroom |
| 32 | hallway 29 | Study |
| 33 | hallway 29 | hallway 30 |
| 38 | Parlor | Anteroom |
| 40 | Astral Hall | Observatory |
| 41 | hallway 37 | Wardrobe Room |
| 43 | Wardrobe Room | Anteroom |
| 44 | hallway 26 | Astral Hall |
| 45 | Washroom | hallway 43 |
| 47 | hallway 19 (stairs) | Tea Room |
| 48 | Bathroom | hallway 44 |
| 49 | hallway 44 | Nana's Room |
| 75 | hallway 43 | hallway 19 (stairs) |

**Third floor**

| Door | Opens into | Push from |
|---|---|---|
| 50 | Armory | Ceramics Studio |
| 51 | Armory | hallway 49 |
| 52 | hallway 49 | Telephone Room |
| 53 | Telephone Room | Clockwork Room |
| 55 | hallway 51 | Safari Room |
| 56 | Safari Room | hallway 15 |
| 59 | hallway 54 | Balcony |
| 62 | hallway 58 | Balcony |
| 63 | hallway 58 | The Artist's Studio |

**Basement**

| Door | Opens into | Push from |
|---|---|---|
| 65 | Cold Storage | hallway 62 |
| 67 | hallway 62 | Cellar |
| 68 | Cellar | hallway 65 (stairs) |
| 69 | Pipe Room | hallway 71 |
| 70 | hallway 71 | hallway 68 |
| 71 | hallway 65 (stairs) | Breaker Room |
| 72 | hallway 68 | Secret Altar |

There is no rule behind it. Of the 36 doors between a room and a hallway, 17 open into the room and 19 into the hallway. Only the doors that lead outside always open inward.

## Is there enough room?

Yes. We swung all 54 doors on paper, and **not one hits a piece of furniture** that stands in its way. A few brush the wooden trim around their own frame. The
[cupboards](Drawers-Doors-and-Lids.md#doors-with-too-little-room) are not that lucky.

## What was tested

- **In an emulator, USA version:** twelve doors opened with real presses of A: 4, 7, 14, 50, 52 and 70 and the three double doors from both sides, and 23, 38 and 62 from one side.
  Each one was a push or a pull as in the tables. At the double doors we tried up to five places along the door on each side. Our program put Luigi in front of the doors and unlocked them.
- **By program:** the direction of all the other doors, and the check against the furniture. Every door was swung in steps against both rooms it belongs to. We drew eleven of them to
  see that it looks right.

**Where this comes from:** `Door_ApplyAction` (`0x8001AD2C`), `Door_UpdateOpenAnim` (`0x8001B888`), `Door_CreateDoubleDoorLeaf` (`0x8001A438`), `PlayerDoor_FindDoorAhead` (`0x8007999C`),
the table of doors at `0x80302F80`, and the animations `pull.anm` and `push.anm` in `Game/game_usa.szp`. The function names are ours.

See also: [Opening doors](Opening-Doors.md), [Keys and doors](Keys-and-Doors.md), [Fake doors](Fake-Doors.md).
