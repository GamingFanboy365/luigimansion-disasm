# Cobwebs

There are 43 cobwebs in the mansion, most of them high up in corners. The vacuum can remove every one of them.

## How to remove one

1. Stand in front of it, point the nozzle up with the C Stick and start the vacuum. The web begins to shake.
2. After 55 frames of pulling, not quite two seconds, it comes loose.
3. It flies to the nozzle, shrinks and is gone about half a second later, with a puff.

- **You must stand in front of it.** Pulled too much from the side, a web only shakes to and fro and never comes loose.
- **Let go too early** and the counter runs back as fast as it went up.
- **Nothing comes out of it.** No coins and no hearts; the game does not count cobwebs either.

## They come back

A cobweb you have removed stays away as long as you remain nearby. We went from the Laundry Room to the hallway next door and back, and it was
still gone. After a trip to the third floor it hung there again. The game keeps only the cobwebs of the rooms around Luigi, and hangs up
new ones when he returns. Going from the Dining Room to that same hallway was already far enough.

## Where they hang

| Place | Cobwebs |
|---|---|
| Parlor | 4 |
| Foyer, Laundry Room, Dining Room, Billiards Room, Nursery, The Twins' Room, Master Bedroom, Clockwork Room | 2 each |
| Fortune-teller's Room, Kitchen, Astral Hall, Safari Room, Ceramics Studio | 1 each |
| [Hallway](Hallways.md) 30, and the stairs from the first to the second floor (19) | 2 each |
| Without a room number: seven on the way to the basement and in it, seven on the third floor | 14 |

## What was tested

In an emulator, with the USA version: one cobweb in the Laundry Room, pulled down several times, and one in the Dining Room, both with the
time, the way and what happens after leaving. The rule about the side, the counter running back and the missing reward are read from the
code; the places come from the map's object list.

**Where this comes from:** `MdlDataCobweb_Update` (`80174BD4`), `MdlDataCobweb_SuckLooseFrames` (`804D7100`),
`MdlDataCobweb_SuckMaxFacingDot` (`804D7104`), `MdlCobwebMgr_CreateForTool` (`8017555C`), `MdlCobwebMgr_RemoveForTool` (`8017581C`) and
the entries `net` in `Map/map2.szp`, `jmp/objinfo`.
