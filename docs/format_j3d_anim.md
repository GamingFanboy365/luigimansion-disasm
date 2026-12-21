# J3D animations (`.bck`, `.btk`, `.bpk`, `.brk`)

These are JSystem J3D keyframe animations for the `.bmd` models described in
[format_j3d.md](format_j3d.md). The game has four kinds:

| Ext | Chunk | What it animates | Files (distinct) |
|---|---|---|---|
| `.bck` | `ANK1` | joint scale / rotation / translation | 26 (17) |
| `.btk` | `TTK1` | texture-matrix SRT (UV scroll, scale, spin) | 74 (49) |
| `.bpk` | `PAK1` | material colour 0 | 33 (17) |
| `.brk` | `TRK1` | TEV colour registers and konst colours | 6 (5) |

There is no `.btp` (texture pattern) file. The game also has no "full" (one value per frame)
variants (`bca`, `bpa`, `btp`, `bla`), even though main.dol has a loader for them.

Decoder: `tools/formats/j3d_anim.py`, which `tools/formats/j3d.py` uses.

```
python3 tools/formats/j3d.py anim-info ANIM [--frame N] [--model FILE.bmd]
python3 tools/formats/j3d.py render FILE.bmd OUT.png --anim A.bck --anim B.btk ... --frame N [--wrap]
python3 tools/formats/j3d.py obj    FILE.bmd OUTDIR  --anim A.bck ... --frame N [--wrap]
python3 tools/formats/j3d_anim.py info ANIM [--frame N]
```

Paths can be archive members, written as `ARCHIVE.szp:member`, just like models.

- `--anim` can be given more than once. A `.bck` poses the joints, which changes both the
  rendered image and the OBJ geometry. A `.btk` sets texture-matrix SRT, a `.bpk` sets material
  colour 0, and a `.brk` sets TEV and konst colours. These changes show up in the renderer, and
  the OBJ `Kd` picks up material colour 0.
- `--frame` is the frame to evaluate. Every animation is evaluated at that frame, and keys hold
  their end values outside their range. With `--wrap`, each animation uses `N mod frameCount`
  instead, which is how the game's tick counters behave (see "Frame stepping").
- While animating, `render` keeps the camera framed on the bind pose so that frames line up.
- Without `--anim`, the output is byte-identical to the output before this change. This was
  checked on `door`, `k_vrbx` and `coin` with `render`, `info` and `obj`.
- `anim-info --model` lists which joints or materials of the model the animation binds to.

## Which model each animation belongs to

Each animation sits in the same archive folder as its model. Joint counts or material names
always identify the model, and all 139 files bind. The game's own data confirms the pairings:

- **Sky boxes:** main.dol has a table at `SkyBox_DescByMap` that points to config records such as
  `SkyBoxDesc_VrballM`. Each record holds:
  - +0x00: the archive path
  - +0x20: the `.bmd` name
  - +0x30/+0x34: the count and list of `.btk` files
  - +0x38/+0x3C: the count and list of `.brk` files
  - +0x40/+0x44: the count and list of `.bck` files
  - +0x48: an f32 frame step

  The records are:
  - `vrKoopa/k_vrbx.bmd`: 6 btk and `k_vrbx.bck`, step 1.0
  - `vrball_B/vrb_mb.bmd`: 4 btk and `vrb_mb.brk`, step 1.0
  - `vrball_M/vrball01.bmd`: 1 btk, step 0.01

  `SkyBox_Load` (`8002F4DC`) loads them.
- **Map J3D effects** (`map*/j3d_effect/*`): the file names are in main.dol, for example
  `kun_g.bck kun_g1.btk kun_g2.btk kun_g3.btk kun_g.bpk`. `MapEffect_Load` (`801730C4`) loads them in the order
  model, optional bck, then each btk, bpk and brk.
- **`kt_static` props:** the names are in main.dol too (`warp.bck warp01.btk warp02.btk
  warp.brk`, `suikom_new1.btk/.bpk`, …).
- **`Effect/door.bck` and `Effect/effect.btk`:** no literal file name was found in main.dol.
  They bind by joint count (5) and material names to `door.bmd` and `effect.bmd`.

## File header

