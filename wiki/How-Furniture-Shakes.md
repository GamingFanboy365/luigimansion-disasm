# How furniture shakes

Knock on a dresser and it rattles. Hold the vacuum to it and it rattles too. Nearly 500 pieces of furniture do this, and they all do it the same way.

## Always from side to side

A piece tips a little to its left and a little to its right, like someone shifting from one foot to the other. It never nods forward.
That is a good choice: a picture or a dresser has its back to a wall, so it can rattle without going into it.

| | Leans at most | How long |
|---|---|---|
| Knocking | 2.7 degrees | 20 frames, two thirds of a second |
| Vacuum | 2.7 degrees | as long as Luigi pulls |

- **The vacuum shakes harder the better it pulls.** The full 2.7 degrees need the full pull.
- **Most pieces share one setting.** It goes from 0 to 5, and 537 pieces have 5. With 3, a piece leans 1.6 degrees. With 0, it doesn't rattle at all.
- **Tall things move more.** The angle is the same, but the top of a tall dresser travels 22 units and the top of a small box 5.

Lamps, clothes, vases and fans have [their own ways to move](Things-That-Spin-and-Swing.md).

## The glasses take no notice

Every piece shakes by itself. What stands on a table is not tied to the table:

- Rattle a desk in the Billiards Room and the glass on it stays still. Rattle the glass and the desk stays still.
- The same goes for the food in the Dining Room, the books in the Study, the camera in the Projection Room and the stacked boxes in the Storage Room.

The desk tips *through* the glass, but only by a few units, so it is hard to notice.

## What bumps into what

| Where | What happens |
|---|---|
| Wardrobe Room | The clothes swing up to 39 degrees and pass through their neighbours. Those hang so close together that 3 to 9 degrees are enough |
| Kitchen | One hanging lamp swings through the shelf with the pans. It [touches it even at rest](Things-That-Poke-Through.md) |
| Hallway 18 | One vase wobbles into the crooked picture behind it, up to 33 units deep |
| Ceramics Studio | Two of the jars stand so close that one wobbles into the other |

No other lamp got as far as a wall or a piece of furniture.

## What was tested

- **By program, USA version:** we tipped every rattling piece as far as it goes, both ways, and looked for surfaces that cross. Lamps and clothes were tipped in eight directions,
  vases in twelve.
- **In an emulator:** we read how far 12 pieces lean under the real vacuum, among them the clothes, the kitchen lamp, the vase in hallway 18 and the jar. Our program put Luigi next to them. We also had
  the game itself turn a picture on a side wall: it tips along the wall and not into it.
- **Lids, doors and drawers** have [their own page](Drawers-Doors-and-Lids.md).
- **Not checked:** the Observatory, and walls outdoors. We calculated the bumps in the table and did not look at them in the running game.

**Where this comes from:** `Furniture_UpdateSearchShake` (`0x80031E10`), `Furniture_UpdateVacuumShake` (`0x80031FFC`), `Furniture_UpdateVacuumCircularTilt` (`0x80034D70`),
`Mtx_MakeSRT_S32` (`0x800102B0`), and the columns `move` and `move_level` of `furnitureinfo` in map 2 (rows counted from 0: vase 103, picture 104, jars 664 and 665, lamp 84, clothes 452 and
505 to 510). The function names are ours.

See also: [what falls and what breaks](What-Falls-and-Breaks.md), [things that poke through](Things-That-Poke-Through.md), [the furniture in numbers](The-Furniture-in-Numbers.md).
