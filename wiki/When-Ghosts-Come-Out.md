# When ghosts come out

Most [ordinary ghosts](Ordinary-Ghosts.md) are already in the room when Luigi walks in. They are invisible and
wait. Each one has a rule that says when it may show itself. The game knows 20 rules, but the
mansion's two ghost tables use only four of them.

| Rule | The ghost comes out when | Who |
|---|---|---|
| 8 | the flashlight points away from it, and Luigi is at least 100 units away | most ghosts |
| 6 | the same, but Luigi may be at most 550 units away | nearly every Purple Bomber and Ceiling Surprise |
| 17 | Luigi disturbs one particular object | ghosts hiding in furniture, see below |
| 2 | at once | the painted ghosts in [the Artist's Studio](The-Artists-Studio.md), the Sitting Room, possessed objects and fake doors |

**In a lit room, no hidden ghost comes out,** whatever its rule.

## Turn the light away

Ghosts seem to appear behind Luigi's back. What the game really checks is where his **flashlight** points,
not which way his body faces. The light does not even have to be on.

- **Standing still is enough.** Luigi looks around when he has nothing to do, and the flashlight swings with him.
  In our test he faced a Bowling Ghost the whole time. It came out each time the flashlight swung aside.
- **To lure a ghost,** turn away from the dark corner, then turn back with the light.
- **Too close does not work.** We put Luigi exactly on the spot of a hidden Purple Puncher, in two rooms. In 40 seconds it
  did not come out once. From 250 units away it came out at once.
- **Too far does not work either.** Most ghosts look 900 units far, a Garbage Can Ghost 1,300 and a Bowling Ghost 2,100.

## Ghosts in furniture

These come out when Luigi shakes the right object loose, the same as for getting an item out of it. A knock with the
A button does it. Beds, chairs and other plain furniture also react to the vacuum, and the deer head, which hangs on
the wall, reacts only to the vacuum. Where the flashlight points plays no part in it.

| Room | Object | Who comes out |
|---|---|---|
| Graveyard | the tombstone `a_tomb_2` in front of the big one | three Mr. Bones at once |
| Telephone Room | two old boxes (`oldbox`) | a Mr. Bones each |
| Sealed Room | box (`boxb`) | Gold Ghost, Purple Puncher, Blue Twirler and Purple Bomber, all at once |
| Armory | four of the suits of armor (`yoroi3`) | Gold Ghost, Garbage Can Ghost, Grabbing Ghost and Blue Twirler, one each |
| Armory | two boxes (`trsbx1`) | a Purple Puncher each |
| Hidden Room | four boxes (`obox1`, `obox2`) | a Flash each |
| Cellar | two barrels (`a_barr_1`) | a Purple Puncher each |
| Kitchen | fridge (`reizo`) | a Flash |
| Safari Room | deer head (`o_sika`) | a Blue Blaze |
| Washroom (2F) | `bank` | a Temper Terror |
| Wardrobe Room | one of the two `chest1`; the other hides a Speedy Spirit | a Gold Ghost |

The 15 [Speedy Spirits](Ordinary-Ghosts.md#speedy-spirits) hide the same way. Once the Graveyard is lit, its
tombstone does nothing: we searched it and the three stayed hidden.

## Ghosts that may not be there

In the hallways, chance decides whether a ghost is there at all. The game rolls again each time Luigi walks in.

| | Normal | Blackout |
|---|---|---|
| Bowling Ghost | 33 % | 50 %, but always there in corridors 49 and 58 |
| Purple Bomber, Ceiling Surprise | 33 % in the hallways, always in the rooms | 50 % or always |

We walked into two hallways 273 times. The Bowling Ghost was there 79 times, which is 29 %.

## What was tested

In an emulator, with the USA version. Our program moved Luigi around; the searching and the waiting are the
game's own.

- We saw ghosts come out by rule 8 31 times. In 27 cases the flashlight pointed away when we read it. In the other 4 it
  had already swung back; we think our reading came a few frames late, but did not prove it.
- In the Graveyard and at one box of the Telephone Room, Mr. Bones came out right after the search.
- The rest is from the code and the tables: rules 2 and 6, the ranges, the vacuum and the other furniture.

**Where this comes from:** `cond_type`, `access_name` and `appear_percent` in the tables `enemyinfo` and
`teidenenemyinfo` in `Map/map2.szp`, and `access_name` in `furnitureinfo`. The code is
`EnCondStrategies_GetStrategyId` (`0x800E4410`), `EnFindPlayer_ExecState` (`0x800D8DA4`),
`EnThought_FindPlayerInEyesight` (`0x800C0D98`, with `mEyesight` from each ghost's parameter file),
`Player_IsPosBehind` (`0x800E71D4`), `CondAccess_ExecState` (`0x800DD2A0`), `Furniture_WasAccessed` (`0x800321F0`, set by `Furniture_DropItem`) and `EnGhostA_ExecSearch` (`0x800C8068`).
