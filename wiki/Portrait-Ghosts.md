# Portrait ghosts

The game's ghost list has 22 entries, numbered 1 to 23 with number 20 missing.
King Boo has a name picture (number 24) but no entry in the list.

| List no. | Name | Title | Age | Internal name | Placed in |
|---|---|---|---|---|---|
| 1 | [Neville](Neville-and-Lydia.md) | The Bookish Father | 42 | `father` | Study |
| 2 | [Lydia](Neville-and-Lydia.md) | The Mirror-Gazing Mother | 34 | `mother` | Master Bedroom |
| 3 | Chauncey | The Spoiled Baby | 1 | `bbaby` | by the code, not by a table |
| 4 | Mr. Luggs | The Glutton | 30 | `eater` | Dining Room |
| 5 | The Floating Whirlindas | The Dancing Couple | ??? | `dancer` | Ball Room |
| 6 | [Melody Pianissima](Melodys-Sheet-Music.md) | The Beautiful Pianist | 26 | `pianist` | Conservatory |
| 7 | Shivers | The Wandering Butler | 72 | `situji` | [hallway 18](Hallways.md) (his row in the table says 6) |
| 8 | Madame Clairvoya | The Freaky Fortune-Teller | ??? | `uranai` | Fortune-teller's Room |
| 9 | Spooky | The Hungry Guard Dog | 4 | `dog01` | Boneyard |
| 10 | Bogmire | The Cemetery Shadow | ??? | `bfire` | Graveyard |
| 11 | Biff Atlas | The Bodybuilder | 26 | `builder` | Rec Room |
| 12 | Nana | The Scarf-Knitting Granny | 76 | `obaasan` | Nana's Room |
| 13 | Miss Petunia | The Bathing Beauty | ??? | `fat` | Bathroom |
| 14 | Slim Bankshot | The Lonely Poolshark | 29 | `hustler` | Billiards Room |
| 15 | Henry and Orville | The Twin Brothers | 5 | `boy` | by the code, not by a table |
| 16 | Uncle Grimmly | Hermit of the Darkness | 45 | `denwa` | Wardrobe Room (blackout table) |
| 17 | Boolossus | Jumbo Ghost | ??? | `btelesa` | by the code, not by a table |
| 18 | Jarvis | The Jar Collector | ??? | `htubone` | by the code, not by a table |
| 19 | Vincent Van Gore | The Starving Artist | 59 | `gaka` | The Artist's Studio |
| 21 | [Sue Pea](Sue-Peas-Sleep.md) | The Dozing Girl | 7 | `girl` | Guest Room |
| 22 | Clockwork Soldiers | The Toy Platoon | ??? | `doll1` | Clockwork Room |
| 23 | [Sir Weston](Sir-Westons-Ice.md) | The Chilly Climber | 30 | `snowman` | Cold Storage |

"Placed in" is the room in the map's character tables. Uncle Grimmly is only in
the second set of tables, the one with the prefix `teiden` ("power cut").

How to make each one show its heart is on [a page of its own](Catching-Portrait-Ghosts.md). The internal
names are [explained here](Japanese-Names.md).

## HP

Every one of these ghosts has an `mLife` of 100 in its parameter file, bosses
included. Boolossus (`btelesa`) is the exception: it has no such value.

Madame Clairvoya can only be caught after she has read all of
[Mario's lost things](Marios-Lost-Things.md).

## Pearls

While the vacuum drains a ghost that uses the normal catch routine, it drops a
pearl each time its remaining HP reaches a multiple of 10, except at 0. That
makes nine pearls at most, always in the same order:

| Pearl | Dropped at (HP left) | Size |
|---|---|---|
| 1 to 4 | 90, 80, 70, 60 | small |
| 5 to 8 | 50, 40, 30, 20 | medium |
| 9 | 10 | large |

The count goes back to zero whenever the catch starts over, so the table above
assumes one unbroken catch. Escaping at 60 HP and being caught again means
starting from small pearls.

## Portrait frames

Picking up a pearl reports a grade: 1 for small, 2 for medium, 3 for large. The
game keeps the best grade for each ghost, and it never goes down.

That matches what players have found: 90 HP in one pull for a gold frame, 50 for
silver, less for bronze.

The four [bosses](Boss-Fights.md) have no pearls to grade. Their frame depends on
Luigi's own health when they are caught:

| Luigi's HP | Frame |
|---|---|
| 90 or more | gold |
| 60 to 89 | silver |
| below 60 | bronze |

For Boolossus that is the moment the last small Boo is caught. For King Boo it is
the moment Luigi picks up the crown. We checked these limits in an emulator.

The pictures hang in the [Gallery](Gallery.md), in an order of their own.

**Where this comes from:** `list_2.blo` inside `main.dol` (names, titles, ages),
`EnBasicTsuri_SpawnPearl` (`0x800CB708`), `EnBasicTsuri_PearlTypeByGrade`
(`0x8020C828`), `GalleryRec_RaisePortraitGrade` (`0x800554F0`), and message `0x15` of
`Player_HandleMessage` (`0x800AEEA8`) for the bosses.
