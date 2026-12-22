# Vacuum and damage

## Draining a ghost

A ghost only loses HP while the pull is roughly *away* from it. How far off the
line you may be depends on the ghost.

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

In the USA version Luigi loses twice as much HP in the hidden mansion. The
Japanese version has no such rule. See [Hidden Mansion](Hidden-Mansion.md).

Every hit also makes him drop coins: one for every 2 HP lost, rounded down. A hit of
20 HP costs 10 coins. You can pick them up again.

**Where this comes from:** `VacLink_DrainEnemyHp` (`0x80081BCC`),
`VacLink_UpdateGeometry` (`0x80081834`), `EnHeartItem_SetupAmount`
(`0x800D1458`), `Player_HasCoinsForDoubleHeart` (`0x800E70BC`),
`Player_SubtractHp` (`0x800B968C`), `Player_SetHp` (`0x800B9488`, the dropped coins;
also measured in an emulator).
