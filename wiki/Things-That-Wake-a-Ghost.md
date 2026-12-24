# Things that wake a ghost

Some portrait ghosts do nothing until Luigi disturbs an object in their room. Each object
reacts to one thing only: a knock (the A button), the vacuum or the flashlight. This page
lists them, with what the game checks. For ordinary ghosts, see [when ghosts come out](When-Ghosts-Come-Out.md).

## What to do in each room

| Room | Object | What to do | What it starts |
|---|---|---|---|
| Nursery | rocking horse (`moku24`) | Hold the vacuum on it for 2.5 seconds without a break | the scene before Chauncey |
| Master Bedroom | curtain at the window | Pull it open with the vacuum | Lydia feels the draught |
| Conservatory | 7 instruments | Knock on every one | the scene with Melody Pianissima and [her quiz](Melodys-Quiz.md) |
| Bathroom (2F) | shower curtain | Pull it open with the vacuum | [Miss Petunia](Miss-Petunias-Bath.md) appears |
| Fortune-teller's Room | crystal ball (`o_tama1`) | Keep the light on it for 2 seconds | Madame Clairvoya, 3 seconds later |
| The Twins' Room | toy aircraft (`heri25`) | Hold the vacuum on it until it has turned to face it | the scene with Henry and Orville |
| Nana's Room | small table (`o_tuku1`) | Knock on it | the three balls of yarn roll off |
| Clockwork Room | 3 wind-up toys (`otoke1`, `otoke2`, `otebl2`) | Knock on all three, so that they run at the same time | the [Clockwork Soldiers](The-Clockwork-Soldiers.md) wake up |

The scenes in this table only start while the ghost is there and Luigi is near. See
[what starts a scene](What-Starts-a-Scene.md).

## Curtains

There are 11 cloths in the mansion, but only two of them wake a ghost.

- The vacuum drags the cloth toward the nozzle. It has to be pulled together until it is only
  three tenths as wide as before.
- **You can let go early.** Below seven tenths, the cloth slides the rest of the way by itself.
- Once open, it counts at once. It took us 2 to 3 seconds of vacuum from close in front.
- Lydia closes hers again, and then you have to start over. While it is open, [leaves](Leaves-in-the-Wind.md) blow in.

## Instruments and toys

The game counts how many are playing at this moment. Nothing happens until the
count is exactly right: 7 in the Conservatory and 3 in the Clockwork Room.

The wind-up toys run down. Each one stops 40 seconds after the knock, so the third has to be
started before the first is finished. The count goes back to zero when the room is out of view.

## Nana's yarn

A knock on the table sends the three balls rolling around the room. After that, it is a throwing game:

1. Catch a ball with the vacuum. It stays at the nozzle while the vacuum runs.
2. Turn toward Nana.
3. Let go of the vacuum button. The ball flies the way the nozzle points.

A hit uses the ball up, and she needs three. **There is no ball to spare:** if one misses and
hits a wall, she laughs, the other balls vanish and she is gone. Nothing comes back while Luigi stays in the
room. Leave and come back, and the table is full again. More about the fight: [Nana's knitting](Nanas-Knitting.md).

[Slim Bankshot's billiard balls](Slim-Bankshots-Billiards.md) are caught and thrown the same way. He
shoots about every 18 seconds, so stay in the room and wait. A ball that misses
does no harm to your count.

## Biff Atlas and his equipment

Three things hang from the ceiling of the Rec Room (`o_sando1`). A knock starts one full swing:

| Time after the knock | What happens |
|---|---|
| 0 to 0.4 seconds | nothing |
| 0.5 to 0.8 seconds | it swings **away** from Luigi. Biff is hit if he is within 200 units of it |
| 1 to 2 seconds | it swings **back**. Now it hurts Luigi if he is still there |
| 3.3 seconds | it can be knocked again |

So stand on the far side of it, with Biff behind it, knock, and step away. The vacuum
also moves the equipment, but that never counts as a hit. How Biff fights back is on
[his own page](Biff-Atlas-Workout.md).

## Other objects with a job of their own

| Object | Where | What it does |
|---|---|---|
| 6 books (`book34_1` to `book34_6`) | Study | opens a [book to read](Books-and-Diaries.md) |
| 1 book (`o_hon1`) | Nana's Room | the same |
| Suits of armor (`yoroi3`) | Armory | 4 of the 9 [hit Luigi](Furniture-That-Hits-Back.md) when he knocks on them |
| Refrigerator, shed | Kitchen, Courtyard | [hit Luigi](Furniture-That-Hits-Back.md) when he knocks on them |
| 6 cupboards and boxes | Dining Room, Parlor, Mirror Room, Nana's Room | push Luigi aside when he knocks on them |
| Chandelier (`syan`) | Foyer | sometimes [falls](What-Falls-and-Breaks.md) when Luigi walks under it |
| 2 ceiling fans | Billiards Room, Master Bedroom | spin faster under the vacuum; see [chests and furniture](Chests-and-Furniture.md) |

**Where this comes from:** the `move` column of `furnitureinfo` in `Map/map2.szp` gives each piece
its kind, and `Furniture_CreateWithMoveHandlers` (`0x80030368`) picks the code for it.

- Rocking horse: `Furniture_UpdateSwingByVacuum` (`0x800331B4`)
- Curtains: `Cloth_UpdateVacuumSlide` (`0x80027400`) and `Cloth_UpdateAll` (`0x8002875C`)
- Instruments and toys: `Furniture_CheckInstrumentPuzzles` (`0x800321FC`)
- Crystal ball: `Furniture_UpdateSetFlag58WhenLitByHandLight` (`0x8003467C`)
- Toy aircraft: `Furniture_UpdateTurnTowardVacuum` (`0x80033E08`)
- Table and books: `Furniture_UpdateSearchSetsFlag` (`0x800326E0`)
- Equipment: `Furniture_SwingHitPlayer` (`0x80033800`) and `AEnBuilder_CheckSwingFurnitureHit` (`0x8010E9CC`)

**What was tested** (USA version, in an emulator, with the real vacuum and A button; a small
program of ours put Luigi in the room and moved him about):

- Both curtains opened, and the ghost reacted.
- Nana's table released the yarn. In three fights every one of the nine aimed throws hit. In
  earlier tries with bad aim, one miss ended the round.
- Three billiard balls were caught and hit Slim Bankshot.
- The equipment hit Biff Atlas three times, each time while it swung away from Luigi.
- In the Clockwork Room, one or two running toys did nothing. The third woke the soldiers, in
  each of the three runs in which all three were going. Each toy ran for about 1,200 frames, at
  30 frames per second.

The crystal ball was tested for [Mario's lost things](Marios-Lost-Things.md). The instruments
were tested for [Melody's quiz](Melodys-Quiz.md). The rocking horse, the toy aircraft and the last table are read
from code and data.
