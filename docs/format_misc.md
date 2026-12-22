# Small formats: `.geb`, `.clr`, `.pos`, `.col`

Decoder: [`tools/formats/misc.py`](../tools/formats/misc.py) (`info`, `json`,
`sample`, `obj`, `check`).

This page was worked out only from the disc files and the game's own code in
`main.dol`. Function addresses are for the USA version. All values are big
endian.

## `.geb`: the glow around ghosts

44 files, 275 glows. A ghost's archive can hold one. Each record is a soft light
(`hakko.bti`; *hakko* is "glow") that hangs on a joint of the model and always
faces the camera.

A u32 count, then `64` hex bytes for each glow:

| Offset | Type | Meaning |
|---|---|---|
| +00 | u16 | the joint number again (not read) |
| +02 | u16 | joint |
| +04 | u8[3] | colour (not read; white in 264 of 275) |
| +07 | u8 | alpha |
| +08 | f32[4][3] | corners: top left, top right, bottom right, bottom left |
| +38 | f32[4][2] | texture coordinates (not read; the code has the same 0 and 2 built in) |
| +58 | f32[3] | offset from the joint |

The glow shrinks with the ghost when it is sucked in. For portrait ghosts the
alpha can pulse. The exact condition (player byte +89) is not traced.

| Address | Function | Role |
|---|---|---|
| `80188324` | `ObjArc_LoadGeb` | takes the first file of the archive's `/geb` folder |
| `80061690` | `Character_DrawHakkoAll` | goes through the visible characters |
| `8005E110` | `Hakko_Draw` | draws the glows of one character |

The two copies of `Game/...:data/model/bone.arc` hold a `bone.geb`. No string in
`main.dol` names `bone.arc`; the game uses `model/bone.szp`.

## `.clr`: colours in cutscenes

15 files in `Ajioka/ADemo`. They change the colour of some materials of a
cutscene model over time: lamp cones, lightning, fades. This is the "type 2" of
the texture animations in [format_lm_anim.md](format_lm_anim.md).

| Offset | Type | Meaning |
|---|---|---|
| +00 | u16 | 2 |
| +02 | u16 | at the end: 0 run on, 1 stop, 2 loop (1 in every file) |
| +04 | u16 | number of materials |
| +06 | u16 | frames |
| +08 | u32 | offset of the values |

One entry of `1C` hex bytes for each material:

| Offset | Type | Meaning |
|---|---|---|
| +00 | u16 | frames again (not read) |
| +02 | u16 | material |
| +04 | u16[3] x 4 | R, G, B, A: number of keys, first value, values per key |

The values are s16. One value per key is a constant. Three are time, value and
slope; four are time, value, slope in and slope out. The curve is the same cubic
as in `.clk`. Some keys start before frame 0.

| Address | Function | Role |
|---|---|---|
| `800F31C4` | `Demo_FindTxp` | loads names with `.txp` or `.clr` |
| `800F347C` | `DemoTxpColor_Play` | sets the colours for the current frame |
| `80113CA0` | `DemoCue_EnableActorTxp` | a cutscene's cue list starts the animation |

`main.dol` names all 15. Three have no entries and do nothing:
`opsu_handlight`, `opeg_handlight` and `db_sojiki`.

## `.pos`: the portrait gallery

Two files in `Nakamura/gallery.bin`, folder `posd`, with one record for each of
the 23 portraits.

| File | Record | Meaning |
|---|---|---|
| `gal.pos` | f32[4] | x, y, z on the wall and the turn around y in degrees |
| `zoom.pos` | f32[3] | close-up: height of the frame, height of the portrait, distance (negative z) |

`Gallery_Init` (`80186B40`) loads both, `Gallery_DrawPortraits` (`8018766C`)
draws the wall and `UpModel_Draw` (`8018721C`) the close-up. The rank model
of the close-up has its place in the code (`UpModel_RankModelPos`, `80389A5C`).

## `.col`: an old crate

`model/kibako01.szp:col/kibako01.col` is the only file of its kind: a collision
mesh of the wooden crate (*kibako*), a box of 170 x 150 x 170 with 12 triangles.

| Offset | Type | Meaning |
|---|---|---|
| +00 | u32 | polygons |
| +04 | u32 | vertices |
| +08 | u32 | offset of the vertices, f32[3] |
| +0C | u32 | offset of the unit vectors, f32[3] |
| +10 | u32 | offset of the polygons |
| +14 | u32 | offset of one u16, value 0; unknown |
| +18 | u32 | offset of u16 1 to 7, then f32 50 and 100; unknown |

The polygon record is the one of `col.mp` ([format_mp.md](format_mp.md)), with
the first two edges in the other order. It has no grid. No code loads it:
`main.dol` has no `.col` and no `/col` folder name except `/col.mp`, and the
character loaders do not look for one. It is probably an older version of the
map format.

## Not formats of their own

| File | What it is |
|---|---|
| `.tim` (10) | BTI textures with the image offset 0. `JUTTexture_StoreTIMG` (`801D5804`) then takes the image from right after the `20` hex byte header. Five images of the Game Boy Horror, in both `Game/game.szp` and `game_usa.szp`. |
| `Map/map2.szp:path/jmpconvert.exe.core` | A text file: the crash report of `jmpconvert`, the developers' own tool that made the JMP tables. It stopped with an access violation and left its report in the folder `path`, and the folder was packed onto the disc. |
| `AudioRes/Seqs/JaiArcS.arc` | The music sequences, already decoded: [format_audio_seq.md](format_audio_seq.md). |

Of the five `.tim` images `GameHud_LoadGbhTextures` (`8003CEB4`) loads four.
`cgbk_v.tim`, a dark green grid of 120 x 96 pixels, is named nowhere in
`main.dol` or in the disc's text files.

## How it was checked

`misc.py check` passes on all 62 USA files and on the Japanese ones.

- `.geb`: the records fill the file exactly. The joint number is stored twice and
  agrees in all 275. Every joint exists in the model of the same archive.
- `.clr`: the curves follow each other without a gap (R of every material, then
  G, B and A), and only zeros come after them. Colours stay within 0 to 255. Every
  material exists in the model of the same name.
- `.pos`: 23 records fill the files; the portraits hang in facing rows.
- `.col`: every triangle lies on its plane and its edge normals fit.

Damaged copies of each kind (cut files, wrong counts, offsets, types and values)
were all reported.