| Off | Type | Field |
|---|---|---|
| 0x00 | char[4] | `J3D1` |
| 0x04 | char[4] | `bck1` / `btk1` / `bpk1` / `brk1` |
| 0x08 | u32 | file size (it matches in all 139 files) |
| 0x0C | u32 | chunk count (always 1) |
| 0x10 | char[4] | `SVR1` (btk/brk/most bpk) or `FF FF FF FF` (bck, 2 bpk); the rest of 0x20 is 0xFF |

The single chunk starts at 0x20: a 4-byte tag, then a u32 size that includes the 8-byte
header. Every offset inside the chunk is relative to the chunk start, and 0 means "absent".
Unused space is filled with the `This is padding data to align` text, as in `.bmd` files.

`J3DAnmLoader_Load` (`801C5574`) reads the magic (`J3D1`) and the type at +4, and picks a loader and an object:

| Type | Loader | Object (RTTI name in main.dol) | Object size | Kind at +8 |
|---|---|---|---|---|
| `bck1` | key | `J3DAnmTransformKey` | 0x2C | 0 |
| `bpk1` | key | `J3DAnmColorKey` | 0x38 | 1 (set by `J3DAnmColor_Ctor`) |
| `blk1` | key | `J3DAnmClusterKey` | 0x18 | 3 |
| `btk1` | key | `J3DAnmTextureSRTKey` | 0x6C | 4 |
| `brk1` | key | `J3DAnmTevRegKey` | 0x5C | 5 |
| `bca1` | full | `J3DAnmTransformFull` | 0x28 | 0 |
| `bpa1` | full | `J3DAnmColorFull` | 0x38 | 1 |
| `btp1` | full | `J3DAnmTexPattern` | 0x24 | 2 |
| `bla1` | full | `J3DAnmClusterFull` | 0x18 | 3 |

The key loader (`J3DAnmKeyLoader_v15`, load method `J3DAnmKeyLoader_v15_Load` (`801C5F84`)) walks `count` chunks from
file+0x20. It dispatches `ANK1` to `J3DAnmKeyLoader_ReadANK1` (`801C608C`), `TTK1` to `J3DAnmKeyLoader_ReadTTK1` (`801C6128`), `PAK1` to
`J3DAnmKeyLoader_ReadPAK1` (`801C631C`), `CLK1` to `J3DAnmKeyLoader_ReadCLK1` (`801C6424`) and `TRK1` to `J3DAnmKeyLoader_ReadTRK1` (`801C6490`). The loaders copy header
fields into the object and turn table offsets into pointers that point into the file.

Every animation object starts with the same `J3DAnmBase` fields:

| Off | Field |
|---|---|
| +0x0 | u8 loop mode |
| +0x2 | s16 frame count |
| +0x4 | f32 current frame (initialised to 0.0) |
| +0x8 | kind |
| +0xC | vtable |

## Tracks and keys

A track describes one animated scalar: one axis of S, R or T, or one colour channel. Each track
is 6 bytes:

| Off | Type | Field |
|---|---|---|
| 0 | u16 | key count *n* |
| 2 | u16 | index of the first value in the value table for this component |
| 4 | u16 | tangent mode |

The key count decides how the track is read:

- **n = 0:** the default value is used. That is 1.0 for scale and 0 for rotation, translation
  and colour. No file in this game uses it.
- **n = 1:** the value is a constant, `table[index]`. The tangent mode doesn't matter here.
- **n ≥ 2:** *n* keys start at `table[index]`. With tangent mode 0, each key is 3 values:
  (time, value, slope), and the slope serves as both the in-slope and the out-slope. With
  tangent mode 1, each key is 4 values: (time, value, in-slope, out-slope).

Key times are stored in the same table as the values. That makes them f32 in the f32 tables
(scale, translation) and s16 in the s16 tables (rotation, colour). The value-table sizes in the
headers are exact: in every file, the tracks use precisely the stated number of entries.

### Evaluation (`J3DAnm_InterpKeyF32` (`801CA398`) for f32 tables, `J3DAnm_InterpKeyS16` (`801CA06C`) for s16 tables)

