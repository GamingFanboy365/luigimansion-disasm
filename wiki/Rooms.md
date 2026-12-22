# Rooms

The mansion is map 2 (`Map/map2.szp`) and has 72 numbered rooms, 0 to 71. 48 of
them have a name: the game loads one picture per name from a table with one
entry for each room number. The other 24 (numbers 6, 7, 15, 18, 19, 26, 29 to 32,
37, 43, 44, 49, 51, 53, 54, 58, 60, 62, 64, 65, 68 and 71) share an empty path. [Hallways](Hallways.md) lists them all
except 60.

The texture names are short Japanese or English working names, for example
`nando` (storage room) or `haikan` (pipes).

| Room | Name | Texture | Boo that starts here |
|---|---|---|---|
| 0 | Butler's Room | `e_wait` | PeekaBoo |
| 1 | Hidden Room | `e_secret` | GumBoo |
| 2 | Foyer | `e_entran` |  |
| 3 | Fortune-teller's Room | `e_uranai` | Booigi |
| 4 | Mirror Room | `e_mirror` | Kung Boo |
| 5 | Laundry Room | `e_sentaku` | Boogie |
| 8 | Kitchen | `e_kitche` | Booligan |
| 9 | Dining Room | `e_dining` | Boodacious |
| 10 | Ball Room | `e_dance` | Boo La La |
| 11 | Boneyard | `e_akiti` |  |
| 12 | Billiards Room | `e_game` | Boohoo |
| 13 | Projection Room | `e_tv` | ShamBoo |
| 14 | Storage Room | `e_nando` | GameBoo |
| 16 | Graveyard | `e_grave` |  |
| 17 | Washroom | `e_toile` |  |
| 20 | Bathroom | `e_bath` |  |
| 21 | Conservatory | `e_music` | Boomeo |
| 22 | Rec Room | `e_traini` | Booregard |
| 23 | Courtyard | `e_garden` |  |
| 24 | Nursery | `e_baby` | TurBoo |
| 25 | The Twins' Room | `e_child` | Booris |
| 27 | Sitting Room | `e_guest` | Boolivia |
| 28 | Guest Room | `e_bedg` | Boonita |
| 33 | Master Bedroom | `e_beds` | Boolicious |
| 34 | Study | `e_study` | TaBoo |
| 35 | Parlor | `e_living` | BamBoo |
| 36 | Sealed Room | `e_closed` |  |
| 38 | Wardrobe Room | `e_closet` | GameBoo Advance |
| 39 | Anteroom | `e_hikae` | Bootha |
| 40 | Astral Hall | `e_kaisou` | Boonswoggle |
| 41 | Observatory | `e_gensou` |  |
| 42 | Washroom | `e_toile` |  |
| 45 | Bathroom | `e_bath` |  |
| 46 | Nana's Room | `e_sofubo` | LimBooger |
| 47 | Tea Room | `e_tea` | Mr. Boojangles |
| 48 | Armory | `e_yoroi` | UnderBoo |
| 50 | Telephone Room | `e_denwa` | Boomerang |
| 52 | Safari Room | `e_hakuse` | Little Boo Peep |
| 55 | Ceramics Studio | `e_tubo` | TamBoorine |
| 56 | Clockwork Room | `e_karakuri` | Booscaster |
| 57 | The Artist's Studio | `e_atelier` | Bootique |
| 59 | Balcony | `e_balco` |  |
| 61 | Cold Storage | `e_freez` | Boolderdash |
| 63 | Cellar | `e_keep` | Booripedes |
| 66 | Pipe Room | `e_haikan` | Booffant |
| 67 | Breaker Room | `e_haiden` | Boo B. Hatch |
| 69 | Bottom of the Well | `e_ido` |  |
| 70 | Secret Altar | `e_saidan` |  |

Four more names belong to places outside the mansion map: Underground lab
(`e_labo`), Gallery (`e_galler`), Training Room (`e_kunren`) and Ghost
Portrificationizer Room (`e_press`).

Two name pictures are on the disc but not in the table: `e_kyukei`, a second
"Butler's Room", and `e_roof`, "Roof". The floor name for the roof uses `e_r1`.

**Where this comes from:** `HudRoomName_Update` and the table
`HudRoomName_RoomTexPaths` (`0x80305F20`); room files are described in
[format_room.md](../docs/format_room.md).
