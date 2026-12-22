# Treasure and rank

Where the fixed treasure lies is on the [chests and furniture](Chests-and-Furniture.md)
page.

## What each item is worth

At the end the game multiplies twelve counters by fixed values:

| Item (internal name) | Value in G |
|---|---|
| Coin | 5,000 |
| Bill | 20,000 |
| Gold bar (`gold`) | 100,000 |
| Small pearl (`spearl`) | 50,000 |
| Medium pearl (`mpearl`) | 100,000 |
| Large pearl (`lpearl`) | 1,000,000 |
| Sapphire (`sapphire`) | 500,000 |
| Emerald (`emerald`) | 800,000 |
| Ruby (`ruby`) | 1,000,000 |
| Diamond (`diamond`) | 2,000,000 |
| `rdiamond` | 20,000,000 |
| `cdiamond` and `crown` (one shared counter) | 5,000 |

## Rank

| Rank | Money needed |
|---|---|
| A | 100,000,000 |
| B | 70,000,000 |
| C | 60,000,000 |
| D | 50,000,000 |
| E | 40,000,000 |
| F | 20,000,000 |
| G | 5,000,000 |
| H | anything above 0 |

Reaching the number exactly is enough. Some guides are off by 1 G here (they start
rank C at 60,000,001, for example), but the code only asks whether the money is
*less than* the limit.

The code works with numbers 1 to 8. The letters are matched to them from the
guides and the eight rank pictures on the disc. Guides also say the European
version asks for 150,000,000 for rank A; that version has not been checked here.

## Blue ghosts and gold mice

These drop a fixed set of treasure (table `iyapootable`). There are 15 blue
ghosts (`iyapoo1` to `15`) and 10 gold mice (`goldrat0` to `9`), and each group
repeats the same five sets. Blue ghosts can be [missed for good](Ordinary-Ghosts.md#speedy-spirits). How to find the mice is explained in
[Mice, bats and flying things](Mice-Bats-and-Flying-Things.md#gold-mice).

| Blue ghosts | Coins | Bills | Extra | Worth |
|---|---|---|---|---|
| 1, 6, 11 | 20 | 10 | 2 gold bars | 500,000 |
| 2, 7, 12 | 20 | 5 | 1 sapphire | 700,000 |
| 3, 8, 13 | 20 | 5 | 1 emerald | 1,000,000 |
| 4, 9, 14 | 20 | 5 | 1 ruby | 1,200,000 |
| 5, 10, 15 | 20 | 30 | | 700,000 |

| Gold mice | Coins | Bills | Extra | Worth |
|---|---|---|---|---|
| 0, 5 | 30 | 15 | 2 gold bars | 650,000 |
| 1, 6 | 30 | 10 | 1 sapphire | 850,000 |
| 2, 7 | 30 | 10 | 1 emerald | 1,150,000 |
| 3, 8 | 30 | 10 | 1 ruby | 1,350,000 |
| 4, 9 | 30 | 40 | | 950,000 |

**Where this comes from:** `AccountTally_CalcTreasureValue` (`0x8004D688`), the
pickup code in `Player_HandleMessage`, `Rank_CalcFromMoney` (`0x8000D0AC`) and
`Rank_MoneyThresholds` (`0x8020BE00`). The limits are the same in both versions.
