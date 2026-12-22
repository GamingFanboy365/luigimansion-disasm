# What ghosts leave behind

When Luigi catches a ghost, the game picks one of 20 cells from a table, and that is what falls to the floor. The table has 16 rows, and
each kind of ghost has its own row.

## When an ordinary ghost is caught

| Ghost | More than 30 HP | 30 HP or less |
|---|---|---|
| nearly all ordinary ghosts | small heart 20 %, nothing 80 % | **small heart 50 %**, nothing 50 % |
| Garbage Can Ghost | money 50 %, small heart 15 %, poison mushroom 5 %, nothing 30 % | **small heart, always** |
| Ceiling Surprise | small heart, always | the same |
| the three Blue Blazes in the Safari Room | small heart, always | the same |
| Mr. Bones, Speedy Spirits, Boos, mice, bats, fake doors | nothing from this table | the same |

"Nearly all" are the Gold Ghost, Purple Puncher, Blue Twirler and their fire, ice and water kinds, all Grabbing Ghosts, all Ghost Guys,
the Bowling Ghost and the Purple Bomber.

So the game quietly helps a Luigi in trouble, and the border is exactly 30 HP. Garbage Can Ghosts are then the best thing he can
meet.

**Two at once.** If two or more ghosts hang on the vacuum when one is caught, the first row does not count. That ghost always
leaves a small heart, whatever Luigi's HP. This works only for the ghosts of the first row, so not for Garbage Can Ghosts.

Speedy Spirits have [their own treasure](Treasure-and-Rank.md#blue-ghosts-and-gold-mice). What a heart is worth is under
[vacuum and damage](Vacuum-and-Damage.md#hearts).

## While the ghost is still on the vacuum

A second table says what falls out during the pull. It has 60 cells, and the game moves on one cell every 30 frames, so once a
second. After the last cell it goes back to the middle, to cell 30. The clock starts when the ghost's first shock is over, and it starts
again from zero with every new catch.

| Ghost | What falls, and when |
|---|---|
| Garbage Can Ghost | a banana every 2 seconds, the first one after 2 seconds |
| most portrait ghosts | see below |

| Seconds into the pull | A portrait ghost drops |
|---|---|
| 9 | poison mushroom |
| 14 | **small heart** |
| 19 | poison mushroom |
| 29 | poison mushroom |
| 34 | **small heart** |
| 39, 49, 54, 59 | poison mushroom |

After that it goes on with a heart at 64 seconds and the mushrooms at 69, 79, 84 and 89, and so on. So a pull shorter than 9
seconds is never bothered by a mushroom.
Pearls come out separately. They are on the page of the [portrait ghosts](Portrait-Ghosts.md).

## Furniture

Furniture uses the same first table, with more rows. They are listed under [chests and furniture](Chests-and-Furniture.md).

## What was tested

In an emulator, with the USA version, we asked the game's own routine to pick from the table, 400 times for each line.

| Row | HP | Small heart | Table says |
|---|---|---|---|
| ordinary ghosts | 100 | 88 of 400 | 20 % |
| ordinary ghosts | 31 | 69 of 400 | 20 % |
| ordinary ghosts | 30 | 202 of 400 | 50 % |
| Garbage Can Ghost | 100 | 67 of 400 | 15 % |
| Garbage Can Ghost | 31 | 69 of 400 | 15 % |
| Garbage Can Ghost | 30 | 400 of 400 | always |

We also caught three Ceiling Surprises with the light and the vacuum, and each left a small heart.

**Two at once:** in a hallway with two Gold Ghosts our program hung them on the vacuum with the game's own routine, took all HP from
one and let the game catch it, with Luigi at 100 HP. With both on the vacuum 24 of 25 catches left a small heart. The one without came before
we recorded whether the second ghost was still held; with that recorded it was 16 of 16. With only one ghost on the vacuum it was 3 of 8.

**During the pull:** we held Lydia and Spooky with the vacuum and gave them their HP back, so that they stayed. Mushrooms fell after 9, 19, 29, 39
and 49 seconds and hearts after 14 and 34, just as in the table. When Spooky broke free and was caught again, the clock began
from zero. A Garbage Can Ghost dropped its bananas every 2 seconds. The others there threw some of their own in between.

What lies after 50 seconds is read from the table.

**Where this comes from:** `itemappeartable` and `itemfishingtable` in `Map/map2.szp`; `mNormalItemTblId` and `mTsuriItemTblId` in each
ghost's parameter file; `EnThought_DropItem` (`0x800E83A0`, with the rule for two), `ItemAppearTable_PickItem` (`0x800E84CC`),
`ItemAppearTable_RemapRowWhenLowHp` (`0x800E85C8`, the 30 HP), `EnBasicTsuri_DropFishingItem` (`0x800CB64C`) and
`ItemFishingTable_GetItem` (`0x800E8658`).
