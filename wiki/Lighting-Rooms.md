# How each room lights up

A dark room is dangerous, a lit one is safe. What turns the light on is written in a
table on the disc, one short rule after another: "when this group is gone, bring the
next one", "when the last group is gone, turn on the light". This page lists those
rules for normal play. The [blackout](Blackout-Ghosts.md) uses other ghosts.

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
| Projection Room | 1 Cinema Ghost; 1; 2; 3. The first one waits until Luigi turns on the projector with A | |
| Storage Room | Purple Puncher; Grabbing Ghost; one of each | |
| Bathroom (1F) | 2 white Grabbing Ghosts | |
| Courtyard | Ceiling Surprise and Purple Bomber; 2 Purple Bombers | |
| Sitting Room | 5 Gold Ghosts, once the [candles](Candles.md) burn; 2 Temper Terrors | locked as soon as Luigi enters |
| Parlor | 1 Gold Ghost; 1; 1, after the [candles](Candles.md) are out | locked during the fight |
| Sealed Room | Gold Ghost, Purple Puncher, Blue Twirler and Purple Bomber at once | |
| Wardrobe Room | Gold Ghost; Gold Ghost; Garbage Can Ghost and Gold Ghost; the same again | |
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

In the Dining Room this includes Mr. Luggs's two waiters.

**The Artist's Studio** works the same way, but first has seven groups of three. They start
once Luigi has talked to Vincent, and each painting wakes up when the group before is gone: Gold
Ghosts, Purple Punchers, Blue Twirlers, Grabbing Ghosts, Ghost Guys, Garbage Can Ghosts
and Purple Bombers. Its doors stay locked until the light is on. The whole fight
has [its own page](The-Artists-Studio.md).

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
| Bottom of the Well | when its Ceiling Surprise is gone. It only comes after [the scene there](The-Bottom-of-the-Well.md) |

## What was tested

We went through the rooms on this page in an emulator, with the USA version. The three
rooms with Toad were left out.

- **Groups:** we put Luigi in each room and removed the ghosts directly instead of catching
  them. The groups came in the order given here, and the light came on after the last one.
- **Doors:** they opened with the light, or with the candles in the Mirror Room.
- **Projection Room:** no ghost came while Luigi waited. After pressing A at the projector,
  the first one appeared. Pressing A from its front did nothing; from either side it worked.
- **The Artist's Studio:** all seven groups came in order, then Vincent.
- **Set by us:** we switched on the story flags that The Twins' Room, the Nursery, the Master
  Bedroom, the Graveyard, the Butler's Room, the Balcony, the Ceramics Studio and the Breaker
  Room wait for, instead of playing up to them. With the flag the light came on. Without it,
  the Nursery and the last four of these rooms stayed dark. The other three were not tried
  without it.
- **Bottom of the Well:** the light came on, and the key appeared, as soon as the Ceiling Surprise was gone.

- **Leaving halfway:** in the Storage Room and the Anteroom we cleared the first group, saw
  the second, and then took Luigi far away. When he came back, the first group was there again.

Japan has the same table, row for row.

**Where this comes from:** the tables `observerinfo`, `enemyinfo` and `characterinfo` in
`Map/map2.szp`. Each kind of rule has its own code, for example `CondNotComplete_ExecState`,
which locks doors while Luigi is in a dark room with ghosts. The ghosts that do not count are
listed at `ObjType_UncountedGhostTypes`.
