# Chests and furniture

Most of the treasure in the mansion is fixed: the game reads it from tables, and
the amounts never change. This page lists the chests, explains how furniture
decides what to drop, and adds everything up. What each item is worth is on the
[treasure and rank](Treasure-and-Rank.md) page.

## Chests

There are 36 chests. A chest holds either money or one named thing, never both.

| Money chest | Coins | Bills | Gold bars | Gems | Worth |
|---|---|---|---|---|---|
| Hidden Room | 20 | 20 | 2 | sapphire, emerald, ruby | 3,000,000 |
| Dining Room | 20 | 20 | 2 | diamond | 2,700,000 |
| Billiards Room | 20 | 20 | 2 | diamond | 2,700,000 |
| Rec Room | 20 | 20 | 2 | diamond | 2,700,000 |
| Guest Room | 20 | 20 | 2 | diamond | 2,700,000 |
| Ceramics Studio | 20 | 20 | 2 | diamond | 2,700,000 |
| Laundry Room | 20 | 20 | 2 | | 700,000 |
| Courtyard | 20 | 20 | 2 | | 700,000 |
| Washroom (2F) | 20 | 20 | 1 | | 600,000 |
| Telephone Room | 20 | 20 | 1 | | 600,000 |
| **All ten** | | | | | **19,100,000** |

The other 26:

- **21 hold a key.** They are listed under [keys and doors](Keys-and-Doors.md).
- **3 hold an element medal:** fire in the Mirror Room, water in the Kitchen, ice in
  the Tea Room.
- **2 hold something Mario lost:** the glove in the Projection Room and the shoes in
  The Twins' Room.

**When they appear.** A chest normally appears about half a second after the light
in its room comes on. The exceptions:

- The Pipe Room chest is there from the start.
- The Graveyard and Nursery chests wait for their boss. The Balcony chest waits for
  its boss and for the light.
- The Wardrobe Room chest exists only during the
  [blackout](Areas-and-Blackout.md), once no ghost is left in the room.

**Opening.** Luigi has to stand at the front of the chest, face it and press A. Just
walking into it does nothing. The money comes out once, and the save file remembers it. A key, medal or Mario item that was left behind
appears above the open chest again when Luigi returns.

### The plant in the Boneyard

The most valuable treasure is not in a chest. The Boneyard has an entry in the chest
table too: 30 coins, 20 bills, 2 gold bars and the gold diamond (`rdiamond`), together
**20,750,000**. A plant drops it. Luigi must water the plant until it grows in three
parts of the game:

1. after Chauncey is beaten,
2. again after Bogmire,
3. again after Boolossus. This time the treasure falls out.

If it was watered in part 1 but not in part 2, it is withered in part 3 and cannot
grow. If part 1 was missed, it is one step behind and never gives treasure. Each hit
of the spray takes 1 of its 100 points, and a big water shot takes 30.

## Furniture

The mansion has 730 pieces of furniture in its table. 202 of them can give
something; the other 528 never do.

**How to search.** Luigi can knock on a piece in front of him, and the item comes out
after two thirds of a second. Or he can hold the vacuum on it for one second. Both
give the same result.

### What falls out

Each piece belongs to one group:

| Pieces | What they give |
|---|---|
| 81 | 50% money, 15% small heart, 5% poison mushroom, 30% nothing |
| 55 | always money |
| 56 | 60% small heart, 40% nothing |
| 4 | always a large heart: one each in the Cellar, Graveyard, Nursery and Safari Room |
| 1 | always a small heart: `a_stam_1` in the Courtyard |
| 5 | one special item each (see below) |

- **Low health changes the first group.** With 30 HP or less, those 81 pieces always
  give a small heart, and so never money.
- **The amount is not random.** Only *whether* money comes is rolled. Each piece has
  its own fixed amount, such as 5 bills or one gold bar.
- **Money comes once.** The save file remembers it for each piece.
- **Everything else can come again.** After any other result, the piece only puffs
  dust until its room has been unloaded because Luigi went far enough away. Then it
  rolls again. So a piece from the first group gives its money sooner or later,
  and hearts never run out.
- **Pick it up quickly.** Coins and bills vanish after 16 seconds, gems and gold bars
  after 30. The piece still counts as emptied.

### Light and dark

The chances are the same in a lit and a dark room. The only difference is a hidden
[Boo](Boos.md). In a lit room, a piece with a Boo inside releases the Boo and gives no
item. In a dark room, the item falls as usual and the Boo stays hidden.

