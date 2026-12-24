# Things that spin and swing

Some pieces of furniture do more than shake when Luigi pulls at them with the vacuum.

## Under the vacuum

| What | Where | What happens | The item comes |
|---|---|---|---|
| 46 lamps | all over the house | they swing towards the nozzle | when they lean about 14 degrees |
| 7 rows of clothes, 3 deer heads | Wardrobe Room, Safari Room | the same | they hold nothing |
| Chandelier | Foyer | hangs [too high for the vacuum](What-Falls-and-Breaks.md#the-vacuum-has-nothing-to-do-with-it) | never, as far as we know |
| 2 ceiling fans | Billiards Room, Master Bedroom | spin faster and faster | after about 10 seconds |
| 30 vases, trophies, cups and boxes | hallways, Hidden Room, Sealed Room, Ceramics Studio | wobble in a circle | after about a second |
| Rocking horse, toy aircraft | Nursery, The Twins' Room | rock, turn | they [wake a ghost](Things-That-Wake-a-Ghost.md) |

- **The longer you pull on a vase, the harder it wobbles.** The wobble grows a little faster every frame, up to about 22 degrees.
- **A fan needs one long pull.** It gains the same speed every frame and slows down as soon as the vacuum stops.
- **The vacuum is the only way** for lamps and fans. Luigi can also knock on vases.

What falls out follows the usual rules: see [chests and furniture](Chests-and-Furniture.md#what-falls-out).

## The Ballroom floor

The Ballroom has two round, turning pieces of floor. They start when The Floating Whirlindas dance and stop when they are gone.
Luigi has to stand on one of them [to see the dancers at all](The-Floating-Whirlindas.md).

- Each one reaches 550 units from its middle and carries Luigi along.
- At full speed, one turn takes a little over 7 seconds. Speeding up takes less than a second.
- **It pushes Luigi outwards.** While he stands still, his circle grows slowly.

## Pictures that rock

The five pictures in the Parlor rock from side to side during their scene, which starts when Luigi has put out all the candles there.
See [the talking pictures](The-Talking-Pictures.md).

## What was tested

In an emulator, with the USA version and the real vacuum. Our program put Luigi next to each piece.

| Piece | Item after |
|---|---|
| Lamp in the Projection Room (`syan13`) | 19 frames, 0.6 seconds |
| Vase in a hallway (`tubo30_1`) | 37 frames, 1.2 seconds |
| Fan in the Billiards Room | 307 frames, 10.2 seconds |

Two more lamps and a cup in the Hidden Room gave nothing in 14 seconds, which the rules allow. On the Ballroom floor, Luigi stood 300 and 500 units from
the middle and was carried around. There, our program started the floor itself.

We also read the angles from the running game while Luigi pulled for about 4 seconds:

| Piece | Farthest lean |
|---|---|
| Clothes in the Wardrobe Room | 39 degrees |
| Lamp in the Nursery | 30 |
| Lamp in The Twins' Room | 27 |
| Lamp in the Kitchen | 23 |
| Vase in a hallway, jar in the Ceramics Studio | 22, the most a vase can do |
| Lamps in the Laundry Room and the Parlor | 16 and 15 |
| Lamp in Nana's Room | 13 |

How far a lamp swings depends on where Luigi stands. A vase only wobbles while the vacuum is within 150 units of it.
What all these pieces bump into is on [how furniture shakes](How-Furniture-Shakes.md).

**Where this comes from:** `Furniture_UpdateHangingSwing` (`0x800333E8`), `Furniture_UpdateSpinByVacuum` (`0x80032BA4`),
`Furniture_UpdateVacuumCircularTilt` (`0x80034D70`), `Furniture_UpdateSpinWhileDancing` (`0x80036028`), `Furniture_UpdateRockWhileFlag5E`
(`0x80034B6C`), and the `move` column of `furnitureinfo` in `Map/map2.szp`. The pictures
also need flag 94, which only `event61` sets.
