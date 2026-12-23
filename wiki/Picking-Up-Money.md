# Picking up money

What happens to coins and bills between the moment they fly out and the moment Luigi has them. How much there is and where it comes
from is on [treasure and rank](Treasure-and-Rank.md) and [chests and furniture](Chests-and-Furniture.md).

## How long it stays

| | Stays for |
|---|---|
| Coins and bills from chests and furniture | 16 seconds |
| Sapphires, emeralds, rubies, diamonds and gold bars | 16 seconds |
| **Coins Luigi drops when he is hurt** | **5 seconds** |
| **Pearls and gold diamonds** | **30 seconds** |
| [Coins lying on the floor](Chests-and-Furniture.md#coins-on-the-floor) | for ever |

Everything flickers for the last second and a half before it vanishes. So a gold diamond waits almost twice as long as a ruby, and if a chest
throws out pearls together with other things, the pearls can wait.

**The clock of a coin stops while the vacuum pulls it.** So a coin that is already moving toward the nozzle does not vanish on the
way. It goes on counting if the coin slips out of the pull.

## Two ways to get it

- **The vacuum.** It works on a coin or bill only when that has been out for one second. A coin counts once it is within 25 units of the
  nozzle.
- **Walking into it.** Luigi needs no vacuum, and the controller [does not shake](Rumble.md). Touching a coin works after a sixth of a second, and it is enough to come within 60 units,
  the distance he runs in three frames. The coin must not lie lower than his feet or more than 200 units above them.

So right after he has been hurt, running over the coins is faster than vacuuming them: the vacuum loses one of the five seconds.

**Gems, pearls and gold bars** hop out and roll away first. The vacuum ignores them for three seconds. Touching them works after one second,
from about 35 units, so Luigi has to get closer than to a coin.

## Coins and bills move differently

| | Coin | Bill |
|---|---|---|
| Falls | fast | slowly, fluttering to a new side every 3 frames |
| Speed it keeps in the air each frame | 99 % | about a third |
| On the floor | bounces, keeping three quarters of its speed, then rolls and tips over | stays where it lands |
| Shrinks before the nozzle from | 100 units | 150 units |

A coin that hits something makes a sound only if it is fast enough.

## The limit

The game has 200 coins and 35 groups of coins, and no more. A group is what falls out of one thing at one time. If a new one does not
fit any more, nothing appears. That is hard to reach: the largest chests hold far less, and coins are gone after 16 seconds.

## What was tested

In an emulator, with the USA version. Our program made the coins appear with the game's own routine.

- Ten coins with the usual time were gone after 481 frames, 16 seconds. They began to flicker 46 frames before the end.
- We took 20, 10 and 3 HP from Luigi. He dropped 10, 5 and 1 coins, and each time they were gone after 152 frames, 5 seconds.
- Coins 250 and 350 units in front of the nozzle were pulled in. For two coins farther away, which the vacuum only dragged for a moment,
  the clock stood still for just that time.
- Luigi walked into a coin three times. He got it at 48 to 53 units.
- Twelve bills with the usual time were gone after 481 frames too. Dropped side by side, a coin fell 200 units in less than
  half a second, a bill in two seconds.
- A ruby and a gold bar began to flicker after 14 seconds, a pearl and a gold diamond after 28.
- Luigi walked into six kinds: a ruby, an emerald, a gold diamond, a gold bar, a small and a medium pearl. He got each between 36 and 18
  units away. An emerald that he touched all the time was his after 31 frames.
- The vacuum pulled in a ruby, a sapphire, an emerald, a gold bar and a small, medium and large pearl.
- The limit and the bouncing are read from the code only.

The Japanese version has the same code and the same numbers for all of this.

**Where this comes from:** `CoinManager_Update` (`0x80156E1C`), `CoinManager_UpdatePiece` (`0x80157030`),
`CoinManager_CheckPlayerTouch` (`0x80158454`), `MoneyGroup_UpdateExpireBlink` (`0x801527B0`), `BillManager_UpdatePiece` with its
constants from `0x804D65D0`, `CoinManager_InitPools` (`0x80158BA8`, the limits), and the callers of `Money_SpawnGroup`
(`0x801589A8`): `Furniture_DropItem` and `TreasureDrop_SpawnCoins` ask for 480 frames, `Player_HandleMessage` for 150. For gems `EnFiniteItem_Ctor` (`0x800D0ED4`) sets 480 frames; `EnJewel_LoadParams`,
`EnGold_LoadParams` and `EnPearl_LoadParams` read a longer time from a file for object 202 (`rdiamond`) and the pearls only.
