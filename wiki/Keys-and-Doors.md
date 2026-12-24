# Keys and doors

Every real door in the mansion has a number, and every key is made for one door
number. No key fits two doors, and no door needs two keys. The map holds 54 doors
and 29 keys.

A new game starts with 29 locked doors. 28 of them have a key. The last one, the
first-floor Washroom, opens in another way. The 29th key belongs to the Breaker
Room, which is only locked during the [blackout](Areas-and-Blackout.md).

Places with no name on screen are called "corridor" here, with their room number.
The other names are the ones in [Rooms](Rooms.md).

## All keys

| Door | Between | Where the key is |
|---|---|---|
| 3 | Foyer – corridor 6 | big chest, Nursery |
| 4 | Fortune-teller's Room – corridor 6 | inside the `bank` object in the Washroom (1F) |
| 7 | Laundry Room – corridor 6 | appears in the Fortune-teller's Room |
| 14 | Dining Room – corridor 53 | chest, Conservatory |
| 15 | corridor 53 – Ball Room | appears in the Bathroom (1F) |
| 16 | Ball Room – Storage Room | chest, Ball Room |
| 17 | Billiards Room – corridor 18 | chest, Bathroom (2F) |
| 21 | corridor 18 – Conservatory | chest, Butler's Room |
| 25 | Rec Room – Courtyard | lies in the Bottom of the Well |
| 27 | Nursery – corridor 29 | chest, Master Bedroom |
| 28 | The Twins' Room – corridor 29 | chest, Nana's Room |
| 29 | Sitting Room – corridor 31 | chest, Sealed Room |
| 31 | corridor 29 – Master Bedroom | chest, Study |
| 33 | corridor 29 – Foyer, upper floor | appears in the Wardrobe Room |
| 34 | Foyer, upper floor – Parlor | left by [the ghost in the Foyer](The-First-Key.md) |
| 38 | Parlor – Anteroom | chest, Parlor |
| 42 | corridor 7 – Courtyard | big chest, Graveyard |
| 51 | Armory – corridor 49 | chest, Roof |
| 53 | Telephone Room – Clockwork Room | chest, Cellar |
| 56 | Safari Room – corridor 15 | chest, Fortune-teller's Room |
| 59 | corridor 54 – Balcony | big chest, Balcony |
| 62 | corridor 58 – Balcony | chest, Safari Room |
| 63 | corridor 58 – The Artist's Studio | chest, Cold Storage |
| 65 | Cold Storage – corridor 62 | chest, Pipe Room |
| 68 | Cellar – corridor 65 | chest, Breaker Room |
| 69 | Pipe Room – corridor 71 | chest, Armory |
| 71 | corridor 65 – Breaker Room | chest, Wardrobe Room, only during the blackout |
| 72 | corridor 68 – Secret Altar | behind the painting `tpic1` in The Artist's Studio |
| 74 | corridor 18 – corridor 19 | inside the running machine (`o_run1`) in the Rec Room |

- **Chests** hold 21 keys. The three big chests stand in the Nursery, the
  Graveyard and the Balcony, and only appear once the boss there is beaten (see
  [Boss fights](Boss-Fights.md)).
