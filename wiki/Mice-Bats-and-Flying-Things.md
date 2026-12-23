# Mice, bats and flying things

The small pests of the mansion. None of them has any HP, so the vacuum takes them at
once, and each touch costs Luigi 5 HP.

## Mice and bats

They come from hidden spawners. Each spawner has two limits: how many may be around at
the same time, and how many it makes in total.

| Pest | Internal name | Where | At once | In total |
|---|---|---|---|---|
| Mouse | `rat1` | Breaker Room | 3 | 6 |
| | | Butler's Room | 1 | 4 |
| | | hallway 18 | 1 | 3 |
| | | hallway 29 | 1 | 3 |
| | | hallway 43 | 3 | 6 |
| Bat | `bat1` | hallway 6; hallway 18 | 2 | 2 |
| | | hallway 32 | 3 | 3 |
| Yellow bat | `bat2` | hallways 6, 19 and 64 | 4 | 4 |
| | | Hidden Room, two spawners | 3 each | 3 each |

Hallways have a [room number](Rooms.md) but no name.

- **Light stops them.** A spawner makes nothing in a lit room.
- **They come back.** The total is counted again from zero once the room is out of
  sight. So clearing a hallway only helps until you leave it.
- **They are worth nothing.** Mice and bats have no treasure or hearts set for them.

A third kind of mouse, `rat3`, has spawners in hallways 18, 29 and 43. We waited in all
three and never saw one. Its spawner is the kind made for Boos, not the one the other mice
use. We do not know whether that is the reason.

## Gold mice

There are ten, each with its own [fixed treasure](Treasure-and-Rank.md#blue-ghosts-and-gold-mice).

**Five come out by chance.** Each has a spot on the floor. When Luigi walks onto it, the
game picks one of five results, and only one of them is the mouse. That is a chance of
**1 in 5**, and every new visit is a new try.

| Mouse | Room |
|---|---|
| 0 | hallway 6 |
| 1 | hallway 31 |
| 2 | Kitchen |
| 3 | Tea Room |
| 4 | Sealed Room |

**Five hide behind cheese.** Searching the cheese with the
[Game Boy Horror](Game-Boy-Horror.md) lets the mouse out.

| Mouse | Room |
|---|---|
| 5 | Dining Room |
| 6 | Fortune-teller's Room |
| 7 | Study |
| 8 | Tea Room |
| 9 | Safari Room |

**The room must be dark.** Gold mice use the same kind of spawner, so in a lit room none
comes out. If a room is already lit, the [blackout](Areas-and-Blackout.md) is the next
chance.

Once a gold mouse is caught, the game remembers it and does not send it again.

## Flying things

In the Kitchen, Tea Room, Guest Room, Study and Ceramics Studio, an invisible poltergeist throws what lies around. It throws one thing at a time, and
each hit costs 5 HP. The things come back again and again until the room is lit. More on [its own page](The-Poltergeist.md).

## What was tested

In an emulator, with the USA version:

- Hallway 43 gave exactly six mice. After Luigi left and came back, it gave six more.
  With the light on it gave none.
- In hallway 18 we saw three mice and two bats. In hallway 29 we saw none, although
  the table has a spawner there.
- We put Luigi on the gold mouse spot in hallway 31 again and again. In the dark the mouse
  came on 27 of 152 visits, or 18%, which fits 1 in 5. With the light on it came on none
  of 74.

The cheese and the memory for caught gold mice are read from
scripts and code. We removed the mice directly instead of using the vacuum.

**Where this comes from:** `generatorinfo` and `enemyinfo` in `Map/map2.szp`;
`EnemyGenerator_SpawnOne` (`0x800C25F0`) with both limits and the light;
`EnemyGenManager_Update` (`0x800C2F44`), which clears the total; the scripts `event95` and
`event97` to `event100` (chance) and `event77` (cheese);
the parameter files of each pest.