1. If `frame < key[0].time`, the result is `key[0].value`.
2. If `key[n-1].time <= frame`, the result is `key[n-1].value`.
3. Otherwise, a binary search finds the last key whose time is ≤ the frame (keep a base and a
   count; while count > 1, step to base + count/2 if that key's time ≤ frame). The result is a
   cubic Hermite between that key and the next.

The Hermite is `J3D_Hermite` (`801CDF34`). It takes f1 = frame, then f2–f4 = (t0, v0, out0) and f5–f7 =
(t1, v1, in1). With `x = frame − t0`, `d = t1 − t0` and `u = x/d`:

```
value = v0·(2u³ − 3u² + 1) + v1·(3u² − 2u³) + out0·(x − 2x²/d + x³/d²) + in1·(x³/d² − x²/d)
```

This is the standard Hermite basis with the slopes given in value units per frame, so they get
multiplied by `d`. The constants 1, 2, 3 and −2 are at `lbl_804DD658..664`.

### What each kind does with the value

- **Rotation (ANK1, TTK1):** the result is converted to an integer by truncating toward zero
  (`fctiwz`). It is then shifted left by the header's rotation shift and sign-extended to s16,
  where 0x8000 = 180°. A constant goes through the same shift and wrap. Values are therefore
  stored at 1/2^shift of their real size.
- **Material colour (PAK1, `J3DAnmColorKey_GetColor` (`801C9460`)):** a keyed result is clamped to 0..255 and truncated
  to a u8.
- **TEV colour register (TRK1, `J3DAnmTevRegKey_GetTevColor` (`801C98D0`)):** a keyed result is clamped to −1024..1023 (the
  signed 10-bit TEV range, `lbl_804DD5FC`/`lbl_804DD600`) and stored as s16.
- **Konst colour (TRK1, `J3DAnmTevRegKey_GetKColor` (`801C9C2C`)):** a keyed result is clamped to 0..255.
- **Constant colours (all three colour kinds):** the code keeps only the low byte of the stored
  s16 (`clrlwi r0, r0, 24`). For TEV registers, that means a negative constant would not survive.
  No constant in the game's files is negative.

## ANK1 (`.bck`, `J3DAnmKeyLoader_ReadANK1` (`801C608C`), evaluated by `J3DAnmTransformKey_CalcTransform` (`801C84BC`))

| Off | Type | Field | Stored in object |
|---|---|---|---|
| 0x08 | u8 | loop mode | +0x00 |
| 0x09 | u8 | rotation shift | +0x24 |
| 0x0A | s16 | frame count | +0x02 |
| 0x0C | u16 | joint count | +0x22 |
| 0x0E | u16 | scale-table size | — |
| 0x10 | u16 | rotation-table size | — |
| 0x12 | u16 | translation-table size | — |
| 0x14 | u32 | joint-entry table | +0x28 |
| 0x18 | u32 | scale values (f32) | +0x10 |
| 0x1C | u32 | rotation values (s16) | +0x14 |
| 0x20 | u32 | translation values (f32) | +0x18 |

Each joint entry is 0x36 bytes: nine tracks in the order X(S, R, T), Y(S, R, T), Z(S, R, T).
So X scale is at +0x00, X rotation at +0x06, X translation at +0x0C, Y scale at +0x12, and so on.
Joints are indexed by JNT1 joint number.

`fn_801C84BC(this, frame, joint, J3DTransformInfo*)` fills in this structure:

| Off | Field |
|---|---|
| 0x00 | f32 scale[3] |
| 0x0C | s16 rot[3] |
| 0x14 | f32 trans[3] |

`J3DAnmTransform_GetTransform` (`801CA69C`) is the plain `getTransform(joint, info)`, which calls it with the object's
current frame (+4).

The result replaces the joint's bind S/R/T. `J3DMtxCalcAnm_Create` (`801CC844`) builds the animated matrix calculator
from the INF1 calc type: `J3DMtxCalcBasicAnm`, `J3DMtxCalcSoftimageAnm` or
`J3DMtxCalcMayaAnm`. The decoder builds the local matrix the same way as the bind matrix,
`T·Rz·Ry·Rx·S`, and ignores the Softimage/Maya scale-compensation differences.

## TTK1 (`.btk`, `J3DAnmKeyLoader_ReadTTK1` (`801C6128`), evaluated by `J3DAnmTextureSRTKey_CalcTransform` (`801C89A8`))

| Off | Type | Field | Stored in object |
|---|---|---|---|
| 0x08 | u8 | loop mode | +0x00 |
| 0x09 | u8 | rotation shift (1 in every file) | +0x10 |
| 0x0A | s16 | frame count | +0x02 |
| 0x0C | u16 | 3 × number of texture-matrix entries | +0x14 |
| 0x0E / 0x10 / 0x12 | u16 | scale / rotation / translation table sizes | +0x1C / +0x1E / +0x20 |
| 0x14 | u32 | entry table (0x36 bytes each, laid out like ANK1) | +0x18 |
| 0x18 | u32 | u16 material index per entry | +0x34 |
| 0x1C | u32 | material name table | +0x38 |
| 0x20 | u32 | u8 texture-matrix slot (0–9) per entry | +0x30 |
| 0x24 | u32 | f32 centre[3] per entry | +0x3C |
| 0x28 / 0x2C / 0x30 | u32 | scale (f32) / rotation (s16) / translation (f32) values | +0x24 / +0x28 / +0x2C |
| 0x34–0x5B | | the same block again for post texture matrices (counts at 0x34–0x3A, offsets 0x3C–0x58) | +0x40…+0x68 |

Notes:

- **Entry count:** the count at +0x0C is per axis. `J3DAnmTextureSRTKey_BindByName` (`801C97AC`) and `J3DMatAnm_AttachTexSRT` (`801C6E54`) divide it by
  3 (`mulhw` by 0x55555556).
- **What the game reads:** `fn_801C89A8(this, frame, entry, J3DTextureSRTInfo*)` uses only five
  of the nine tracks:
  - X scale → U scale (output +0x0)
  - Y scale → V scale (output +0x4)
  - Z rotation → rotation (output +0x8)
  - X translation → U translation (output +0xC)
  - Y translation → V translation (output +0x10)

  `J3DAnmTextureSRTKey_CalcPostTransform` (`801C8C6C`) does the same for post matrices from the +0x58 table.
- **Post texture matrices:** none of the game's files have post-texture-matrix entries.
- **Slot ids:** the slot ids used are 0–4.

## PAK1 (`.bpk`, `J3DAnmKeyLoader_ReadPAK1` (`801C631C`), evaluated by `J3DAnmColorKey_GetColor` (`801C9460`))

| Off | Type | Field | Stored in object |
|---|---|---|---|
| 0x08 | u8 | loop mode | +0x00 |
| 0x09–0x0B | | 0xFF padding | |
| 0x0C | s16 | frame count (note: at +0x0C, not at +0x0A as in the others) | +0x02 |
| 0x0E | u16 | material entry count | +0x18 |
| 0x10 / 0x12 / 0x14 / 0x16 | u16 | R / G / B / A table sizes | +0x10…+0x16 |
| 0x18 | u32 | entry table (0x18 bytes: R, G, B, A tracks) | +0x34 |
| 0x1C | u32 | u16 material index per entry | +0x1C |
| 0x20 | u32 | material name table | +0x20 |
| 0x24 / 0x28 / 0x2C / 0x30 | u32 | R / G / B / A values (s16) | +0x24…+0x30 |

`J3DMatAnm_AttachColor` (`801C6DB0`) attaches each entry to material-animation slot +0x00, which is material colour 0.

## TRK1 (`.brk`, `J3DAnmKeyLoader_ReadTRK1` (`801C6490`), evaluated by `J3DAnmTevRegKey_GetTevColor` (`801C98D0`) / `J3DAnmTevRegKey_GetKColor` (`801C9C2C`))

| Off | Type | Field | Stored in object |
|---|---|---|---|
| 0x08 | u8 | loop mode | +0x00 |
| 0x09 | u8 | 0xFF | |
| 0x0A | s16 | frame count | +0x02 |
| 0x0C | u16 | TEV colour-register entry count | +0x10 |
| 0x0E | u16 | konst-colour entry count | +0x12 |
| 0x10–0x16 | u16 | register R / G / B / A table sizes | +0x14…+0x1A |
| 0x18–0x1E | u16 | konst R / G / B / A table sizes | +0x1C…+0x22 |
| 0x20 | u32 | register entry table (0x1C bytes) | +0x34 |
| 0x24 | u32 | konst entry table (0x1C bytes) | +0x38 |
| 0x28 / 0x2C | u32 | u16 material index per register / konst entry | +0x24 / +0x2C |
| 0x30 / 0x34 | u32 | register / konst material name tables | +0x28 / +0x30 |
| 0x38–0x44 | u32 | register R / G / B / A values (s16) | +0x3C…+0x48 |
| 0x48–0x54 | u32 | konst R / G / B / A values (s16) | +0x4C…+0x58 |

A 0x1C entry holds four tracks (R, G, B, A, 0x18 bytes), then a u8 register index at +0x18,
then 3 bytes of 0xFF.

`J3DMatAnm_AttachTevReg` (`801C7058`) attaches register entry *i* to material-animation slot `0xA0 + 4·reg`, which is
`tevColor[reg]`. Konst entries go to slot `0xB0 + 4·reg`, which is `kColor[reg]`.

## Binding to the model

- **Lookup by name.** The `…searchUpdateMaterialID` functions (`J3DAnmTextureSRTKey_BindByName` (`801C97AC`) for btk,
  `J3DAnmColorKey_BindByName` (`801C9080`) for bpk, `J3DAnmTevRegKey_BindByName` (`801C9F78`) for brk) look up each entry's material name in the
  model's material name table (`J3DModelData+0xA8`, searched by `JUTNameTab_GetIndex`). They then write
  the material index, or 0xFFFF, into the u16 index table. That table lives inside the file
  data. In the files, those tables always hold 0..n−1, so they are only placeholders.
- **Material animation block.** The game allocates a 0xC0-byte material-animation block per
  material (`J3DMatAnm_Init`). Its slots are:
  - +0x00: material colour
  - +0x08: 10 texture matrices
  - +0x30: 20 post texture matrices
  - +0x80: 8 texture numbers
  - +0xA0: 4 TEV colours
  - +0xB0: 4 konst colours
- **Texture-matrix entries.** `J3DMatAnm_AttachTexSRT` (`801C6E54`) attaches each texture-matrix entry to its
  material's slot `0x08 + 4·slot`. Slot id 0xFF skips the entry. It also copies the entry's
  centre into the material's `J3DTexMtx` (+4..+0xC), so the animation's centre replaces the
  centre from MAT3.
- **Joints.** Joints are bound by index.

## Frame stepping in the game

The loop-mode byte is copied to the animation object, but neither of the two managers found
reads it. Both wrap their counters:

- **Map J3D effects:** `MapEffect_StepFrames` (`801736E4`) adds 1 to an integer counter per animation and resets it
  to 0 when it reaches the frame count. `MapEffect_SetFrame` (`801734A8`) then stores the counter as the float frame
  (`anm+4`) before the model is calculated. The frames used are therefore 0…frameCount−1.
- **Sky boxes:** the update around `0x8002FC68` adds the config's f32 step (+0x48) to a float
  counter per animation. It resets the counter to 0.0 (`lbl_804DA110`) when the counter is
  ≥ frameCount.

Only loop modes 0 (28 files) and 2 (111 files) occur. The names `once` and `repeat` printed by
the decoder are the conventional J3D labels. In these code paths they make no difference.

There is a pattern among the 12 files (6 distinct) whose last key falls at `frameCount + 1`:
`scana`, `doki_a.bpk`, `sentaku.bpk`, `starbridge.bpk`, `icejail.bpk`, and the `hyochu` and
`tsurara_s` btk. All of them are loop mode 0, so their last key is never reached. `ef_ash_bomb.bck`
has a key at time −0.149.

## How the decoder applies animations

`J3DModel.apply_anim(anim, frame)` in `j3d.py` changes the model in place:

- **ANK1:** recomputes `joint_world` from the animated S/R/T, using `compute_joint_world`.
  Shapes, envelopes and the OBJ export follow the new pose.
- **TTK1:** for each entry, it takes the first material with that name and replaces
  `tex_mtx[slot]` with the entry's `center`, `scale` (U, V), `rot` and `trans` (U, V). The
  renderer's existing SRT-about-centre texture matrix uses them. Post-matrix tracks would only
  produce a warning, because none exist.
- **PAK1:** sets `mat_colors[0]`.
- **TRK1:** sets `tev_colors[reg]` or `k_colors[reg]`.

## Main.dol functions

Class names come from the RTTI strings and vtables in main.dol (`__vt__…`/`__RTTI__…` symbols
already in the repo). The role column gives our own descriptive names, based on what each
function does.

| Address | Role | Evidence |
|---|---|---|
| `J3DAnmLoader_Load` (`801C5574`) | Animation file loader: checks `J3D1` and dispatches on `bck1/bpk1/blk1/btk1/brk1` (key loader) or `bca1/bpa1/btp1/bla1` (full loader) | Magic immediates. Allocates each object and sets its vtable (`__vt__18J3DAnmTransformKey` etc.). Called by the sky loader (`SkyBox_Load` (`8002F4DC`)) and the effect loader (`MapEffect_Load` (`801730C4`)). |
| `J3DAnmKeyLoader_v15_Load` (`801C5F84`) | `J3DAnmKeyLoader_v15` load: loops over the chunks and dispatches on the tag | Slot 2 of `__vt__19J3DAnmKeyLoader_v15`. Immediates `ANK1 TTK1 PAK1 CLK1 TRK1`. |
| `J3DAnmFullLoader_v15_Load` (`801C5BF8`) | `J3DAnmFullLoader_v15` load | Slot 2 of `__vt__20J3DAnmFullLoader_v15`. Not used by any file in the game. |
| `J3DAnmKeyLoader_ReadANK1` (`801C608C`) | ANK1 header → `J3DAnmTransformKey` | Field copies in the ANK1 table above |
| `J3DAnmKeyLoader_ReadTTK1` (`801C6128`) | TTK1 header → `J3DAnmTextureSRTKey` | Field copies in the TTK1 table above. Creates two name tables (`JUTNameTab_SetResource`). |
| `J3DAnmKeyLoader_ReadPAK1` (`801C631C`) | PAK1 header → `J3DAnmColorKey` | Field copies in the PAK1 table above |
| `J3DAnmKeyLoader_ReadCLK1` (`801C6424`) | CLK1 header (cluster, no files) | +0x0A frames, +0x10 entry table, +0x14 f32 values |
| `J3DAnmKeyLoader_ReadTRK1` (`801C6490`) | TRK1 header → `J3DAnmTevRegKey` | Field copies in the TRK1 table above |
| `J3D_OffsetToPtr_AnmKeyTable`, `J3D_OffsetToPtr_F32`, `J3D_OffsetToPtr_S16`, `J3D_OffsetToPtr_U16`, … | `offset ? base + offset : NULL` helpers | |
| `J3DAnmTransformKey_CalcTransform` (`801C84BC`) | `J3DAnmTransformKey` transform at a frame (virtual, slot 4) | Stride 0x36. Defaults 1.0/0/0. Rotation `<< (+0x24)`. |
| `J3DAnmTransform_GetTransform` (`801CA69C`) | `getTransform`: calls the slot above with the current frame (+4) | |
| `J3DAnm_InterpKeyF32` (`801CA398`) | Key search and interpolation for f32 tables | Key stride 12 (mode 0) or 16 (mode 1). Clamps before the first key and after the last. Binary search. |
| `J3DAnm_InterpKeyS16` (`801CA06C`) | The same for s16 tables | Stride 6 or 8. Converts s16 to float through the 0x43300000 trick. |
| `J3D_Hermite` (`801CDF34`) | Cubic Hermite | See the formula above |
| `J3DAnmTextureSRTKey_CalcTransform` (`801C89A8`) | Texture-matrix SRT at a frame | Stride 0x36: X/Y scale, Z rotation `<< (+0x10)`, X/Y translation |
| `J3DAnmTextureSRTKey_CalcPostTransform` (`801C8C6C`) | The same for post texture matrices | Uses the +0x58 table |
| `J3DAnmColorKey_GetColor` (`801C9460`) | Material colour at a frame | Stride 0x18. Clamps to 0..255 (`lbl_804DD5F8` = 255). |
| `J3DAnmTevRegKey_GetTevColor` (`801C98D0`) | TEV colour register at a frame | Stride 0x1C. Clamps to −1024..1023. |
| `J3DAnmTevRegKey_GetKColor` (`801C9C2C`) | Konst colour at a frame | Stride 0x1C, konst table (+0x38). Clamps to 0..255. |
| `J3DAnmTextureSRTKey_BindByName` (`801C97AC`) | btk: material lookup by name | Divides the count by 3. Covers both the normal and post blocks. |
| `J3DAnmColorKey_BindByName` (`801C9080`), `J3DAnmTevRegKey_BindByName` (`801C9F78`) | bpk / brk: material lookup by name | Called next to the matching attach function in `MapEffect_Load` (`801730C4`) |
| `J3DMatAnm_AttachTexSRT` (`801C6E54`) | Attaches btk entries to material-animation texture-matrix slots and copies the centres | |
| `J3DMatAnm_AttachColor` (`801C6DB0`) | Attaches bpk entries to material-animation slot 0 (material colour) | |
| `J3DMatAnm_AttachTevReg` (`801C7058`) | Attaches brk entries to the TEV-colour (+0xA0) and konst (+0xB0) slots by register index | |
| `J3DMtxCalcAnm_Create` (`801CC844`) | Creates `J3DMtxCalc{Basic,Softimage,Maya}Anm` from the INF1 calc type for a bck | Vtables |
| `MapEffect_Load` (`801730C4`) | Map J3D-effect loader: model, then bck, btk, bpk, brk | Calls `J3DAnmLoader_Load` (`801C5574`) and the bind and attach functions above |
| `MapEffect_StepFrames` (`801736E4`) / `MapEffect_SetFrame` (`801734A8`) | Effect update: advances the integer counters with a wrap, then sets `anm->frame` | |
| `SkyBox_Load` (`8002F4DC`), `SkyBox_Init` (`8002F924`) | Sky-box loader and init: config table `SkyBox_DescByMap`, f32 frame step at config +0x48 | |

## Validation

The scratch script `/tmp/claude-0/s/870687023889/scratchpad/agentJ3DANIM/validate.py` produced
these results:

- **Parsing:** 139 / 139 files parse (88 distinct): 26 bck, 74 btk, 33 bpk, 6 brk. No file fails.
- **Track checks:** every track lies inside its value table, and every tangent mode is 0 or 1.
  Key times are strictly increasing. For each file, the largest index used equals the header's
  table size exactly.
- **Track counts:** 1,945 constant tracks and 811 keyed tracks. Of the keyed tracks, 109 use
  shared slopes and 702 use separate in/out slopes. There are no default (count-0) tracks. The
  most keys on one track is 123.
- **Rotation shifts:**
  - ANK1: 0 in 21 files, 1 in 4 (`reikidan` ×4), 3 in 1 (`k_vrbx`)
  - TTK1: 1 in every file
- **Binding:** every animation binds to the `.bmd` in its folder. bck joint counts match, and
  every btk/bpk/brk material name exists in the model.
- **Bind pose:** at frame 0, the bck pose equals the JNT1 bind pose for 50 of 53 joints. The
  exceptions are `k_vrbx` `tb`, `tsurara_s` `tsurara` and `core_efw` `den`, which start
  elsewhere. This includes `k_vrbx` (shift 3) and `reikidan` (shift 1), which confirms the
  rotation shift.
- **Rendered frames:** the scratch folder holds `anim_contact_sheet.png`, `small_sheet.png`,
  `koopa_sheet.png` and `effects_sheet.png`. They were inspected:
  - `door.bck`: the handle turns between frames 330 and 380, and the door swings open slightly
    by frame 418.
  - `warp` (bck + brk + 2 btk): at frame 0 it is invisible. The brk alpha of `tevColor[0]` rises
    from 0 to 255 by frame 90 and the warp fades in. The btk scaling turns the star dots into
    streaks. This also supports the mapping of `tevColor[0]` to TEV register C0/A0, because the
    material's stage 0 multiplies A0 by the texture alpha.
  - `vrKoopa`: the flame layers scroll and the `tb` column moves around the horizon.
  - Several effects that were invisible at rest now appear. `kun_g`, `starbridge`, `ef_ash_bomb`
    and `snet_b` fade in through bpk/brk alpha, `core_ef` pulses through bpk, and `mopat` grows
    light columns through the bck scale.
  - `lg_icestate` stays invisible. Its NRM-sourced texgen is only approximated by the renderer.
    This is not an animation problem.

## Unknowns

- What the loop-mode byte does, if anything reads it. The two managers found ignore it.
- How `Effect/door.bck` and `Effect/effect.btk` are loaded (their names aren't literal strings
  in main.dol).
- The exact `J3DTexMtx` calculation for each MAT3 texture-matrix `info` mode. The renderer
  keeps its SRT-about-centre approximation, so scroll direction and speed are right but pivot
  details may differ.
- Softimage/Maya scale compensation for animated joints (INF1 calc types 1 and 2) isn't
  modelled.
- Whether the low-byte handling of constant TEV-register values is intended. It doesn't matter
  for this game's data.
- The CLK1 (cluster) and full-frame formats are not decoded, because no files use them.

## Sources

No external documentation was used. Every layout and rule above was read from this game's
main.dol: the loaders and evaluators listed above, and the RTTI and vtable names already in
the disassembly. All of it was then checked against the 139 files.
