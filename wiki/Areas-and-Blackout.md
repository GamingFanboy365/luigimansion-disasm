# Areas and the blackout

The mansion has no levels, but the game divides it into four areas. This page shows
where they are, what moves the game from one to the next, what a lit room means,
and what changes when the lights go out.

## The four areas

Each room has an area number in the map data. It decides the colour of the room on
the [Game Boy Horror](Game-Boy-Horror.md) map once the room is lit.

| Area | Colour | Rooms |
|---|---|---|
| 1 | yellow | Foyer (both floors), Nursery, Master Bedroom, Study, Parlor, Wardrobe Room, Anteroom, corridor 37 |
| 2 | blue | Butler's Room, Hidden Room, Mirror Room, Laundry Room, Kitchen, Dining Room, Ball Room, Boneyard, Storage Room, Graveyard, Washroom (1F), Bathroom (1F), Conservatory, corridor 65 |
| 3 | green | Fortune-teller's Room, Billiards Room, Projection Room, Rec Room, Courtyard, The Twins' Room, Astral Hall, Observatory, Washroom (2F), Bathroom (2F), Nana's Room, Tea Room, Safari Room, Balcony, Bottom of the Well |
| 4 | pink | Sitting Room, Guest Room, Sealed Room, Armory, Telephone Room, Ceramics Studio, Clockwork Room, The Artist's Studio, Roof, Cold Storage, Cellar, Pipe Room, Breaker Room, Secret Altar |

Rooms Luigi has not seen are dark grey, and rooms he has seen but not lit are light
grey. The other corridors have no area and are pale green as soon as he has been
there. The Secret Altar stays light grey even when it is lit.

## What moves the game forward

Only the four boss portraits count. The game looks for the highest one Luigi has
caught and gets a step from 0 to 4.

| Step | Boss caught | Its chest holds | What the step switches |
|---|---|---|---|
| 0 | none | | |
| 1 | Chauncey | key 3 | corridor 29 lit |
| 2 | Bogmire | key 42 | corridors 6, 7, 18, 29, 53 and 65 lit |
| 3 | Boolossus | key 59 | also corridors 19, 26, 31, 43, 44 and 64 lit |
| 4 | King Boo | | the save file starts over, see below |

- After each of the first three bosses, picking up the key makes the Professor call.
  He brings Luigi back to the lab, counts the money and opens the save screen.
- The step also decides which barrier can break (see [Keys and doors](Keys-and-Doors.md)).
- Two places also ask for Boos. The mysterious power in front of the Balcony sends
  Luigi back to the front of the mansion if he has caught fewer than 20. A second
  Boo, on the way to the Secret Altar, wants 40.

## Lit rooms

A room normally lights up when its ghosts are gone. In some rooms that means every
ghost, in others only the last group or the portrait ghost. Boss rooms light up when
the boss is beaten. A few have their own rule: the Breaker Room waits for the lever.

What changes in a lit room:

- Ordinary ghosts vanish, and no new ones appear. This is why a cleared room stays
  safe. The Secret Altar is an exception.
- Hidden Boos can be found. In a dark room they stay in the furniture, and the radar
  shows nothing.
- Boos can be caught properly. In the dark they lose HP much more slowly (see
  [Boos](Boos.md)).
- In most rooms the music changes to another layer of the same tune. In a dark room,
  the layer depends on Luigi's health: above 70 HP, above 40, or 40 and less.

## The blackout

**Start.** Luigi has key 59 and comes close to the big door between the Balcony and
corridor 54. The barrier breaks, and this starts the scene with the lightning. The
Professor calls, and then three things happen at once:

- all lights go out;
- the Breaker Room door is locked;
- the map swaps its lists of ghosts, characters, triggers and keys for a second set.

| List | Normal | Blackout |
|---|---|---|
| Ghosts | 186 | 172 |
| Characters and chests | 130 | 28 |
| Triggers | 239 | 79 |
| Keys lying around | 6 | 0 |

**While it lasts:**

- No room can be lit. The game still remembers which rooms were lit before.
- Ghosts are placed in 47 rooms and corridors, even in rooms that were safe. In 40 of
  them, a group appears when Luigi is in the room.
- Hidden Boos cannot be found and the radar is dead, because every room counts as dark.
- The music stays on its dark layers.
- There are more [fake doors](Keys-and-Doors.md): 15 instead of nine.
- The Toads are gone, so Luigi cannot save with them.

**The way out.** The second set puts [Uncle Grimmly](Portrait-Ghosts.md) in the
Wardrobe Room. When no ghost is left there, a chest with the Breaker Room key
appears. In the Breaker Room, Luigi pulls the lever. The power comes back, the first
set of lists returns, and all rooms that were lit before are lit again. The Breaker
Room lights up too, and its chest holds the key to the next door. The Balcony, where
it all began, is also lit from then on.

**The telephones.** There are three in the Telephone Room, and answering them is not
needed. On the first, Toad asks who is there. If Luigi gives his own name, the last
telephone rings next. If he says he is Bowser, Toad hangs up and tries the second one
first. The last call is from the Professor. After it, the doors lock and three ghosts
attack. The phones stop for good once the power is back.

## Saving

| Where | When |
|---|---|
| Toad in the Foyer, the first-floor Washroom and corridor 37 | not during the blackout |
| Toad in the Courtyard | not during the blackout |
| The Professor's call after a Boo is caught | when the call ends |
| The lab | after the money is counted |

There are three save files. Each keeps:

- the first 85 of the game's 256 script flags. These hold the big story steps;
- Luigi's HP, treasure, caught ghosts and Boos, and his keys;
- for each room: seen, lit, treasure found;
- which doors are still locked, and which furniture has given up its item;
- the gallery record with the grades, the high score and how often the game was won.

It does **not** keep where Luigi stood. A used file always starts in the lab, a new
one in the mansion.

After King Boo, the save screen starts the file over: flags, keys, doors and treasure
are reset. Only the gallery record stays, and its win count goes up by one (100 at
most). The Parlor door is open from the start in the new round.

**Where this comes from:** `roominfo`, `characterinfo`, `observerinfo` and the
`teiden...` tables in `Map/map2.szp` (*teiden* is Japanese for blackout); the scripts
`event44` (start), `event45` (lever), `event92` to `event94` (telephones), `event85`
and `event73` (Boo limits), `event17`, `event04`, `event32`, `event63` and `event29`
(saving); `PlayerStatus_GetProgressStage` (`0x80073910`),
`RoomMgr_SetupMansionRoomsForStage` (`0x80018FB0`), `RoomState_IsLightOn`
(`0x80018D78`), `MissionMode_SwitchTeidenInfo` (`0x800BAE14`),
`SaveSlot_StoreGame` (`0x80067108`) and `SaveScreen_ResetSlotAfterClear`
(`0x8004D220`).

**What was tested** (USA version, in an emulator; bosses, key 59 and the number of Boos
were set directly and not earned in play):

- The blackout starts with key 59 and Boolossus beaten, but not without the key or
  with no boss beaten. All rooms go dark and the
  Breaker Room door is locked.
- The lever brings back every room that was lit before.
- With 19 Boos the way to the Balcony ends in the Foyer. With 20 it is free.
- The telephones: the first call answered as Luigi, the second and the last call, the
  locked doors and the three ghosts. They no longer ring once the power is back.

The rest is read from code and data.
