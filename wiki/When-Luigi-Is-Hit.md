# When Luigi is hit

A hit does more than cost HP. The game knows eight kinds, from a hit he hardly notices to a double flip through the air.

## The kinds

| Kind | What happens | Out of action | Who does it |
|---|---|---|---|
| 0 | loses HP, with no reaction of its own | no | [fake doors](Fake-Doors.md) |
| 1 | a cry of pain | no | [fire, water and ice](Burning-Soaked-Frozen.md), bombs, a ghost that jumps on his back |
| 2 | a cry, and he flinches | hardly | **nothing** |
| 3 | **a step back** | 1.3 seconds | bumping into a ghost, Chauncey's balls, Bogmire's shadows, small Boos of Boolossus |
| 4 | he jumps with a scream | 1.8 seconds | **nothing** |
| 5 | **one flip** | 3 seconds | the punch of a Gold Ghost, the shockwave of a Blue Twirler, Chauncey and his rocking horses, Bowser, his bombs |
| 6 | **two flips** | 3 seconds | the uppercut of a Purple Puncher, spears, Clockwork Soldiers, Biff Atlas, Boolossus, [furniture](Furniture-That-Hits-Back.md) |
| 7 | **he slips** | 3 seconds | banana peels |

**Kinds 2 and 4 seem to be left over.** We looked at every place in the code that hits Luigi, and none asks for them. They still work when
our program sends them. With kinds 0 and 1, whatever caused the hit adds a movement of its own: he burns, freezes or struggles.

"Out of action" includes the 12 frames in which he takes the
vacuum out again. The damage does not depend on the kind: see [how ghosts attack](How-Ghosts-Attack.md).

## Safe for a while

After a hit, nothing can hurt Luigi for a time:

- **2.5 seconds** after kinds 2 and 3,
- **4 seconds** after all the others.

**The clock waits until he can act again.** So after a flip you have the full four seconds on your feet: use them to get away.

What this protects him from, and the one ghost it does not stop, is on [When nothing can hurt Luigi](When-Nothing-Can-Hurt-Luigi.md).

**A hit also empties the vacuum.** From a flinch upwards, every ghost on it comes free: see
[several ghosts at once](Several-Ghosts-at-Once.md#one-hit-frees-them-all).

## How far he flies

He is thrown away from whatever hit him. In the open that is about 100 units for a step back, 270 for one flip and 520 for two. A wall in
the way stops the flight; in a double flip he bounces off it with a second cry.

Slipping is different in one more way: the HP are gone only once he lands.

## What was tested

In an emulator, with the USA version. Our program hit Luigi with 5 HP of each kind in the Foyer, once from the front and once from behind,
while he carried the vacuum. We noted his HP, the movements, the distance and the safe time.

- From the front, a wall stopped him after 90 units, so the distances come from the hits from behind.
- For kinds 4 to 7 the safe time was still running when we stopped after 5 seconds. Its length is the value the game set.
- Who uses which kind is read from the code and the attack files. Only the elements, the furniture and a fake door were also played.

**Where this comes from:** `Player_ApplyHitDamage` (`0x800B9124`), `Player_InvincibleFrames` (120), `Player_StrongHitInvincibleFrames`
(75), `EnAttackBase_GetHitKind` with `EnAttackBase_HitKindMap`, `mAttackType` in the attack files such as `enatkpunch.prm`, and
`EnThought_SendHitDamageToPlayer`.
