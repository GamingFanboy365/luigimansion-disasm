# One body, many ghosts

A Gold Ghost, a Temper Terror and a Speedy Spirit are the same figure. Only the skin is different. The game does this a lot: 38 of its
bodies serve more than one character, 161 characters in all.

## How a skin is chosen

The table of characters has a line for each one. It names the body and, if there is a choice, a **skin number**. When the game makes the
character, it looks up that skin and puts it on. A second setting, `mBrightColor`, gives the color of the ghost's glow before it takes shape.

The movements belong to the body, so characters with the same body also share their movements. What they *do* is decided elsewhere, and can be quite different.

## Ghosts

| Body | Characters |
|---|---|
| `obake01` | Gold Ghost (orange), Temper Terror (white), Speedy Spirit (light blue), and the orange ghost of the [Training Room](Training-Room.md) |
| `obake02` | Purple Puncher (pink), Flash (white) |
| `obake03` | Blue Twirler (blue), Blue Blaze (white) |
| `topoo` | Grabbing Ghost (red), [Mirror Ghost](Mirrors.md) (teal), Cinema Ghost (purple), white Grabbing Ghost (a pale pink) |
| `tenjyo` | Purple Bomber (purple), Ceiling Surprise (pale pink) |
| `heypo` | the eight colors of [Ghost Guys](Ghost-Guys.md) |

**The three ghosts with an element are all white.** Temper Terror, Flash and Blue Blaze have skins of the same bluish white, one for each body. The fire, ice or water around the heart is
what tells them apart.

## Others

| Body | Characters |
|---|---|
| `rat` | the light blue and the purple [mouse](Mice-Bats-and-Flying-Things.md), and all ten gold mice |
| `bat` | the purple and the yellow bat; only the body changes, the wings stay purple |
| `boy` | the twins: a red vest, or a violet one |
| `doll` | [the Clockwork Soldiers](The-Clockwork-Soldiers.md): violet, pink and green |
| `htama` | [Slim Bankshot's balls](Slim-Bankshots-Billiards.md): the yellow 1, the red 5, the purple 4 and the white one |
| `okeito1` | [Nana's wool](Nanas-Knitting.md): one ball green, one blue, and one whose file holds both. The plain pink ball is never used |
| `luige` | Luigi, and [his unused double](The-Ringleader.md) |

## Skins nobody wears

- **A green Toad.** His body has a second skin with green spots. The game even has a number for him, `kinopio2`, but we found nothing that makes him.
- **A pink mouse,** `rat2`. The same story: a number and a skin, and nobody who calls for it.
- **A blue and a light blue Ghost Guy.** They would be numbers 9 and 10. Their skins are finished, but the table stops at number 8.
- **Two more bats.** The files `bat3` and `bat4` choose a skin, but those two skins are not in the body any more. No character asks for them.
- **A candle flame for the butler.** The file `rousoku` ("candle") is a flicker of 21 pictures for a part that Shivers' body does not have. Nothing plays it.

More of this is in [Unused content](Unused-Content.md) and [Movements nobody sees](Movements-Nobody-Sees.md).

## What was tested

In an emulator we lined up a Gold Ghost, a Temper Terror and a Speedy Spirit next to Luigi, still as balls of light. The glows were orange, white and light blue, and each ball
had a ring of its own color on the floor. The colors of the skins were read from the pictures inside the bodies with our own tools. That nobody makes the green Toad or the pink mouse means that no list, script or fixed
number in the program names them.

**Where this comes from:** `ObjType_Table` (`8033B590`), `Character_SetObjType` (`80067B04`), `ObjArc_GetTxp` (`80187974`), `EnemyParam_GetBrightColor` (`800DAF70`) and the
`txp` files in the character archives. The function names are ours.
