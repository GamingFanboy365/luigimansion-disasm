# What exists when

The mansion has 130 characters, 186 ghosts and other enemies, 84 generators and 239 invisible watchers in its tables. They are
never all there. The game only keeps the room Luigi is in and a few around it, and everything else does
not exist until he comes closer.

## Every room has a list

For each room, the program holds a short list of rooms that belong together. While Luigi is in
the room, the rooms on its list are loaded, and only what is placed in them exists.

| Luigi is in | Also kept |
|---|---|
| Foyer | two corridors |
| Dining Room | Kitchen, Billiards Room, two corridors |
| Kitchen | Dining Room, Boneyard |
| Rec Room | Courtyard, one corridor |
| Bathroom (1F) | one corridor |
| Courtyard | Rec Room, Bottom of the Well, a corridor, and one more area |

The lists are between 2 and 7 rooms long, 3 to 4 on average. The three longest belong to
corridors.

## Who is placed

With few exceptions, a row in the table becomes a character when three things are true:

1. its room is on the current list,
2. the story flag it waits for is on, if it has one,
3. the flag that removes it is off, if it has one.

When one of them stops being true, the character is taken away again.

**Shivers is the exception.** His row is the only one of the 130 characters marked "stay". He wanders
through the mansion ([his long walk](Shivers-Long-Walk.md)), so he may not vanish just because Luigi is somewhere else. One generator for a Boo
has the same mark.

## Generators

Fire, water and ice [elemental ghosts](Fire-Water-and-Ice.md), mice, bats, and the twins' [hide-and-seek](Hide-and-Seek.md) are not
placed directly. A generator makes them. It follows the same rule: no Luigi near, no generator.

Some generators wait to be switched on by a [scene](Events.md). The one for the skeleton in the Boneyard is like that:
nothing comes until [Spooky's scene](Spooky-and-the-Bone.md) starts it.

The program has room for 20 generators and 128 characters at a time.

## What you can notice

- **The twins need you to leave.** Their boxes are put out only while their room is out of sight.
- **Sir Weston's fires go out** when you leave the
  [room](Catching-Portrait-Ghosts.md#ghosts-who-must-be-disturbed).
- **Jumping into a room shows it.** In our tests, a generator was simply missing when Luigi
  was put too far away from it.

## What was tested

In an emulator, with the USA version, we put Luigi in eight places on two floors and counted.

| Place | Characters | Generators |
|---|---|---|
| Foyer | 8 | 4 |
| Dining Room | 41 | 10 |
| Kitchen | 33 | 8 |
| Ball Room | 37 | 5 |
| Rec Room | 17 | 4 |
| Nursery | 11 | 2 |
| The Twins' Room | 11 | 3 |
| Guest Room | 16 | 2 |

The count includes Luigi, his vacuum and his flashlight, and the invisible watchers. In the Dining Room,
everything belonged to the five rooms on its list, Slim Bankshot next door among them.

**Where this comes from:** `RoomMgr_GetRoomLoadList` (`0x800129D4`), `Room_IsInAnyPlayerLoadList`
(`0x800E7280`), `JmpMessageSender_UpdateTablePlacements` (`0x800EB634`), `EnemyGenManager_Update`
(`0x800C2F44`), and the tables `characterinfo`, `enemyinfo`, `generatorinfo` and `observerinfo` of map 2.
