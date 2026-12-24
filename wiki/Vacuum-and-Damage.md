# Vacuum and damage

## Draining a ghost

A ghost only loses HP while the pull is roughly *away* from it. How far off the
line you may be depends on the ghost; see [pulling the right way](#pulling-the-right-way).

| Time spent pulling the right way | Normal mansion | Hidden mansion |
|---|---|---|
| First 10 frames | 1 HP every 2 frames | 1 HP every frame |
| After that | 1 HP every 10 frames | 1 HP every 10 frames |

So the start of each pull does most of the damage: about 5 HP in ten frames
(10 in the hidden mansion), then one HP every ten frames. The ten-frame count
starts again as soon as the pull stops pointing the right way. Nothing is
drained while the ghost plays its shock motion (`BIRIBIRI`), which also resets
the count.

[Boos](Boos.md) are different: they lose HP at a steady rate that depends on the light.

We measured this in an emulator with [Chauncey](Boss-Fights.md) as the ghost, in both
mansions, and it matched to within a frame or two.

## Pulling the right way

Each ghost has an angle in its settings (`mEffectiveDeg`). Imagine a slice of a circle
that points straight away from the ghost. While the stick is inside the slice, the ghost
loses HP. Outside it, nothing happens.

| Slice | How far off you may be | Portrait ghosts and bosses | Ordinary ghosts |
|---|---|---|---|
| 60° | 30° to either side | Slim Bankshot, Sue Pea, Jarvis | Blue Twirler |
| 80° | 40° | Mr. Luggs, Nana, Biff Atlas, Clockwork Soldiers, Bogmire | |
| 90° | 45° | Lydia, Melody Pianissima, Vincent Van Gore | Purple Puncher, Flash, Grabbing Ghosts, Mirror and Cinema Ghosts, Bowling Ghost |
| 100° | 50° | Sir Weston | Speedy Spirits |
| 120° | 60° | Neville, Henry and Orville, The Floating Whirlindas, Miss Petunia, Shivers, Spooky, Uncle Grimmly, Chauncey | Gold Ghost, Temper Terror, Blue Blaze, Ghost Guys, Garbage Can Ghost, Mr. Bones |
| 180° | 90° | Madame Clairvoya | |

The second dancer of The Floating Whirlindas has settings of its own (`dancer2`), with 60°.

So Slim Bankshot and Sue Pea need the most careful aim, and with Madame Clairvoya nearly any pull
that is not toward her will do.

Push the stick all the way. A half push counts as less, so the slice gets narrower. [How far you press R](How-Far-to-Press-R.md)
makes no difference here. You can use either stick: with a ghost on the vacuum, [the C-stick pulls too](Controls.md#with-a-ghost-on-the-vacuum-both-sticks-pull).

### Letting go on purpose

The first 10 frames of a pull drain 1 HP every 2 frames, and after that it is only 1 HP every 10 frames. The count starts again whenever the pull stops.
So letting go of the stick for a moment brings the fast part back. We tried it on the [Clockwork Soldiers](The-Clockwork-Soldiers.md):

| How we pulled | Best single pull |
|---|---|
| the stick held all the time | 100 HP down to 13 in 525 frames |
| 10 frames of pull, then 2 frames let go, again and again | 100 HP down to 0 in 254 frames (8.5 seconds) |

That is 5 HP every 12 frames. It needs good aim, though. Over three whole fights, with all the shots and the misses, the two ways came out almost the same: about 10 to 13 HP for every
100 frames of pulling.

## How a ghost gets away

The game counts slips. It is a slip when the ghost drags Luigi toward it while you are
neither pulling the right way nor walking toward the ghost yourself. **On the tenth slip the
ghost breaks free.** One long drag is one slip, and pulling well again does not
take slips off the count. Only a new catch starts from zero.

The first second of a catch does not count. The ghost jerks away then, and that is free.

So a big catch is less about strength than about following the ghost quickly each time it
turns. The ghost keeps its lost HP when it gets away.

A hit from another ghost also frees it: see [several ghosts at once](Several-Ghosts-at-Once.md).

**What was tested:** we held Lydia, Spooky and Slim Bankshot with the vacuum in an emulator (USA version) and
turned the stick slowly from side to side, reading the game's own numbers in every frame. HP
only fell inside the slice, and the edges were where the table says: 45°, 60° and 30°, within
about a degree and a half. In four catches the ghost broke free, each time on the tenth slip.

## Hearts

| Heart | Heals |
|---|---|
| `sheart` | 10, or 20 when you carry enough coins |
| the larger kind | 50 |

"Enough coins" is the number of coins, not money:

| | Japan | USA |
|---|---|---|
| Normal mansion | 100 | 200 |
| Hidden mansion | 100 | 400 |

## Damage to Luigi

**A ghost on the vacuum** costs him 15 HP a second while it drags him and you do nothing with the stick:
see [Dragged by a ghost](Dragged-by-a-Ghost.md).

How he falls and how long he is safe afterwards is on [When Luigi is hit](When-Luigi-Is-Hit.md).

In the USA version Luigi loses twice as much HP in the hidden mansion. The
Japanese version has no such rule. See [Hidden Mansion](Hidden-Mansion.md).

Every hit also makes him drop coins: one for every 2 HP lost, rounded down. A hit of
20 HP costs 10 coins. You can pick them up again, but they vanish after 5 seconds; see [Picking up money](Picking-Up-Money.md).

**Where this comes from:** `mEffectiveDeg` in the ghosts' parameter files (the same in both versions),
`VacLink_OpposedPullsToRelease` (`0x804D203C`), `VacLink_KickFrames` (`0x804D2034`),
`VacLink_DrainEnemyHp` (`0x80081BCC`),
`VacLink_UpdateGeometry` (`0x80081834`), `EnHeartItem_SetupAmount`
(`0x800D1458`), `Player_HasCoinsForDoubleHeart` (`0x800E70BC`),
`Player_SubtractHp` (`0x800B9680`), `Player_SetHp` (`0x800B9488`, the dropped coins;
also measured in an emulator).
