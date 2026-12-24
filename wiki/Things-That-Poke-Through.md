# Things that poke through

Are there chairs stuck in tables, or shelves stuck in walls? We put all 632 furniture models of the mansion that we could place where the game puts them, turned the same way,
and let a program look for places where one shape cuts through another. The answer: **the mansion is very tidy.** Only a few pieces are too close.

## Pieces that really cut into something

| Room | What | How much |
|---|---|---|
| Nursery | the right one of the two little chairs goes into the round table: its legs into the foot, its back into the edge of the top | about 60 units |
| Guest Room | leaves of the big plant go through the wall | 25 units |
| Master Bedroom, Sitting Room | leaves of the big plants touch the wall behind them | a few leaves |
| Safari Room | the antlers of three deer heads go into the wall | up to 50 units |
| Boneyard | a spike of the doghouse comes out on the other side of the wall behind it | 30 units |
| Kitchen | the little hanging lamp cuts the front edge of the shelf with the pans | 25 units |
| The Artist's Studio | a figure on the shelf goes through the sloping roof | a corner |

For comparison: Luigi crosses 500 units in [one second](How-Big-the-Rooms-Are.md), and one of the little chairs is about 120 wide.

**Why only one chair?** Both chairs are turned the same way towards the table, but one stands 80 units from the middle of the table and the other only 60. The nearer one does not fit.

## Close, but on purpose

- **The barrels in the Breaker Room** sink 13 units into each other where they are stacked. That makes them sit in the gaps, as real barrels would.
- **Candles, a crystal ball, a mirror over a basin:** they sit a little inside what carries them, so that no gap shows.
- **Shelves, books and curtains** have their backs in the wall. Nobody can see that side.
- **Gravestones and trees** go a little into the ground.
- **Bones under the table** in the Dining Room are no mistake. Three of them lie on the floor beside [Mr. Luggs' dinner](Dinner-with-Mr-Luggs.md).

## Only in Japan

In the Billiards Room of the Japanese version, a flower painting and a man's portrait hang on the same spot, and the man looks out of the middle of the flowers.
See [two pictures on one nail](Pictures-on-the-Walls.md#two-pictures-on-one-nail). Everything else on this page is the same in both versions.

## The Guest Room is there twice

At first our program was shocked by the Guest Room: two beds, two dressers, two chairs and two plants in the same place. One set stands on the floor and
the other hangs from the ceiling. The room is upside down until its ghost is dealt with, and the game shows only one set at a time.

## Luigi doesn't notice

Luigi cannot get into the walls with his own body. [Invisible walls](Floors-and-Walls.md) stand about 40 units in front of the ones you see.

## What was tested

- **By program, both versions:** every model against the walls of its own room and against every other piece in the same room.
- **Left out:** the Observatory, and walls outdoors (Courtyard, Graveyard, Balcony and roof). Small pieces that lie wholly inside another one would not be found, because their surfaces don't cross.
- **By eye:** we drew the places in the table and looked at them. The Nursery and the Billiards Room we also looked at in the running game.
- **Pieces that move** are taken as they stand at the start. What happens when they rock is on [how furniture shakes](How-Furniture-Shakes.md), and when they open, on [drawers, doors and lids](Drawers-Doors-and-Lids.md).

**Where this comes from:** `furnitureinfo` of map 2 (rows counted from 0: chairs 365 and 366, table 371, plants 402, 409, 417 and 542, deer 630, 634 and 635, doghouse 96, lamp 84, shelf 76, figure 688)
and the models in `Iwamoto/map2/room_*.arc`, see [format_room.md](../docs/format_room.md).
