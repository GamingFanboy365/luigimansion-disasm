# Animation sounds (`.bas`)

Decoder: [`tools/formats/bas.py`](../tools/formats/bas.py) (`info`, `tsv`,
`check`). The asset extractor writes each file as a TSV table.

This page was worked out only from the disc files and the game's own code in
`main.dol`. Function addresses are for the USA version.

A `.bas` file says which sounds an animation makes, and at which frame:
footsteps, squeaks, thumps. It has the name of the animation it belongs to. The
785 files hold 2,621 sounds.

## Layout

Big endian. An 8-byte header, then 0x20 bytes per sound, in order of time.

| Offset | Type | Meaning |
|---|---|---|
| +00 | u16 | number of sounds |
| +02 | u8 | 10, 11 or 12; not read by the player |

| Offset | Type | Meaning |
|---|---|---|
| +00 | u32 | sound number |
| +04 | f32 | frame at which it starts |
| +08 | f32 | frame at which it ends, for continuing sounds |
| +0C | f32 | pitch, 1 = normal |
| +10 | u32 | flags, see below |
| +14 | u8 | volume, 127 = full |
| +15 | s8 | how much the pitch follows the animation speed |
| +16 | u8 | loop number, for flag `08` |
| +17 | u8 | left/right, 64 = centre |
| +18 | s8 | how much the volume follows the animation speed |

| Flag | Meaning |
|---|---|
| `01` | not while the animation runs backwards |
| `02` | not while it runs forwards |
| `04` | stop the sound when the animation changes |
| `08` | only in the loop given at +16 |
| `10` | stop the sound at its end frame |
| `20` | do not start it again while the animation stands still |

With speed `s`, the pitch is `pitch + v15 * (s - 1) / 32` and the volume
`volume + 2 * v18 * (s - 1)`, kept between 0 and 127. The volume only changes
when the value at +15 is not 0. One animation can play eight sounds at a time.

## Where it is used

| Function | Does |
|---|---|
| `ObjArc_LoadBas` (`80188220`) | finds the files in a character's archive |
| `KeyLink_GetBasIndex` | which file belongs to which animation |
| `JAAAnimation_StartSound` (`8018D334`) | starts the file along with the animation |
| `JAIAnimeSound_SetData` (`8019B480`) | takes the header, stops the old sounds |
| `JAIAnimeSound_Update` (`8019B630`) | plays what is due |
| `JAIAnimeSound_SetupKeySound` (`8019B9FC`) | volume, pitch and direction at the start |
| `JAIAnimeSound_UpdateKeySound` (`8019BC34`) | the same while it plays |

## An older layout

Four files in `model/luige.szp` (`l_tdm01`, `l_tdm02`, `dam_f_wl`, `squ_walk`)
have a u32 count and 0x14 bytes per sound: number, frame, 0, volume, pitch. The
player would read their count as 0 and stay silent. The game does not get that
far, because it never opens this archive; see [unused.md](unused.md).

## Checks

One file has wrong contents: `dancer/bas/kamae1.bas`, see [unused.md](unused.md#sound).

All 785 files have exactly the size their count gives, their frames are in order,
and every byte the table does not name is 0 (`bas.py check`).
