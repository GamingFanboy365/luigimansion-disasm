# Drawers, doors and lids

Luigi knocks, the drawers slide out, and something falls on the floor. 74 pieces of furniture open like this. None of them ever closes again while you watch.

## Who can open

| What moves | How many | Examples |
|---|---|---|
| Lids and flaps | 33 | trunks in the Armory, oven and sink in the Kitchen, a washing machine, two books in the Study |
| Drawers | 22 | desks and dressers |
| Doors | 19 | cupboards, the refrigerator, the shed in the Courtyard |

Everything else only [shakes](How-Furniture-Shakes.md). Other things move, too, but not by a knock like these: [lamps, vases and fans](Things-That-Spin-and-Swing.md),
the [suits of armor](Furniture-That-Hits-Back.md) and the [running machine](The-Rec-Room.md).

## How it works

1. **A knock or the vacuum, it doesn't matter which.** The piece shakes first and then springs open.
2. **What is inside falls out at the very moment it starts to open,** not when it is open. That is why a heart seems to jump through a closed door.
3. **Opening takes about half a second,** 13 to 20 frames for most. The three old boxes in the Telephone Room are the slowest, with 50 frames.
4. **Then it stays open.** You can knock again, and maybe [get something again](Chests-and-Furniture.md), but it only shakes.

Drawers come out 48 to 106 units. Most doors and lids turn 105 to 130 degrees, so they stand wide open.

## Do they stay open when you leave?

| Luigi goes | When he comes back |
|---|---|
| to a neighbouring room | still open |
| farther away | **shut again** |

The game does not remember open drawers. It only [keeps the rooms close to Luigi](What-Exists-When.md). When he goes too far, the furniture is thrown away, and when he comes back,
it is made anew: with everything shut.

So an open cupboard tells you that you were here a moment ago. A closed one tells you nothing.

## Doors with too little room

We opened every piece on paper and looked at what is in the way. Nearly all have enough room; some low doors just skim the floor. These do not:

| Where | What happens |
|---|---|
| Kitchen | The right door of the cupboard swings into the side of the refrigerator, about 80 units deep |
| Armory | The lid of one trunk goes into two wooden crates behind it. A second trunk just touches one |
| Conservatory | One door of the cabinet goes 28 units into the wall and its narrow ledge as it swings, and stays 22 units in it |
| Sealed Room | The lids of two small boxes go 10 and 20 units into the wall and its ledge |

You can check the Kitchen yourself: knock on the cupboard next to the refrigerator and look between the two.

## What was tested

- **In an emulator, USA version:** seven pieces, opened with real knocks or the real vacuum: a dresser in the Nursery, one in the Sitting Room, a cupboard in the Parlor, and the cupboard,
  oven, sink and refrigerator in the Kitchen. All seven stayed open, and all seven were shut after Luigi had been to a faraway room. The neighbouring room was tested once, from the Kitchen to
  the Dining Room. Our program put Luigi in front of the furniture and moved him between the rooms.
- **By program:** the way of every door, drawer and lid, in 12 steps, against the walls and the furniture around it. We drew the four places in the table to be sure. We didn't look at
  them in the running game.

**Where this comes from:** `Furniture_UpdateShakeWithAnim` (`0x80032564`), `Furniture_UpdateSearchShake` (`0x80031E10`), and the animations `*_1.anm` in `Iwamoto/map2/room_*.arc`
(see [format_lm_anim.md](../docs/format_lm_anim.md)). Rows of `furnitureinfo`, counted from 0: cupboard 79, refrigerator 78, trunks 652 and 651, cabinet 197, small boxes 531 and 532. The function names are ours.

See also: [things that poke through](Things-That-Poke-Through.md), [furniture that hits back](Furniture-That-Hits-Back.md).
