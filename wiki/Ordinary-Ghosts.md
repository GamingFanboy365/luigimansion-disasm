# Ordinary ghosts

The ghosts without a portrait. The game places them with two tables for the
mansion: one for normal play and one for the blackout.

| Ghost | Internal name | HP | Normal play | Blackout |
|---|---|---|---|---|
| Gold Ghost | `yapoo1` | 10 | Sitting Room, Parlor, Sealed Room, Wardrobe Room, Anteroom, Astral Hall, Armory, The Artist's Studio | Butler's Room, Kitchen, Dining Room, Billiards Room, Conservatory, Nursery, Master Bedroom, Parlor, Anteroom, Telephone Room, Safari Room, Balcony, 1 unnamed place |
| Temper Terror (fire) | `yapoo2` | 10 | Sitting Room, Washroom (42) | Boneyard, Bathroom (20), Sitting Room, Guest Room, Washroom (42) |
| Purple Puncher | `mapoo1` | 20 | Laundry Room, Storage Room, Sealed Room, Anteroom, Armory, The Artist's Studio, Cellar | Fortune-teller's Room, Kitchen, Storage Room, Conservatory, Nursery, Anteroom, Nana's Room, Telephone Room, Balcony |
| Flash (ice) | `mapoo2` | 20 | Hidden Room, Kitchen, 1 unnamed place | Butler's Room |
| Blue Twirler | `mopoo1` | 30 | Sealed Room, Armory, The Artist's Studio | Hidden Room, Fortune-teller's Room, Rec Room, Nursery, Bathroom (45), Telephone Room, Balcony |
| Blue Blaze (water) | `mopoo2` | 30 | Safari Room | Tea Room |
| Grabbing Ghost | `topoo1` | 20 | Laundry Room, Storage Room, Armory, The Artist's Studio, Pipe Room | Washroom (17), Master Bedroom, Study |
| Grabbing Ghost, white | `topoo4` | 10 | Laundry Room, Bathroom (20), Astral Hall, Tea Room, Pipe Room | Hidden Room, Billiards Room, Storage Room, Rec Room, The Twins' Room, Safari Room |
| [Mirror Ghost](Mirrors.md#ghosts-that-only-the-mirror-shows) | `topoo2` | 20 | Mirror Room | Mirror Room |
| Cinema Ghost | `topoo3` | 20 | Projection Room | Projection Room |
| Ghost Guy | `heypo1`, `heypo2` | 20 | Astral Hall, The Artist's Studio | Ball Room, The Twins' Room, Astral Hall |
| Dancing Ghost Guy | `heypo3` to `heypo8` | 20 | Ball Room, 1 unnamed place | - |
| [Garbage Can Ghost](Bananas-and-Bowling-Balls.md) | `banaoba` | 40 | Wardrobe Room, Armory, Safari Room, The Artist's Studio | Laundry Room, Dining Room, Guest Room |
| [Mr. Bones](Mr-Bones.md) | `skul` | 30 | Graveyard, Telephone Room | - |
| [Bowling Ghost](Bananas-and-Bowling-Balls.md#the-bowling-ball) | `putcher1` | 0 | 5 unnamed places | 6 unnamed places |
| Purple Bomber | `tenjyo` | 0 | Courtyard, Sealed Room, The Artist's Studio, 3 unnamed places | 8 unnamed places |
| Ceiling Surprise | `tenjyo2` | 0 | Courtyard, Bottom of the Well, 4 unnamed places | 5 unnamed places, but [in one it never comes](Ghosts-on-the-Ceiling.md#two-that-never-come) |

- "Unnamed places" are mostly hallways; they have a [room number](Rooms.md) but no name.
- The table shows where ghosts are placed, not when or how many appear. That is in
  [How each room lights up](Lighting-Rooms.md) and [Ghosts in the blackout](Blackout-Ghosts.md).

Several of them are the same figure in another color: [One body, many ghosts](One-Body-Many-Ghosts.md).
What each of them does to Luigi is in [How ghosts attack](How-Ghosts-Attack.md), and what falls to the floor when he catches one in
[What ghosts leave behind](What-Ghosts-Leave-Behind.md).

## Light first, then the vacuum

Most ordinary ghosts have to be stunned by the [flashlight](Flashlight.md) before the vacuum can hold them. The light only works
while the ghost is out in the open: floating about, laughing at Luigi or startled. While it
appears, attacks or vanishes, nothing happens. Mr. Bones must also be visible, at least faintly.

**Ghost Guys wear a mask, and the mask comes first.** As long as it is on, the light does nothing at all,
no matter how well you aim.

1. Hold the vacuum on the mask. It shakes, and after about 20 frames (0.7 seconds) without a break it comes off.
2. Now stun the ghost with the light, and catch it as usual.

If the ghost gets away and appears again, it has a new mask. This is also true of the Dancing Ghost Guys in the Ball Room,
and [the Floating Whirlindas](The-Floating-Whirlindas.md) only come once all six of those are caught.

## Fire, water and ice

Three kinds are made of an element, and only one other element works on them:

| Ghost | Element | Weak against |
|---|---|---|
| Temper Terror | fire | water |
| Blue Blaze | water | ice |
| Flash | ice | fire |

This was read from the code: a ghost's `mElement` is
1 for fire, 2 for water and 3 for ice, and `EnGhostA_TryStartSubB` accepts water
against 1, ice against 2 and fire against 3.

The unnamed places are nearly all [hallways](Hallways.md), where each one is listed by number.

## Speedy Spirits

Fifteen blue ghosts (`iyapoo1` to `iyapoo15`) hide in furniture and come out when Luigi [shakes them loose](When-Ghosts-Come-Out.md#ghosts-in-furniture). Each has 10 HP and
drops a [fixed treasure](Treasure-and-Rank.md#blue-ghosts-and-gold-mice).

| Number | Room | Hides in | |
|---|---|---|---|
| 1 | Storage Room | chair (`isu14_1`) |  |
| 2 | Billiards Room | chair (`isu12_2`) |  |
| 3 | Dining Room | chest of drawers (`tans`) |  |
| 4 | Study | chair (`isu34_1`) |  |
| 5 | The Twins' Room | bunk bed (`bed25`) |  |
| 6 | Nana's Room | sofa (`o_sofa1`) |  |
| 7 | Kitchen | `wash` |  |
| 8 | Sealed Room | box (`boxb`) |  |
| 9 | Rec Room | exercise bike (`o_ziten1`) |  |
| 10 | Wardrobe Room | `chest1` |  |
| 11 | Cellar | wooden box (`a_wbox_1`) |  |
| 12 | Breaker Room | table (`a_tabl_1`) |  |
| 13 | Hidden Room | box (`obox1`) | only in the blackout |
| 14 | Conservatory | chair (`o_isu1`) | only in the blackout |
| 15 | Nursery | crib (`bed24`) | only in the blackout |

**There is only one chance,** and [more ways to lose it](Speedy-Spirits.md#when-the-chance-is-gone) than one. Once the room is lit, its Speedy Spirit is gone: in Nana's Room, the Dining Room, the Study and the
Twins' Room we switched the light on in an emulator and found none. The blackout does not bring the first twelve back, because
its own list of ghosts has only numbers 13 to 15. A missed one means its treasure is lost. All 15 hiding places
were [tried in an emulator](When-Ghosts-Come-Out.md#what-was-tested).

The game also has settings for more of them (`iyapoo16` and up), but the
mansion's two tables never place those.

**Where this comes from:** the light rules are `EnGhostA_CanStartSubA` (`0x800C8F88`), `EnHeypo_CanStartSubA`
(`0x800CA378`), `AEnSkull_CanStartSubAWhenVisible` (`0x80109A4C`), `EnHeyMask_ExecShake_S02` (`0x800C5FC4`) with
`mKiryuCount` = 20 in `enheymask.prm`, and `EnHeypo_AttachMask` (`0x800CA470`). We tried them in an emulator (USA version):
with the light right on them, masked ghosts did not react once, and they were stunned once the mask was off.
The rest is from `mLife` and `mElement` in the parameter files, and the
tables `enemyinfo` and `teidenenemyinfo` ("blackout enemies") in `Map/map2.szp`.
All of these are the same in the Japanese version. The English names are the
ones players commonly use; they are not on the disc. Matching them to the internal
names is our work, by HP, element and room.
