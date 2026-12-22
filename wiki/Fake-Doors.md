# Fake doors

Some doors in the mansion lead nowhere. They hit Luigi when he tries to open them. In the game they are not doors at
all: they are listed with the ghosts, as `fakedoor`, `fkdoor2` and `fkdoor3`.

## What happens

1. Luigi walks up and presses A, as at any door.
2. The fake door swings open, and about 26 frames later (just under a second) it has cost him **10 HP** and a few coins.
3. It closes again. It can do this as often as he likes.

It does the same with the light on or off. Lighting a room does not get rid of its fake door.

## Where they are

Nine stand in the normal mansion. During the [blackout](Areas-and-Blackout.md) there are 15: the same nine and six more. The
[hallways](Hallways.md) page explains the numbers.

| Floor | Place | Exactly where | When |
|---|---|---|---|
| 1F | Laundry Room | opposite the door to the Butler's Room | always |
| 1F | hallway 6 | between the door to the Foyer and the way to hallway 53 | always |
| 1F | hallway 6 | on the other side of the Foyer door, towards the Laundry Room | blackout |
| 1F | hallway 53 | two, facing each other | blackout |
| 1F | hallway 7 | opposite the Bathroom | blackout |
| 2F | hallway 29 | opposite the Nursery | always |
| 2F | hallway 29 | opposite The Twins' Room | always |
| 2F | hallway 26 | opposite the Astral Hall | blackout |
| 2F | hallway 64 | between hallways 26 and 31, with nothing opposite | blackout |
| 3F | hallway 15 | opposite the Safari Room (door 56) | always |
| 3F | hallway 51 | opposite the Safari Room (door 55) | always |
| 3F | hallway 58 | opposite The Artist's Studio | always |
| 3F | hallway 54 | two, facing each other | always |

Eight of the 15 stand straight across from a real door, so be careful with a door opposite the one you came out of.

## How to tell

- **Use the vacuum.** A real door rattles when the vacuum pulls on it. The code for this belongs to real doors only, so a fake one
  does not move at all.
- **Look at the map.** The Game Boy Horror draws its doors from the list of real doors, and fake ones are not in it.
- **Use fire.** It burns a fake door away. The door has 5 HP and is gone after about 115 frames, nearly 4 seconds. Water and ice do
  nothing to it. It comes back once Luigi has been far enough away, and after loading a save.

## What was tested

In an emulator, with the USA version.

- Our program put Luigi in front of all nine normal and all 15 blackout doors and pressed A. Every one cost exactly 10 HP and
  1 to 5 coins. Three of them were also tried with the light on, with the same result.
- Vacuum: none of the nine normal fake doors moved. Real doors, tried the same way in the same run, rattled.
- Fire was tested on the one in hallway 6.
- That the map leaves them out is from the code; we did not look at the map.

**Where this comes from:** `enemyinfo` and `teidenenemyinfo` in `Map/map2.szp`; `EnFakeDoor_ExecState` (`0x800D5138`),
`PlayerDoor_FindDoorAhead` (`0x8007999C`), `PlayerDoor_StartOpen` (`0x80079F64`, the 10 HP), `Door_UpdateShake`
(`0x8001BBA0`, the rattling), the list of real doors at `0x80302F80`, and `fakedoor.prm`.
