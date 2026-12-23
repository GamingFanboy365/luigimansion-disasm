# Loading and memory

Why the mansion never shows a loading screen between two rooms, what the doors have to do with it, and how close the game comes to its limits.

## The next room is already there

While Luigi is in a room, the game holds [that room and the ones around it](What-Exists-When.md). So when he opens a door, the room behind it is
already loaded. We checked all 54 numbered doors against the lists: it is true for every one, from both sides.

What has to be loaded are the rooms **behind the next room**. That starts at the moment the door begins to move:

1. Luigi opens the door. From now on, the game counts him as being in the next room.
2. Rooms that are no longer near are given up at once.
3. The missing ones are read from the disc, one after the other.

All this happens while he walks through and while you play on. **The door does not wait for the disc.** It always takes the same time:

| Door | Time |
|---|---|
| Luigi pulls it open | 66 frames, 2.2 seconds |
| Luigi pushes it open | 44 frames, 1.5 seconds |

So the slow door is not a trick that stretches as long as the disc needs. But it helps: it gives the disc a head start of one and a half to two seconds.

## How much is loaded at a door

| | |
|---|---|
| New rooms per door | 0 to 5, 1.7 on average |
| Data to read | about 420,000 bytes on average |
| Doors with nothing to load | 22 of 108 directions |
| The hardest door | from hallway 30 into hallway 29: 4 rooms, 1.6 million bytes |

If a room is not ready when you get there, it is not drawn yet. The floor and the walls you bump into are there all the same, because they are loaded for
the whole mansion at the start. We have not seen this happen.

## Seven places

There are **seven places for rooms**, each 460,800 bytes big. No list of rooms is longer than seven, so there is always enough.

| Room | Size |
|---|---|
| Biggest: the Boneyard (11) | 460,416 bytes |
| Average | 275,000 bytes |
| Smallest: hallway 26 | 50,752 bytes |

The Boneyard leaves only **384 bytes** free in its place, less than the letters of this section. Hallways 6, 18 and 43 are the only ones
that use all seven places.

Only one room has two files: the [Guest Room](Rooms.md) (28). A scene swaps one for the other.

## What is thrown away

- **Rooms** that are not on the new list, with their furniture. What you changed is remembered only if the game keeps
  [a note about it](Toad-and-Saving.md). Cobwebs and heaps of dust [come back](Dust.md#they-come-back).
- **Characters and their models** when none of their kind is needed nearby. They are read from the disc by kind: for two ghosts of the same kind, one copy is enough.
- **Never Luigi.** His file is by far the biggest of all characters, 1.7 million bytes, about 36 times the average.

## What is loaded when

| When | What |
|---|---|
| Console switched on | sounds, and one large file with everything that is needed all the time: menus, effects, settings |
| Loading a game | the map with floor and walls, the start room and its neighbours, the characters there |
| At a door | the next rooms, and models of new ghosts |
| A scene begins | the texts and movements of this scene |
| The screen changes to a boss arena or the title | everything of the last part is thrown away first |

Menus such as the map and the pause screen open quickly because they wait in the **sound memory**, a second store that the console
has for sounds. The game parks them there and only copies them back.

## When memory runs out

It is not meant to happen, and we found nothing that causes it. The memory is divided in two: about 7 million bytes for things that always stay, and the rest
for things that come and go. If something does not fit, the request just comes back empty. There is no message, and the part that loads files does not check for it.
We expect a crash, or a file that never works.

Only a file that arrives **damaged** is noticed. Then the game stops with its message for a fatal error, the same one as for a disc that cannot be used any more.

## What was tested

Read from the code and data; not yet tried in an emulator. We added up the sizes and door times from the files on the USA disc. How long the disc
really takes, and whether a room can be late, has not been measured.

**Where this comes from:** `RoomMgr_LoadInitialRooms` (`0x80012790`, seven places of `0x70800` bytes), `RoomMgr_Update` (`0x80012EE0`), `RoomMgr_UpdateSlots` (`0x80011FDC`),
`RoomBin_Draw` (`0x80015CF4`), `PlayerDoor_StartOpen` (`0x80079F64`), `Door_UpdateOpenAnim` (`0x8001B888`), `CharArc_UnloadUnflaggedTypes` (`0x800EB5CC`),
`DvdLoad_ThreadMain` (`0x80006E4C`), `Boot_InitHeaps` (`0x80005F10`), `DiscError_Check` (`0x80006284`), the movements `dr1_opn0` and `dr2_opn0` of Luigi, and
the files `Iwamoto/map2/room_00.arc` to `room_73.arc`. The function names are ours.

See also: [what exists when](What-Exists-When.md), [keys and doors](Keys-and-Doors.md), [maps](Maps.md).
