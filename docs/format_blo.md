# Screen layout format (`.blo`)

Decoder: [`tools/formats/blo.py`](../tools/formats/blo.py) (`info`, `tree`,
`json`, `check`).

This page was worked out only from the disc files and the game's own code in
`main.dol`. Function addresses are for the USA version.

A `.blo` file describes one 2D screen: which pictures, windows and texts it has
and where they are. The HUD, the menus and the save and result screens all use
them. The disc has 28 files. Four more are in the archives inside `main.dol`
(title, pause, two list screens). All 32 parse to the last byte.

## Layout

Big endian. The file is a header and a row of blocks.

| Offset | Type | Meaning |
|---|---|---|
| +00 | char[8] | `SCRNblo1` |
| +08 | u32 | file size (not read) |
| +0C | u32 | number of blocks (not read; one too high in `gbf_0.blo` and `testtitl.blo`) |
| +10 | | 16 zero bytes |

Every block starts with a 4-letter name and a u32 size that includes these 8
bytes. The game jumps to the next block by this size. Zeros fill the file up to
a multiple of 32.

| Block | Meaning |
|---|---|
| `INF1` | first block: u16 width, u16 height (always 640 x 480), RGBA background colour |
| `PAN1` | empty pane, holds other panes |
| `PIC1` | picture |
| `WIN1` | window: a frame and its contents |
| `TBX1` | text box |
| `BGN1` | the next blocks are children of the pane before it |
| `END1` | back to the parent |
| `EXT1` | end of the screen |

### Pane (start of all four pane blocks)

The first byte says how many values follow. Values past that number keep the
default. This lets old and new files share one reader.

| Type | Meaning |
|---|---|
| u8 | number of values: 6 to 9 |
| u8 | 1 visible, 0 hidden |
| u16 | 0 (skipped) |
| char[4] | name; the code finds panes by it |
| s16[4] | x, y, width, height, from the parent's corner |
| u16 | angle in degrees (default 0) |
| u8 | anchor, the point it turns around: 0 to 8, left to right, top to bottom (default 0) |
| u8 | alpha (default 255) |

A file name (image, palette or font) is stored as u8 type, u8 length and the
letters. Type 0 is no file. The files use only type 2, a name that the game
looks up in the loaded archives. The code also knows types 3 (another lookup)
and 4 (a path).

### Picture

| Type | Meaning |
|---|---|
| u8 | number of values: 3 to 7 |
| name | image |
| name | palette (none in every file) |
| u8 | edges the image is tied to: 8 left, 4 right, 2 top, 1 bottom. Both sides: stretched. One side: kept at that side. None: centred |
| u8 | 2 flip left-right, 1 flip top-bottom, 4 turn the image a quarter |
| u8 | repeat the image: bits 2-3 across, bits 0-1 down. 0: the picture is never larger than its image |
| RGBA | colour for black (default 00000000) |
| RGBA | colour for white (default FFFFFFFF) |

The two colours recolour a grey image: each pixel is a mix of the two. This is
how one digit image serves in several colours.

### Window

| Type | Meaning |
|---|---|
| u8 | number of values: 14 to 17 |
| u16[4] | x, y, width, height of the contents, from the window's corner |
| name[4] | corner images: top left, top right, bottom left, bottom right |
| name | palette (none in every file) |
| u8 | flips, two bits a corner (left-right, top-bottom), top left in the high bits |
| RGBA[4] | contents colour at the four corners, same order |
| name | contents image (none in every file) |
| RGBA[2] | frame colours for black and white, as for a picture |

Most windows use one image for all corners and the flips `27`.

### Text box

| Type | Meaning |
|---|---|
| u8 | number of values: 10 or 11 |
| name | font |
| RGBA[2] | colour at the top and at the bottom of the letters |
| u8 | bits 2-3 across: 0 centre, 1 right, 2 left. Bits 0-1 down: 0 centre, 1 bottom, 2 top |
| s16 | extra space between letters |
| s16 | line height |
| u16[2] | letter width and height |
| u16, char[] | length and Shift-JIS text |
| u8 | 1: a new size for the text box also resizes the window around it (0 in every file) |

## Where the game reads it

| Address | Function | Role |
|---|---|---|
| `801B145C` | `J2DScreen_MakeHierarchy` | reads the blocks and builds the tree |
| `801B0810` | `J2DPane_CtorFromStream` | pane |
| `801B3850` | `J2DPicture_CtorFromStream` | picture |
| `801B1EC0` | `J2DWindow_CtorFromStream` | window |
| `801B54C4` | `J2DTextBox_CtorFromStream` | text box |
| `801D5664` | `JUTResReference_ReadFromStream` | file names |
| `801B4128` | `J2DPicture_DrawFullSet` | edges, flips and repeat |
| `801B4DE4` | `J2DPicture_SetTevMode` | the two colours |
| `801B26F0`, `801B2D64` | `J2DWindow_DrawFrame`, `J2DWindow_DrawContents` | window |
| `801AF2EC` | `J2DPrint_PrintBox` | text alignment |

The screens are loaded by `GameHud_Load` (`gbf_0`, `gbf_1`, `map_1`, `star_1`),
`ListScreen_LoadLayout` (`sgb_1`), `ListScreen_BuildLayout` (`list_1`, `list_2`),
`TitleScreen_Load` (`testtitl`), `PauseMenu_LoadLayout` (`pause_1`),
`DataSelectMenu_Load` (`file_select_1`, `file_select_2`, `option_1`),
`SaveScreen_LoadLayout` (`save_2`), `ControllerScreen_LoadLayout`
(`controller_2`), `AccountTally_BuildLayout` (`adjustment_0` to `_2`) and
`ResHisc_BuildLayout` (`score_1`, `score_2`).

## The ghost list texts

The texts of the portrait ghosts (name, title, age and description) are not in a
message file. They are the text boxes of `list_2.blo`: 178 boxes, most of them
hidden. `blo.py json` exports them.

A box name is a letter, the ghost's number and `a` or `b`: `s01a` is the name,
`f` the title, `o` the age and `c` the description. Every text is there twice,
`b` and `a`. The numbers run from 01 to 23 without 20, so there are 22 ghosts.

## Leftovers

- **Backdrops that are not on the disc.** Seven images named by the layouts do
  not exist in the USA files: `test_sgb_back`, `bg_gbframe`, `bg_luigi_1`,
  `bg_ad_light`, `bg_house_picture_1`, `bg_gallery` and `bg_profile`. Each is a
  full-screen picture `BACK` at the bottom of its screen. The artists probably
  used them to place the panes. `J2DPicture_DrawSelfMtx` draws nothing without an
  image, so nothing shows.
- **A missing font.** Every text box names `newfont.bfn`, which is not on the
  disc. The three loaders with text boxes give them the system font instead
  ([format_bfn.md](format_bfn.md)).
- **Dummy texts.** `file_select_1.blo` and `save_2.blo` hold "Up to Area 3".
- **An older layout.** The same constructors also read blocks with a u16 type
  instead of a name (`0` to `2` and `10` to `13`). No file uses it.
- **Unused blocks and values.** No file uses a palette, a contents image or the
  last byte of the text box.

## How it was checked

`blo.py check` reads every block to its declared end and allows only zeros as
filler. It rejects unknown blocks, open groups and values outside the tables
above. It passes on the 28 USA files, the 15 Japanese files and the 4 files in
`main.dol` of each version. Six kinds of damage to a copy (cut, extra bytes, wrong block size,
wrong value count, missing `END1`, wrong block number) were all reported. Every
image name was looked up in the archive of its layout; only the seven backdrops
are missing.