### Pieces that need something special

| Piece | What to do |
|---|---|
| Hanging lamps | Only the vacuum works. Pull until the lamp swings far enough. |
| Ceiling fans in the Billiards Room and the Master Bedroom | Only the vacuum works. Hold it for about 10 seconds. They give 20 and 25 bills. |
| 26 plants: 15 on the Balcony, 4 in the Courtyard, 4 in corridor 37, 1 each in the Master Bedroom, Sitting Room and Guest Room | Only water works. Spray for a second; the plant shakes for another second, then drops its item. 23 always give money, 6,255,000 in all. |
| Oven in the Kitchen (`oben`) | Only fire works, held on it for a second. It gives a ruby. |
| Running machine in the Rec Room (`o_run1`) | Luigi has to run on it, for a little over three seconds. Knocking and the vacuum do nothing. It gives key 74. |
| Painting in The Artist's Studio (`tpic1`) | Bursts after the fight there. It gives key 72. |

The other three special items come out of ordinary pieces: key 4 in the Washroom (1F),
Mario's hat in the Laundry Room (`sen`), and Mario's letter in the Courtyard
(`a_bird_1`); see [Mario's lost things](Marios-Lost-Things.md). Special items keep
coming back until Luigi has them.

### Where the furniture money is

| Room | Always | Half the time |
|---|---|---|
| Balcony (one piece holds the odd pink `cdiamond`, worth only 5,000) | 2,855,000 | |
| Sealed Room | 1,375,000 | 700,000 |
| Courtyard | 1,650,000 | |
| Master Bedroom | 1,300,000 | 350,000 |
| Ceramics Studio | 1,000,000 | 550,000 |
| Kitchen | 1,000,000 | 400,000 |
| Hidden Room | 1,150,000 | 200,000 |
| Tea Room | 1,000,000 | 300,000 |
| Butler's Room | 500,000 | 600,000 |
| Secret Altar | 1,100,000 | |
| Armory | 1,100,000 | |
| Graveyard | 1,000,000 | |
| All other rooms | 4,350,000 | 7,240,000 |
| **Whole mansion** | **19,380,000** | **10,340,000** |

## Coins on the floor

43 single coins lie about: 15 in the Parlor, 11 in corridor 29, 9 in the Nursery
and 8 in corridor 30. That is 215,000. Those in the Parlor and corridor 30 appear only
after the first scene with the Professor. Picking up one coin marks the whole room as
done, so any left behind do not come back after the room has been unloaded.

## Adding it up

| Source | Worth |
|---|---|
| Ten money chests | 19,100,000 |
| Boneyard plant | 20,750,000 |
| Furniture that always gives money | 19,380,000 |
| Furniture that gives money half the time | 10,340,000 |
| Coins on the floor | 215,000 |
| **Total** | **69,785,000** |

This leaves out everything ghosts, bosses and Boos give. The blue ghosts (12,300,000)
and gold mice (9,900,000) from [treasure and rank](Treasure-and-Rank.md) bring it to
91,985,000. Rank A needs 100,000,000.

**Where this comes from:** the tables `treasuretable`, `furnitureinfo`,
`itemappeartable`, `observerinfo`, `characterinfo` and `objinfo` in `Map/map2.szp`;
`TreasureTable_FindByRoom` (`0x800E82D8`), `SaEnTakara1_EnterDropTreasure`
(`0x80153FC4`), `EnTree_GetExpectedType` (`0x800D6CB0`), `Furniture_DropItem`
(`0x800316FC`), `ItemAppearTable_PickItem` (`0x800E84CC`),
`ItemAppearTable_RemapRowWhenLowHp` (`0x800E85C8`),
`Furniture_CreateWithMoveHandlers` (`0x80030368`, which piece reacts to what) and
`MapCoinMgr_CreateForTool` (`0x80158620`).

**Japanese version:** the chests, chances, amounts and totals are the same. Its chest
table has one row more, a chest with key 72 in The Artist's Studio, but no chest is
placed there. The key comes out of the painting in both versions.

**What was tested** (USA version, in an emulator; the room light and HP were set
directly):

- The Rec Room chest appears about 20 frames after the light comes on. Walking into it
  does nothing, and A opens it. Two gold bars and a diamond came out, as listed.
- 120 rolls for each group came out close to the chances above. With 30 HP the first
  group gave a small heart every time, and with 31 HP or more it did not.
- The running machine drops its key when Luigi runs on it, and not when he knocks on it
  or uses the vacuum.

The rest is read from code and data.
