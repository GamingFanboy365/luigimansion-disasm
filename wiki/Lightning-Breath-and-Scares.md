# Lightning, breath and scares

Small things that set the mood: the lightning outside, Luigi's breath in dark rooms, the dust, and the fright he
gets when a ghost appears.

## Lightning

Every room has a lightning setting. Three values switch it on, and they mainly differ in where the flash comes from. 0
means no lightning at all.

| Setting | Rooms |
|---|---|
| 2 | Butler's Room, Foyer, Fortune-teller's Room, Courtyard, Nursery, The Twins' Room, Sitting Room, Guest Room, Armory, Telephone Room, Safari Room, Balcony, room 60 |
| 3 | Laundry Room, Kitchen, Boneyard, Graveyard, both Bathrooms, Conservatory, Master Bedroom, Nana's Room |
| 4 | Ball Room, Rec Room, Tea Room |
| 0 | all the others |

- **It is pure chance.** Thirty times a second the game rolls for a flash, and 1 roll in 500 wins. That is one about
  every 17 seconds on average, but two can also follow each other closely.
- **A flash runs for 110 frames,** a little under 4 seconds, with thunder. No new one can start during that time.
- **The room's lights don't matter.** It flashes in lit rooms too.
- **It is only for show.** These flashes don't hurt Luigi or the ghosts.

Some scenes, such as the start of the [blackout](Areas-and-Blackout.md), and
[one of the bosses](Boss-Fights.md) make their own lightning at a chosen spot.

## Luigi's breath

Each frame, the game works out how strong Luigi's breath is. In a room without light the strength is normally 2, and as soon
as the light is on it is 0. So his breath belongs to the dark, not to cold rooms: the Cold Storage has no
rule of its own.

The moment he breathes out is stored in the animation, for example when he stands still. A few animations set their own
strength, from 0 to 3.

## The fright

When a ghost appears with the animation `APPEAR2`, it sends Luigi a scare. He is startled if all of this is
true:

- the ghost is less than 800 units away,
- it is inside the picture on the screen,
- Luigi has HP left and is not in one of the moves that ignore hits.

He then can't do anything else for 28 frames, about a second. It costs no HP. Which way Luigi faces plays no part: a ghost
behind his back scares him as well, as long as the player can see it. A ghost outside the picture never does. Only the
[missing crouch](Luigis-Moves.md#the-missing-crouch) would protect him.

## Dust

Each room also has a dust level. It sets how much dust the vacuum stirs up. The Cellar also has
[heaps of dust](Dust.md) that block the way.

| Level | Rooms |
|---|---|
| 0 | Observatory, Cold Storage |
| 1 | Hidden Room, Boneyard, Graveyard, Courtyard, Sealed Room, Balcony, corridor 37, room 60 |
| 3 | Butler's Room, Storage Room, Armory, Telephone Room, Safari Room, Ceramics Studio, Clockwork Room, The Artist's Studio, Cellar, Breaker Room and eight rooms without a name (15, 49, 51, 54, 58, 62, 65, 68) |
| 2 | all the others |

A place inside a room could be made dustier than the rest, up to level 5. The code for this is there, but the mansion's
map has no such place.

## What was tested

In an emulator, with the USA version. Our program put Luigi in the rooms and switched lights on.

- **Lightning:** 14 flashes in 9,089 frames in the Tea Room, most of them with the lights on. The rule predicts 15. In the Parlor and
  the Cellar (setting 0) there was none in 11,690 frames.
- **Breath:** strength 2 in the dark Mirror Room and Fortune-teller's Room, 0 once the Mirror Room was lit. We read the
  number and did not look at the picture.
- **Fright:** we sent the scare from chosen points in two rooms. From 300 units it worked all 8 times, from 790 units
  only from the directions the camera sees, and from 810 and 1,200 units never. The 28 frames were measured too.
- The dust levels and the list of rooms are from the tables and the code.

**Where this comes from:** `Thunder` and `DustLv` in the table `roominfo` in `Map/map2.szp`; `Light_UpdateFrame`
(`0x800168EC`), `RoomInfo_GetThunder` (`0x8002D7C8`), `Player_UpdateBreath` (`0x800B7D78`) with the curves
`Lbreath_timing` and `Lbreath_lv`, `EnAppear_Enterppear2` (`0x800D91C0`), `EnThought_SendScareToPlayer`
(`0x800E7378`), `Player_HandleMessage` (`0x800AEEA8`, message 2, with the distance `Player_NoticeMaxDist`),
`DustlevelMgr_EmitVacuumDust` (`0x8012E350`) and `DustlevelMgr_FindLevelAtPos` (`0x801300B8`).
