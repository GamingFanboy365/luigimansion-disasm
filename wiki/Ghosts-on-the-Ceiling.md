# Ghosts on the ceiling

Two ghosts wait above Luigi's head: the **Purple Bomber** (`tenjyo`) and the **Ceiling Surprise** (`tenjyo2`). Their file name is
Japanese for "ceiling". Both have 0 HP, and both share one body plan and one set of moves. Only the attack is different.

## What they do

| | Purple Bomber | Ceiling Surprise |
|---|---|---|
| Comes out when | the flashlight points away and Luigi is within 550 units | the same |
| Attack | drops a [small bomb](Items-and-Hazards.md#bombs), 5 HP | only mocks him, no damage |
| Time out in the open | about 5½ seconds | about 4 seconds |
| Comes again after | 9 seconds at the earliest | 8 seconds at the earliest |
| Leaves behind | a small heart, 1 time in 5 | [a small heart, always](What-Ghosts-Leave-Behind.md) |

They vanish by themselves and come out again, as often as Luigi gives them the chance.

**Stand back.** The falling bomb hits about one second after the attack begins. If it misses, it lies there and explodes after two.

| Distance from the spot below the ghost | Hit by the falling bomb |
|---|---|
| 140 units | every time |
| 200 to 210 units | 4 of 17 |
| 250 to 330 units | 0 of 58 |

In two of those last 58 Luigi lost 5 HP a little over two seconds after the drop began. That was probably the explosion, so keep
moving away.

## How to catch one

1. Turn the light off, or point it away, until the ghost comes down.
2. Light it up while it is mocking Luigi. It hangs high, about 400 units above the floor, so tilt the light up steeply.
3. After about 20 frames (0.7 seconds) in the light it is stunned. Start the vacuum.
4. With 0 HP it cannot fight back. It was in the vacuum about 2 seconds after the vacuum took hold.

Most ghosts [ignore the light while they attack](How-Ghosts-Attack.md#before-and-after). These two do not: their attack is the best
moment. The vacuum alone, without the light, did nothing in our tests.

A caught one stays away until Luigi has been [far enough away](Hallways.md#when-the-game-rolls-the-dice). Then it can hang there again.

## Where they are

- **Hallways:** listed one by one on [the hallway page](Hallways.md). In normal play each is there with a chance of 33 %, in the
  blackout with 50 %, and some always.
- **Rooms:** three Purple Bombers and a Ceiling Surprise in the Courtyard, one Ceiling Surprise at the Bottom of the Well, one
  Purple Bomber in the Sealed Room, and three painted ones in [The Artist's Studio](The-Artists-Studio.md).

## Two that never come

The blackout list puts two Ceiling Surprises in hallway 54, on the third floor. **They never appear.**

Ghosts in the lists belong to a group, and something in the room has to call that group. Every other group of the blackout list has
a name that ends in `t`, such as `18_1t`, and is called by that name. These two belong to `54_1`, without the `t`, and nothing in
the blackout lists calls a group for hallway 54. So the game puts both on its waiting list and leaves them there. It is the same on
the Japanese disc.

We called the group by hand, and both ghosts hung from the ceiling right where the list puts them.

## What was tested

In an emulator, with the USA version. Our program moved Luigi, turned him and worked the light and the vacuum.

| Chance in the list | There / entries | |
|---|---|---|
| 33 % (normal, hallways 6, 18, 43, 53, 62) | 227 of 655 | 35 % |
| 50 % (blackout, hallways 6, 26, 29, 43, 44, 64) | 287 of 606 | 47 % |
| always (blackout, hallways 6, 18, 53) | 212 of 212 | |
| always (blackout, hallway 54) | 0 of 54 | see above |

- **One riddle is left.** When Luigi was brought to hallway 18 straight from the Balcony, its Ceiling Surprise was there only 15 times
  in 333. From three other places it was there 55 times in 158, as expected. We don't know why. The table counts only the other
  places.
- We caught six Ceiling Surprises and one Purple Bomber in hallway 18, and more Purple Bombers in the studio.
- After three of the Ceiling Surprises we looked for the heart, and it was there each time.
- Bombs were counted in hallways 6, 18, 26 and 53. The larger distances were only tried in hallway 18, where bats also bite: HP lost
  at any other moment was not counted as a bomb.

**Where this comes from:** `tenjyo.prm`, `tenjyo2.prm`, `enemyinfo`, `teidenenemyinfo` and `teidenobserverinfo` in `Map/map2.szp`;
`EnAtkKage_ThrowBomb` (`0x800E0308`), `EnManager_AddCharacterEntry` (`0x800E4A80`) and `EnManager_CreateByCreateName`
(`0x800E5E78`, which calls a group).
