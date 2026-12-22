# How each room lights up

A dark room is dangerous, a lit one is safe. What turns the light on is written in a
table on the disc, one short rule after another: "when this group is gone, bring the
next one", "when the last group is gone, turn on the light". This page lists those
rules for normal play. The [blackout](Areas-and-Blackout.md) uses other ghosts.

What a lit room changes is explained in [Areas and the blackout](Areas-and-Blackout.md),
and what is in the chests in [Chests and furniture](Chests-and-Furniture.md).

## Rooms with groups of ghosts

The groups come one after another. The next one appears shortly after the last ghost of
the group before is gone. The light comes on after the final group.

| Room | Groups, in order | Doors |
|---|---|---|
| Hidden Room | 4 Flashes | |
| Mirror Room | 1 Mirror Ghost; 1; 2; 2 | locked until the [candles](Candles.md) burn or the light is on |
| Laundry Room | Purple Puncher; Grabbing Ghost; Purple Puncher and white Grabbing Ghost | |
| Kitchen | 1 Flash | |
| Ball Room | 6 Dancing Ghost Guys; the Floating Whirlindas | |
| Projection Room | 1 Cinema Ghost; 1; 2; 3. The first one waits until the projector runs | |
| Storage Room | Purple Puncher; Grabbing Ghost; one of each | |
| Bathroom (1F) | 2 white Grabbing Ghosts | |
| Courtyard | Purple Bomber and Ceiling Surprise; 2 Ceiling Surprises | |
| Sitting Room | 5 Gold Ghosts, once the [candles](Candles.md) burn; 2 Temper Terrors | locked as soon as Luigi enters |
| Parlor | 1 Gold Ghost; 1; 1, after the [candles](Candles.md) are out | locked during the fight |
| Sealed Room | Gold Ghost, Purple Puncher, Blue Twirler and Ceiling Surprise at once | |
| Wardrobe Room | Gold Ghost; Garbage Can Ghost and Gold Ghost; the same again | |
| Anteroom | Gold Ghost; Purple Puncher; 2 Gold Ghosts; Purple Puncher and Gold Ghost | locked during the fight |
| Astral Hall | three groups, see [Candles](Candles.md) | locked during the fight |
| Washroom (2F) | 1 Temper Terror | |
| Tea Room | 2 white Grabbing Ghosts | |
| Armory | 2 Purple Punchers, Gold Ghost, Garbage Can Ghost, Grabbing Ghost and Blue Twirler at once | |
| Telephone Room | 2 Mr. Bones | |
| Safari Room | Blue Blaze; Blue Blaze; Blue Blaze and 2 Garbage Can Ghosts | |
| Cellar | 2 Purple Punchers | |
| Pipe Room | 2 Grabbing Ghosts and a white one | |

The 15 [Speedy Spirits](Ordinary-Ghosts.md#speedy-spirits) are the only ghosts that never
count. One that is still hiding in the furniture does not keep a room dark.

## Rooms with a portrait ghost

These light up when no ghost is left in them, and that includes the
[portrait ghost](Portrait-Ghosts.md):

Fortune-teller's Room, Dining Room, Boneyard, Billiards Room, Conservatory, Rec Room,
The Twins' Room, Guest Room, Master Bedroom, Study, Bathroom (2F), Nana's Room,
Clockwork Room and Cold Storage.

**The Artist's Studio** works the same way, but first has seven groups of three: Gold
Ghosts, Purple Punchers, Blue Twirlers, Grabbing Ghosts, Ghost Guys, Garbage Can Ghosts
and Ceiling Surprises. Its doors stay locked until the light is on.

## Rooms with a rule of their own

| Room | The light comes on |
|---|---|
| Foyer, Washroom (1F) and corridor 37 | when Luigi has cheered up [Toad](Toad-and-Saving.md) |
| Butler's Room | when Shivers is caught, wherever that happens |
| Nursery | after Chauncey |
| Graveyard | after Bogmire |
| Balcony | after the last piece of Boolossus |
| Ceramics Studio | after Jarvis |
| Breaker Room | with the lever |
| Bottom of the Well | when its Purple Bomber is gone |

## What was tested

In an emulator, with the USA version, we removed the ghosts of the Mirror Room, Sitting
Room, Parlor and Astral Hall directly instead of catching them. The groups came in the
order given here, and the light came on after the last one. The locked doors opened with
the light, or with the candles in the Mirror Room. The other rooms are read from the table.

Japan has the same table, row for row.

**Where this comes from:** the tables `observerinfo`, `enemyinfo` and `characterinfo` in
`Map/map2.szp`. Each kind of rule has its own code, for example `CondNotComplete_ExecState`,
which locks doors while Luigi is in a dark room with ghosts. The ghosts that do not count are
listed at `ObjType_UncountedGhostTypes`.
