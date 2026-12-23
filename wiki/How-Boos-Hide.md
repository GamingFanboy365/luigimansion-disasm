# How Boos hide

Every [Boo](Boos.md) sits in a piece of furniture. Next to it, in the same room, there is always a fake.

## Before you come in

While Luigi is next door, the game loads the room and lets the Boo choose a hiding place. It chooses at random, but some places are
more likely than others. Only one can hide in each piece.

**Every Boo brings a fake.** It sits in another piece of the same room. For each Boo the game decides once whether the fake is a ball or a
bomb, with an even chance. In three starts we counted 15, 20 and 25 balls among the 35 fakes.

## Knocking

| The room is | What a knock does |
|---|---|
| dark | nothing. The Boo stays where it is |
| lit | about one second later, whoever was inside comes out |

- **The Boo** comes out. If it gets away, it can hide in the same room again. In our test it was back in a desk about 2 seconds later,
  because Luigi did nothing.
- **The fake** comes out as a [ball or a bomb](#the-ball-and-the-bomb). It works only once: after that, the room has no fake.
- **If you leave the room within that second,** nothing comes out.
- **While a Boo is out,** and for 2 seconds after, nobody else comes out. A knock on the fake then only sends it to another piece. In our test
  it jumped from `drt12` to a `desk`.
- **Under a cloth** a Boo is safe from knocking, see [tablecloths and sheets](Tablecloths-and-Sheets.md).

## The ball and the bomb

Both pop up out of the furniture 30 frames after the knock, in an arc.

- **The bomb** is the [normal kind](Items-and-Hazards.md#bombs), so it explodes after about a second. In our test it flew away to the side and
  went off about 250 units from Luigi. He just stood where he had knocked, and lost no HP.
- **The ball does nothing.** Luigi can stand right next to it without losing HP. It bounces and then stays where it is: we watched one lie on the floor for two and a half minutes. It
  often ends up on top of the furniture, where he can't reach it.
- **The vacuum can move the ball.** In one test it shot away during the pull and ended up more than 700 units from where it had been. The code builds it from
  the same parts as the ball in the [fight with Chauncey](Boss-Fights.md). Whether Luigi can catch and throw this one too, we did not find out.

## The Boo moves, the fake doesn't

**In a lit room, the Boo changes its place every 30 seconds.** A sound gives it away. It happens on its own, however quietly you
search, and it always picks a different piece. So the piece you have just checked can have a Boo in it half a minute later.

The fake never does this. In our test in the Billiards Room, the Boo moved 7 times in 200 seconds, and the fake stayed in its desk the whole time.

That helps with the [radar](Game-Boy-Horror.md#boo-radar), which reacts to both. If you hear the sound and the radar still points to the same piece, it is
probably the fake.

**One Boo can't move:** the Artist's Studio has only two hiding places. The Boo sits in one and the fake in the other.

In the dark, both stay put.

## Where to knock first

"Best places" are the most likely ones, by their names in the game. The chance is for one such piece, as long as all places are free.

| Room | Boo | Hiding places | Best places | Chance each |
|---|---|---|---|---|
| Butler's Room | PeekaBoo | 4 | `ota1` | 57 % |
| Hidden Room | GumBoo | 5 | all the same | 20 % |
| Fortune-teller's Room | Booigi | 4 | 2 x `otana2` | 40 % |
| Mirror Room | Kung Boo | 5 | `obox` | 44 % |
| Laundry Room | Boogie | 4 | `tana5_2` | 50 % |
| Kitchen | Booligan | 4 | `desk8_1` | 40 % |
| Dining Room | Boodacious | 10 | 2 x `isu9`, `isu9_1`, 2 x `tans` | 13 % |
| Ball Room | Boo La La | 5 | 4 x `isu10` | 22 % |
| Billiards Room | Boohoo | 4 | `desk12_2` | 40 % |
| Projection Room | ShamBoo | 4 | `tana` | 44 % |
| Storage Room | GameBoo | 7 | all the same | 14 % |
| Conservatory | Boomeo | 9 | `otana1` | 31 % |
| Rec Room | Booregard | 4 | `ohiki1` | 40 % |
| Nursery | TurBoo | 6 | `tana`, `tuku24`, `bed24` | 22 % |
| The Twins' Room | Booris | 5 | `desk25`, `tana` | 29 % |
| Sitting Room | Boolivia | 4 | `tana1`, `tuku27_1` | 33 % |
| Guest Room | Boonita | 4 | `bed28_1`, `dres28_1`, `suiso1` | 29 % |
| Master Bedroom | Boolicious | 4 | all the same | 25 % |
| Study | TaBoo | 4 | `desk34_2`, `bin34_1` | 33 % |
| Parlor | BamBoo | 5 | `desk35_2` | 36 % |
| Wardrobe Room | GameBoo Advance | 4 | all the same | 25 % |
| Anteroom | Bootha | 3 | all the same | 33 % |
| Astral Hall | Boonswoggle | 7 | 2 x `ohiki1` | 29 % |
| Nana's Room | LimBooger | 4 | `otan01` | 40 % |
| Tea Room | Mr. Boojangles | 11 | `ohako1`, `oto1`, `oais` | 22 % |
| Armory | UnderBoo | 8 | all the same | 12 % |
| Telephone Room | Boomerang | 6 | `a_tabl_1` | 29 % |
| Safari Room | Little Boo Peep | 3 | `o_isu` | 50 % |
| Ceramics Studio | TamBoorine | 7 | all the same | 14 % |
| Clockwork Room | Booscaster | 11 | 2 x `o_nin`, `otebl1` | 18 % |
| The Artist's Studio | Bootique | 2 | all the same | 50 % |
| Cold Storage | Boolderdash | 6 | 2 x `a_wbox_1`, 2 x `a_drum_1` | 20 % |
| Cellar | Booripedes | 10 | 2 x `a_barr_1` | 17 % |
| Pipe Room | Booffant | 3 | all the same | 33 % |
| Breaker Room | Boo B. Hatch | 13 | `a_tabl_1` | 14 % |

This is only where each Boo starts. A Boo that fled hides by the same rules in its new room. The two washrooms
and the two bathrooms have no Boo of their own, but they have hiding places too.

## What was tested

In an emulator, with the USA version, all in the Billiards Room: the choice of the place (400 times), the moves in the light and in the dark, and
knocking on the Boo and the fake. We switched the light with a small program of ours, and put Luigi into the rooms.
The knocks on the Boo were set off by the program too, and whether it came out we read from the game's own list of Boos. The knocks on the fake
were real presses of A, at least ten with a ball and one with a bomb.

Only read from the code: leaving within the second, the sound, the Boo that can't move, and what happens to a Boo's fake when the Boo is caught (it goes away too).

**Where this comes from:** `TelesaManager_LoadTelesaEntries` (`800C417C`), `TelesaManager_PickDecoyType` (`800C432C`),
`TelesaRecord_PickRandomFurniture` (`800C4854`), `TelesaManager_ShuffleHiddenInPlayerRoom` (`800C4240`),
`TelesaManager_RequestReleaseFromFurniture` (`800C3C20`), `Furniture_ReleaseHiddenTelesa` (`80031C28`); `mReplaceFrame`, `mBallAppear` and
`mBombAppear` in `telesamanager.prm`; `telesa_hide` in `furnitureinfo`. The game's word for a Boo is `telesa`.
