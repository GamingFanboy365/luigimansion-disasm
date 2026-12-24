# Things in the wrong place

Every ghost, chest and picture in the mansion has a line in a list: what it is, where it stands and which room it belongs to.
We compared the place with the room for all of them. Nearly everything is where it should be. These few are not.

| What | Belongs to | Is really | What it does in the game |
|---|---|---|---|
| Search box of a wall picture | upstairs Washroom | in hallway 43 | Luigi has nothing to say about the picture |
| Toilet roll | downstairs Washroom | on the floor of the Foyer | never seen |
| Tree | Courtyard | outside, beyond every room | never drawn |
| Poster | Storage Room | behind a wall of the Projection Room | never seen, see [cloths and sheets](Tablecloths-and-Sheets.md#two-that-luigi-cannot-reach) |
| Gold Ghost | Kitchen, in the blackout | up in the Master Bedroom | [never comes](Blackout-Ghosts.md) |
| Box with no name and no model | Butler's Room | in the Anteroom | nothing we could see |

## The picture that lost its minus sign

Both Washrooms have two pictures on the wall behind the camera, so you only see them through the Game Boy Horror. The ones upstairs show a dark house
with light in its windows. Look at one through the [Game Boy Horror](Searching-Things.md), press A, and Luigi asks:
"What kind of picture is this?" That works for three of the four.

| Picture | Place along the wall | Height above the floor | Luigi says |
|---|---|---|---|
| Downstairs, right | -2195 | 355 | the line |
| Downstairs, left | -1995 | 235 | the line |
| Upstairs, right | -2190 | 355 | the line |
| Upstairs, left | **1990** | 245 | **nothing** |

The last one should surely be **-1990**. Without the minus sign its box is far away, on a wall of hallway 43.
We searched for it there as well. Nothing happened, because the box belongs to the Washroom, and Luigi was in the hallway.

**We put the minus sign back** in the memory of the running game. Then Luigi asked his question at the fourth picture too.
It took two corrections: the box that the search looks for, and the place of the piece itself. A piece only answers while the room
it stands in is on the screen.

## The toilet roll in the Foyer

The downstairs Washroom has a second toilet roll, the same model as the one on the wall. It lies on the floor of the Foyer, a little left of the middle.

Nobody gets to see it. The game loads it together with the Washroom. When Luigi was in the Foyer, the roll did not exist.
When he was in the Washroom, it existed, but the Foyer was not on the screen.

## The tree behind the Courtyard

The Courtyard's list has four trees. Three stand in it. The fourth is more than 850 units away, behind the wall and 420 units up, and leans a little.
The game does make it, but finds no room for the place where it stands. A piece without a room is never drawn.

## Maybe typing mistakes

| What | In the list | Perhaps meant |
|---|---|---|
| Picture | 1990 | -1990 |
| Poster | 215 | 2215, where the real one hangs |
| Gold Ghost | height 801 | 80, like the other Gold Ghosts above their floors |

Only the first is proven to work with the change. The other two are guesses. The toilet roll and the tree look more like things
that were put aside and forgotten.

**Japan has them all.** The Japanese version has the same six, at the same places.

## Not mistakes

- **Scenes:** actors and flames of [cutscenes](Cutscenes.md) often carry room number 0, wherever they stand. There are too many for that to be a slip.
- **The star at the Observatory** hangs far out over nothing, as it should.
- **Ghosts of the Storage Room** seem to float over a hole. The floor there [comes and goes](The-Storage-Room.md).

## What was tested

- **By program, both versions:** all 730 pieces of furniture (731 in Japan), and the characters, ghosts, keys, objects and generators of the mansion. Each place was compared
  with the box of its room, and its height with the floor below.
- **In an emulator, USA version:** the four pictures and the empty spot in the hallway, with real button presses; the corrected picture; what is loaded in the Foyer, the Washroom and the Courtyard;
  and the Kitchen in the blackout for 30 seconds, where one Gold Ghost came and not two. We set Luigi down in the rooms and switched the blackout on directly.
- **Not checked:** things that stand in the right room but stick a little into a wall or another piece.

**Where this comes from:** `furnitureinfo` rows 575, 88, 141, 285 and 316 and `teidenenemyinfo` row 33 of map 2 (counted from 0); the room boxes in `MapData_Map2RoomRecords`
(`0x803021A0`); `Room_FindAtPos` (`0x80017ADC`), `Furniture_CreateFromInfo` (`0x8002690C`), `Furniture_UpdateEventOnly` (`0x80032284`) and
`FurnCtrl_FindNearestOnSegment` (`0x8007BB10`). The function names are ours.