- **Furniture** hides three keys. Key 4 comes out when Luigi searches the
  object or shakes it with the vacuum, with the room lit or dark. Key 74 comes out only
  when he [runs on the running machine](The-Rec-Room.md#the-running-machine) for a little over two seconds. The painting bursts
  once the fight with Vincent Van Gore (`gaka`) is over. If Luigi already has the key, it does not appear again.
- **Five keys** appear in a room by themselves. The one in the Fortune-teller's
  Room comes when all its [candles](Candles.md) burn, the one in the Bathroom when its ghost is
  caught, and those in the Well and the Wardrobe Room when the light is on.

## Doors without a key

- **The first-floor Washroom (door 20)** has no key at all. It unlocks when Luigi
  has caught five Boos. Until then, touching it makes someone knock from inside. In
  the Japanese version, it unlocks with the Professor's call instead.
- **25 doors** are never locked at the start. They are not in the table. The
  Breaker Room is one of them, until the blackout.
- The list of locked doors also has a **door 13**, but no such door and no key for
  it exist in the mansion.

## At a locked door

How Luigi opens a door, and from how far, is on [Opening doors](Opening-Doors.md).

Touch a locked door without the key and a short scene shows that it stays shut.
With the key, the lock goes away for good and the door opens. Luigi keeps the key,
but it has no further use.

The doors 3, 42, 59 and 72 have their own key models. A barrier covers each of them.
It breaks when Luigi comes within about 316 units with the right key, and only
while the right boss is the last one beaten: Chauncey for door 3, Bogmire for
door 42, Boolossus for doors 59 and 72.

Trying a door behind a barrier costs 5 HP and throws Luigi back. Touching a door that
is shut because a fight is going on costs 5 HP too. A few rooms lock all their doors until their light
comes on, for example the Nursery and the Parlor. In the Mirror Room, all candles
must burn. The [mirror trick](Game-Boy-Horror.md) also gets Luigi out.

## Fake and burning doors

- **[Fake doors](Fake-Doors.md)** look real but hit Luigi for 10 HP when he tries to open them.
  Fire destroys them: they have 5 HP and lose 0.1 HP per frame. After 50 frames they
  have none left, and about 65 frames later they are gone. A burned door comes back
  once Luigi has been far enough away; the room next door is not enough. Nine stand
  in the normal mansion, 15 during the blackout.
  Most of them are in corridors.
- **Burning doors** are door 10 (Kitchen to Boneyard) and door 47 (to the Tea
  Room). The flames cost 10 HP. The vacuum only fans them. Water puts them out,
  and they stay out, even after [saving and loading](Toad-and-Saving.md).
- **The door from the Astral Hall to the Observatory** leads back to the entrance
  of the Astral Hall until all 15 [candles](Candles.md) there are lit and Luigi has stood
  in the middle of them.

## Ways that are not doors

- **The chimney.** The Sealed Room has no door that Luigi can come in by. A chimney on
  the Roof drops him into it (`event43`).
- **The lift** connects the Clockwork Room and the Roof (`event30`, `event40`). It goes up only after all
  three soldiers are caught. More about [the lift and the chimney](The-Lift-and-the-Chimney.md).
- **Two hidden passages** work in both directions. A small hole in the wall joins the
  Butler's Room and the Hidden Room. The dog house (`a_dog_1`) in the Boneyard is
  joined to a spot in the Graveyard, but only while the room Luigi stands in is lit.

## What the game remembers

A save file keeps one mark for every key Luigi has ever picked up and one for
every door that is still locked. A door stays open after loading, and a key can
not be lost. Items hidden in furniture have their own marks too.

Picking up a key opens the map on the Game Boy Horror, zoomed in on the door it
fits. A few keys also start something else:

| Key | What follows |
|---|---|
| 3 | the Professor calls Luigi back to the lab |
| 27 | the scene with the baby in the Nursery can begin, and there is [a short look](A-Voice-Behind-the-Door.md#a-look-at-the-nursery) at the door |
| 33 | the Professor explains portrait ghosts |
| 42, 59 | the Professor calls Luigi back to the lab |

The map shows a lock or an open door for every door on the floor. A key icon sits on
a locked door if Luigi holds its key. The colours of the rooms are described in
[Areas and the blackout](Areas-and-Blackout.md).

**Where this comes from:** the tables `treasuretable`, `keyinfo`, `furnitureinfo`,
`itemappeartable` and `characterinfo` in `Map/map2.szp`; the door list at
`0x80302F80` and the start list at `0x8020C128` (`GameProgress_Init`);
`PlayerDoor_CheckLockAndStartOpen` (`0x80079E20`), `Player_HandleMessage`
(message `0x21`), `Door_UpdateAll`, `Player_UpdateDoorAndRoomChange`,
`khEnElDoorBase_ExecBurnAndHurtPlayer` (`0x80180178`),
`Furniture_UpdateSuiWarpOnExamine` (`0x80035AA4`) and the parameter files
`fakedoor.prm`, `eldoor01.prm` and `enelementfire.prm`.

**What was tested** (USA version, in an emulator; keys, bosses, Boos, fire and water
were set directly and not earned in play):

- The Washroom lock goes away at the fifth Boo, not at the fourth.
- The barrier at door 3 breaks only with both the key and Chauncey beaten. The ones
  at doors 59 and 72 break only with their key and Boolossus beaten last. The one at
  door 42 breaks only with its key and Bogmire beaten last. Trying door 3, 42 or 72 too
  early costs 5 HP each time.
- The running machine drops key 74 when Luigi runs on it, not when he knocks or uses the
  vacuum.
- All nine fake doors and the six extra ones of the blackout cost 10 HP each. The one in corridor 6 burns away as
  described.
- Both burning doors cost 10 HP and are safe after water. Door 10 stayed safe after
  saving, restarting the game and loading.
- The door to the Observatory leads back until script flag 83 is set.

The rest is read from code and data.
