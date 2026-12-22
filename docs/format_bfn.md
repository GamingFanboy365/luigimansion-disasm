# Font format (`.bfn`)

Decoder: [`tools/formats/bfn.py`](../tools/formats/bfn.py) (`info`, `png`,
`text`, `check`).

This page was worked out only from the disc files and the game's own code in
`main.dol`. Function addresses are for the USA version.

The game has two fonts in this format:

| Font | Where | Glyphs | Used |
|---|---|---|---|
| system font | `main.dol`, `SystemFontData` (`80306560`, `2D780` bytes) | 360, 32 x 32 pixels: digits, Latin, kana, 64 other signs and kanji | yes, `SystemFont_Init` |
| `font_12.bfn` | `system/system.arc:tmp/` | 96, 12 x 12 pixels: ASCII | no |

`bfn.py` takes `main.dol` as a file name and finds the system font in it.

## Layout

Big endian. A header, then blocks. A block starts with a 4-letter name and a u32
size that includes these 8 bytes.
A block may end with a few filler bytes, which are not always zero.

| Offset | Type | Meaning |
|---|---|---|
| +00 | char[8] | `FONTbfn1` |
| +08 | u32 | file size |
| +0C | u32 | number of blocks |
| +10 | | 16 zero bytes |

### `INF1`: the font

| Offset | Type | Meaning |
|---|---|---|
| +08 | u16 | text type: 0 one byte a character, 1 two bytes, 2 Shift-JIS (two bytes when the first is `80` or more) |
| +0A | u16 | ascent |
| +0C | u16 | descent; ascent + descent is the height |
| +0E | u16 | width, for glyphs without an entry in `WID1` |
| +10 | u16 | line height |
| +12 | u16 | glyph for characters that no map has |

### `WID1`: widths

u16 first glyph, u16 last glyph, then for each glyph u8 empty space at its left
and u8 width.

### `MAP1`: character to glyph

| Offset | Type | Meaning |
|---|---|---|
| +08 | u16 | type |
| +0A | u16 | first character code |
| +0C | u16 | last character code |
| +0E | u16 | number of pairs (type 3) |
| +10 | | data |

| Type | Glyph |
|---|---|
| 0 | code minus first code |
| 1 | from a formula, for all Shift-JIS kanji in order (no font uses it) |
| 2 | u16 table, one glyph for each code |
| 3 | list of {u16 code, u16 glyph} |

The first map whose range holds the code decides. If its list lacks the code,
the glyph from `INF1` is drawn.

### `GLY1`: pictures

| Offset | Type | Meaning |
|---|---|---|
| +08 | u16[2] | first and last glyph |
| +0C | u16[2] | width and height of a cell |
| +10 | u32 | bytes in one sheet |
| +14 | u16 | texture format (0 = I4 in both fonts) |
| +16 | u16[2] | cells across and down |
| +1A | u16[2] | width and height of a sheet |
| +1E | u16 | 0, not read |
| +20 | | the sheets, one after another; glyphs run left to right, top to bottom |

The last sheet of the system font stops after its last row of glyphs.

## Where the game reads it

| Address | Function | Role |
|---|---|---|
| `801D63EC` | `JUTResFont_CountBlocks` | counts the blocks of each kind |
| `801D64AC` | `JUTResFont_SetBlocks` | keeps a pointer to each block |
| `801D6D8C` | `JUTResFont_GetFontCode` | character to glyph |
| `801D6CDC` | `JUTResFont_GetWidthEntry` | width of a glyph |
| `801D6ECC` | `JUTResFont_LoadGlyphSheet` | makes the sheet of a glyph the current texture |
| `801D6680` | `JUTResFont_DrawChar` | draws one character |
| `8003EB44` | `SystemFont_Init` | builds the system font |

## The system font

- It has no ASCII. `JUTResFont_GetFontCode` changes ASCII into the wide Shift-JIS
  characters with `JUTResFont_HalfToFullWidthTable` (`80394188`).
- `$`, `%`, `&`, `<`, `=`, `>`, `@` and the backslash have no glyph. Glyph 0 is
  the digit 0, so by the code each of them shows as "0".
- The list of single characters has the kanji 下 (`89BA`) twice. Glyph 316 is
  the second one and can never be drawn.

## `font_12.bfn`

Nothing names `font_12` or `system.arc`: not `main.dol`, not the scripts and
tables on the disc. The Japanese disc has the same file and does not name it
either. It looks like a debug font: a fixed width of 12 and a folder called
`tmp`.

The layouts name a third font, `newfont.bfn`, which is on neither disc. The
screens replace it with the system font ([format_blo.md](format_blo.md)).

## How it was checked

`bfn.py check` requires that the blocks fill the file, that each block's data
fits its size, that the cells fit the sheet, that the sheet size matches the
texture format and that every mapped glyph has a picture. Both fonts pass. Four
kinds of damage to a copy were all reported. The sheets and a line of text drawn
with `bfn.py text` were looked at and are correct. Text type 1 and map type 1
have no sample.
