# Ghosts in the blackout

When the [power goes out](Areas-and-Blackout.md#the-blackout), the game swaps the
mansion's ghosts for a second set. This page lists it. For the ghosts of normal play, see
[How each room lights up](Lighting-Rooms.md).

## How it differs from normal play

- **One group per room.** Normally one group follows another. In the blackout a room
  brings its whole group at once, as soon as Luigi is inside.
- **No light at the end.** Clearing a group does not turn on the light, and no second group
  follows.
- **They can come back.** A cleared room stays empty while Luigi is in it or right next
  door. After he has been farther away, the whole group can be there again.
- **Open doors.** Only one room locks its doors for a fight, the Telephone Room.
- **Safe rooms are not safe.** Rooms that were lit before have ghosts again.
- **Quiet rooms.** Rooms that are not in the table below bring no group. Among them are the
  Foyer, the Graveyard, the Observatory, the Armory, the Ceramics Studio and The Artist's
  Studio.

## Who waits where

| Room | Ghosts, all at once |
|---|---|
| Butler's Room | 2 Flashes, 2 Gold Ghosts |
| Hidden Room | 2 Blue Twirlers, 1 white Grabbing Ghost |
| Fortune-teller's Room | 2 Purple Punchers, 1 Blue Twirler |
| Mirror Room | 4 Mirror Ghosts |
| Laundry Room | 3 Garbage Can Ghosts |
| hallway 6 | 2 Purple Bombers, 1 Ceiling Surprise |
| Kitchen | 1 Gold Ghost, 2 Purple Punchers; flying pans and pots |
| Dining Room | 1 Garbage Can Ghost, 1 Gold Ghost |
| Ball Room | 5 Ghost Guys |
| Boneyard | 3 Temper Terrors |
| Billiards Room | 3 white Grabbing Ghosts, 3 Gold Ghosts |
| Projection Room | 4 Cinema Ghosts |
| Storage Room | 2 white Grabbing Ghosts, 2 Purple Punchers |
| Washroom (1F) | 1 Grabbing Ghost |
| hallway 18 | 1 Purple Bomber, 1 Ceiling Surprise |
| Bathroom (1F) | 3 Temper Terrors |
| Conservatory | 3 Gold Ghosts, 1 Purple Puncher |
| Rec Room | 3 Blue Twirlers, 2 white Grabbing Ghosts |
| Nursery | 2 Gold Ghosts, 1 Purple Puncher, 1 Blue Twirler |
| The Twins' Room | 2 Ghost Guys, 2 white Grabbing Ghosts |
| hallway 26 | 1 Purple Bomber |
| Sitting Room | 4 Temper Terrors |
| Guest Room | 2 Temper Terrors, 2 Garbage Can Ghosts; flying clown dolls |
| hallway 29 | 2 Purple Bombers, 1 Ceiling Surprise |
| Master Bedroom | 3 Grabbing Ghosts, 2 Gold Ghosts |
| Study | 1 Grabbing Ghost |
| Parlor | 5 Gold Ghosts |
| hallway 37 | 2 Gold Ghosts |
| Anteroom | 4 Gold Ghosts, 1 Purple Puncher |
| Astral Hall | 6 Ghost Guys |
| Washroom (2F) | 2 Temper Terrors |
| hallway 43 | 2 Purple Bombers |
| hallway 44 | 1 Purple Bomber |
| Bathroom (2F) | 2 Blue Twirlers |
| Nana's Room | 5 Purple Punchers |
| Tea Room | 1 Blue Blaze |
| Telephone Room | 1 Blue Twirler, 1 Gold Ghost, 1 Purple Puncher |
| Safari Room | 2 white Grabbing Ghosts, 2 Gold Ghosts |
| hallway 53 | 2 Purple Bombers |
| Balcony | 2 Gold Ghosts, 2 Purple Punchers, 2 Blue Twirlers |
| hallway 64 | 1 Purple Bomber, 1 Ceiling Surprise |

The table lists a second Gold Ghost for the Kitchen, but at height 801 where the others
have 80 or 90. That is far above the ceiling, probably a slip, and it never appears.
Japan has the same row.

Hallways have a [room number](Rooms.md) but no name.

- **Telephone Room:** these three come only after the
  [last phone call](Areas-and-Blackout.md#the-blackout), and the doors lock until they are
  gone.
- **Wardrobe Room:** it has no group. [Uncle Grimmly](Uncle-Grimmlys-Scare.md) is there alone,
  and catching him brings the chest with the Breaker Room key.
- **Speedy Spirits:** the last three of the 15 exist only in the blackout. They hide in the
  Hidden Room, the Conservatory and the Nursery. After the power is back they are gone, so
  this is the one chance to get their [treasure](Treasure-and-Rank.md#blue-ghosts-and-gold-mice).
- **More trouble in the hallways:** six Bowling Ghosts and 15
  [fake doors](Keys-and-Doors.md) are placed as well.

## What was tested

In an emulator, with the USA version. We played the scene that starts the blackout, put
Luigi in each room and removed the ghosts directly.

- **All 41 places** in the table brought the ghosts listed. In hallways 6 and 29 we never saw
  all three at the same moment, but both kinds and the full number of each over several
  visits.
- **No light and no locked doors** in any of them after the group was gone, apart from the
  Telephone Room.
- **Telephone Room:** Luigi answered as himself. The first call was Toad, the next was the last
  one. Then the doors locked, the three ghosts came, and the doors opened when they were gone.
  The first phone only starts to ring once Luigi has passed the far left end of the hallway
  outside (room number 49).
- **Wardrobe Room:** Uncle Grimmly was alone, and the chest appeared when he was gone.
- **Coming back:** in 26 places the group returned after Luigi had been far away. It did not
  happen on every trip, and we do not know why. We moved him by jumps, which may matter.
- **After the lever:** the Hidden Room had its normal ghosts again.

The three Speedy Spirits came out of their hiding places there too. The six
[Bowling Ghosts](Hallways.md#what-was-tested) and all 15 [fake doors](Fake-Doors.md) were tried as well.

**Where this comes from:** the tables `teidenobserverinfo` and `teidenenemyinfo` in
`Map/map2.szp` (*teiden* is Japanese for blackout). The ghosts have the same HP as in normal play, see
[Ordinary ghosts](Ordinary-Ghosts.md).
