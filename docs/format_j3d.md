# J3D models (`.bmd`)

JSystem J3D is Nintendo's general GameCube model library. Luigi's Mansion ships 110 `.bmd`
files (73 distinct after removing duplicates between archives). They are mostly skyboxes
(`Iwamoto/vr*.szp`, `game.szp:data/iwamoto/vrbox`), small props in `kt_static/`, collectible
items, and particle-like "J3D effects" in `map*.szp:*/j3d_effect/`. Rooms and most characters
use the game's own `.mdl` format instead (see `tools/formats/mdl.py`).

Decoder: `tools/formats/j3d.py`

```
python3 tools/formats/j3d.py info   FILE
python3 tools/formats/j3d.py obj    FILE OUTDIR        # OBJ + MTL + one PNG per TEX1 entry
python3 tools/formats/j3d.py textures FILE OUTDIR
python3 tools/formats/j3d.py render FILE OUT.png [--size WxH] [--view auto|sky|orbit] [--yaw D] [--pitch D] [--flat]
```

`FILE` can be a plain file or an archive member, written as `ARCHIVE.szp:member/path.bmd`. The
archive goes through Yay0 and RARC first.

Animations (`.bck`/`.btk`/`.bpk`/`.brk`) are documented in [format_j3d_anim.md](format_j3d_anim.md) and are applied with `render`/`obj --anim FILE --frame N`.

## Versions

| Magic | Count | Material chunk | Loader chosen in main.dol |
|---|---|---|---|
| `J3D2bmd3` | 102 | `MAT3` | `J3DModelLoader_v26` |
| `J3D2bmd2` | 8 (`Effect/door.bmd`, `Effect/effect.bmd`, `ef_ash_bomb`, `sentaku`) | `MAT2` | `J3DModelLoader_v21` |

Every file contains these 8 chunks in this order:
`INF1 VTX1 EVP1 DRW1 JNT1 SHP1 MAT3|MAT2 TEX1`.
No file has `MDL3`, which is only used by `bdl` files.

## Loader in main.dol

| Address | Role (our names) | Evidence |
|---|---|---|
| `J3DModelLoader_SelectByMagic` (`801C3CC0`) | Chooses the loader from the magic. `J3D1bmd1` gets null, `J3D2bmd2` gets `__vt__18J3DModelLoader_v21`, `J3D2bmd3` gets `__vt__18J3DModelLoader_v26`. | Compares against `0x4A334432`/`0x626D6432`/`0x626D6433`. |
| `J3DModelLoader_Load` (`801C3DC4`) | Shared `load`. Starts at file+0x20 and loops over `count` (file+0x0C) chunks, stepping by the chunk size at +4. It dispatches on the tag. | Immediates for INF1 VTX1 EVP1 DRW1 JNT1 SHP1 TEX1 MAT2 MAT3. MAT3 goes through vtable slot +0x10 and MAT2 through slot +0x14. |
| `J3DModelLoader_ReadINF1` (`801C3FD4`) | INF1 | flags u16 at +8. The low nibble selects the matrix calculator: 0 `J3DMtxCalcBasic`, 1 `J3DMtxCalcSoftimage`, 2 `J3DMtxCalcMaya`. Packet count at +0xC, vertex count at +0x10, hierarchy offset at +0x14. |
| `J3DModelLoader_ReadVTX1` (`801C4198`) | VTX1 | Reads offsets +8 (format), +0xC pos, +0x10 nrm, +0x14 nbt, +0x18 two colours, +0x20 eight texcoords. The normal count is `(next_nonzero_offset - nrm)/12 + 1`. |
| `J3DModelLoader_ReadEVP1` (`801C4320`) | EVP1 | count u16 +8, then offsets at +0xC/+0x10/+0x14/+0x18. |
| `J3DModelLoader_ReadDRW1` (`801C43B0`) | DRW1 | count u16 +8, then offsets at +0xC (flags) and +0x10 (indices). |
| `J3DModelLoader_ReadJNT1`, `J3DJointFactory_CreateJoint` | JNT1 | count +8, entries +0xC, remap +0x10, names +0x14. Each joint is a 0x40-byte entry. A byte value of 0xFF at +2 is turned into 0. |
| `J3DModelLoader_ReadSHP1`, `J3DShapeFactory_Ctor`, `J3DShapeFactory_CreateShape`, `J3DShapeFactory_NewShapeMtx`, `J3DShapeFactory_NewShapeDraw` | SHP1 | Shapes are created by walking the INF1 hierarchy for node type 0x12. The shape entry stride is 0x28. Matrix type 0/1/2/3 creates `J3DShapeMtx`, `…BBoard`, `…YBBoard` or `…Multi`. MtxInit and DrawInit entries are 8 bytes each. |
| `J3DModelLoader_v26_ReadMAT3` + `J3DMat3_FactoryCtor` | MAT3 (v26) | The factory ctor stores all 30 table offsets (see below). Material entries are 0x14C bytes. |
| `J3DModelLoader_v21_ReadMAT2` + `J3DMat2_FactoryCtor` | MAT2 (v21) | 27 table offsets. Material entries are 0x138 bytes. |
| `J3DModelLoader_ReadTEX1` (`801C4B30`) | TEX1 | count +8, BTI headers +0xC, names +0x10. |
| `J3DMat_CountUniqueEntries` (`801C0894`) | Counts the distinct material entries: the first index `i` where `remap[i] < i`. | |
| `J3DMat3_GetCullMode`, `J3DMat3_GetColorChanNum`, `J3DMat3_GetTexGenNum`, `J3DMat3_GetTexCoord`, `J3DMat3_GetColorChan`, `J3DMat3_GetMatColor`, `J3DMat3_GetTexNo` | MAT3 field accessors | Read cull index at +1, numChans at +2, numTexGens at +3, texcoord gens at +0x28 (4-byte table entries), colour channels at +0xC (8-byte entries; byte 5 = 0xFF is turned into 0), mat colours at +8 (RGBA8), texNo at +0x84 (u16 table). |
| `J3DMat2_GetTexNo` (`801C3444`) | MAT2 texNo accessor | entry stride 0x138, texNo at +0x70, table at MAT2+0x3C. |
| `J3DDrawBuf_DrawReverse` etc. (`J3DDrawBuf_EntryPtmfConsts`, `J3DDrawBuf_EntryPtmfs`) | J3D draw-buffer sort/draw method tables | Not decoded further. See "Unknowns". |

## Common conventions

- Everything is big-endian.
- File header (0x20 bytes): `"J3D2"`, `"bmd2"|"bmd3"`, u32 file size, u32 chunk count, `"SVR3"` followed by 0xFF padding.
- Every chunk starts with a 4-byte tag and a u32 size that includes the 8-byte chunk header. Offsets inside a chunk are relative to the chunk start. A zero offset means the table is absent.
- Many chunks have an index remap table (u16 per element) that points into deduplicated entry data.
- Name tables: u16 count, u16 pad (0xFFFF), then `count` × (u16 hash, u16 string offset from the table start), then NUL-terminated strings.
- Unused space is filled with the ASCII text `This is padding data to align`.

## INF1

| Off | Type | Field |
|---|---|---|
| 0x08 | u16 | flags. The low 4 bits are the matrix-calc type (0 basic, 1 Softimage, 2 Maya). |
| 0x0C | u32 | packet count. This equals the total number of SHP1 matrix groups in all 110 files. |
| 0x10 | u32 | vertex count. This equals the highest POS index + 1 in all 110 files. |
| 0x14 | u32 | hierarchy offset |

The hierarchy is a list of (u16 type, u16 index) pairs:

| Type | Meaning |
|---|---|
| 0x00 | end of list |
| 0x01 | open children (push) |
| 0x02 | close children (pop) |
| 0x10 | joint |
| 0x11 | material |
| 0x12 | shape |

A shape is drawn with the nearest material above it in the tree, and joints nest the same way.

## VTX1

| Off | Field |
|---|---|
| 0x08 | vertex format list |
| 0x0C | POS array |
| 0x10 | NRM array |
| 0x14 | NBT array |
| 0x18, 0x1C | CLR0, CLR1 arrays |
| 0x20–0x3C | TEX0–TEX7 arrays |

The format list has 16-byte entries: u32 attribute, u32 component count, u32 component type, u8 fraction shift, then pad. The list ends with attribute 0xFF.

- **Attributes** (GXAttr numbering): 9 POS, 10 NRM, 11/12 CLR0/1, 13–20 TEX0–7.
- **Component counts:**
  - POS: 0 = XY, 1 = XYZ.
  - NRM: 0 = XYZ.
  - CLR: 0 = RGB, 1 = RGBA.
  - TEX: 0 = S, 1 = ST.
- **Component types:** 0 u8, 1 s8, 2 u16, 3 s16, 4 f32. Integer values are divided by `1 << shift`.
- **Colour types:** 0 RGB565, 1 RGB8, 2 RGBX8, 3 RGBA4, 4 RGBA6, 5 RGBA8.

An array's length isn't stored. It runs until the next non-zero offset or the end of the chunk.

Formats found in this game:

- POS: f32, or s16 with shift 5/9/10.
- NRM: s16 with shift 14 or 15, or f32.
- CLR0: RGBA8.
- TEX0/TEX1: s16 with shift 8.

**NBT:** six coin/medal models (`coin`, `gold`, `ele*`) have data in the NBT slot (+0x14) but no format entry for attribute 25. Their SHP1 descriptors use attribute 25 (GX_VA_NBT). The data uses the NRM type and shift, with 9 components (normal, binormal, tangent) per index. That reading makes every index in all files fall within range, and indices exceed the NRM array if you read them any other way.

## EVP1 (skinning envelopes)

| Off | Field |
|---|---|
| 0x08 | u16 envelope count |
| 0x0C | u8 joint count per envelope |
| 0x10 | u16 joint indices |
| 0x14 | f32 weights |
| 0x18 | inverse bind matrices: 3×4 f32, one per joint index |

Only 3 distinct models are skinned: `pipe`, `suikom_new1` and `koopa_sui`. In all of them the weights sum to 1.0. `joint_world @ inverse_bind` comes out as the identity to within 1e-4, which checks the joint matrix convention below.

## DRW1

| Off | Field |
|---|---|
| 0x08 | u16 count |
| 0x0C | u8 flag per entry (0 = joint, 1 = envelope) |
| 0x10 | u16 joint or envelope index |

## JNT1

The header has the count at +0x08, then entries at +0x0C, the remap table at +0x10 and the name table at +0x14.

Each entry is 0x40 bytes:

| Off | Type | Field |
|---|---|---|
| 0x00 | u16 | matrix type. Values 0, 1 and 2 occur here; the meaning is unconfirmed. |
| 0x02 | u8 | "don't inherit parent scale" flag. The loader maps 0xFF to 0. |
| 0x04 | f32×3 | scale |
| 0x10 | s16×3 | rotation, where 0x8000 = 180° |
| 0x18 | f32×3 | translation |
| 0x24 | f32 | bounding radius |
| 0x28 | f32×6 | bounding box min/max |

The bind matrix is `T · Rz · Ry · Rx · S`, and the world matrix is `parent_world · local`. The inverse-bind check under EVP1 confirms this.

## SHP1

The header has the count at +0x08, then these table offsets:

| Off | Table |
|---|---|
| 0x0C | shape entries |
| 0x10 | remap |
| 0x14 | names (0 in this game) |
| 0x18 | vertex descriptor lists |
| 0x1C | u16 matrix table |
| 0x20 | display-list data |
| 0x24 | MtxInit |
| 0x28 | DrawInit |

Shape entry (0x28 bytes):

| Off | Type | Field |
|---|---|---|
| 0x00 | u8 | matrix type: 0 normal, 1 billboard, 2 Y-billboard, 3 multi |
| 0x02 | u16 | matrix-group count |
| 0x04 | u16 | byte offset of the descriptor list |
| 0x06 | u16 | first MtxInit |
| 0x08 | u16 | first DrawInit |
| 0x0C | f32 | radius |
| 0x10 | f32×6 | bounding box |

Other entry formats:

- **Descriptor:** (u32 attr, u32 type) pairs ending with attr 0xFF. Type 1 is direct, 2 is index8, 3 is index16. Only PNMTXIDX is direct in this game.
- **MtxInit:** u16 use-matrix (a DRW1 index, used by non-multi shapes), u16 count, u32 first matrix-table index.
- **DrawInit:** u32 display-list size, u32 offset.
- **Matrix table:** DRW1 indices. 0xFFFF means "keep the previous group's slot".

The display list is a series of primitives. Each is `op` (0x80 quads, 0x90 tris, 0x98 strip, 0xA0 fan, and lines/points), then a u16 vertex count, then the vertices in descriptor order. 0x00 bytes are padding. PNMTXIDX is the matrix slot × 3.

GX front faces are clockwise on screen. The renderer culls with that rule, and closed models such as the coin and gems draw correctly. The OBJ export reverses the winding to the usual counter-clockwise order.

## MAT3 / MAT2

MAT3 has 30 table offsets starting at +0x0C. These were confirmed against `J3DMat3_FactoryCtor`:

| # | Off | Table | # | Off | Table |
|---|---|---|---|---|---|
| 0 | 0x0C | material entries (0x14C) | 15 | 0x48 | texNo (u16 TEX1 index) |
| 1 | 0x10 | remap | 16 | 0x4C | TEV order (texcoord, texmap, channel) |
| 2 | 0x14 | names | 17 | 0x50 | TEV colours (s16 RGBA) |
| 3 | 0x18 | indirect (used only if `off18 - off14 > 4`; in these files it equals the name offset, so it's absent) | 18 | 0x54 | konst colours (RGBA8) |
| 4 | 0x1C | cull mode (u32) | 19 | 0x58 | TEV stage count (u8) |
| 5 | 0x20 | material colours (RGBA8) | 20 | 0x5C | TEV stages (0x14 bytes) |
| 6 | 0x24 | channel count (u8) | 21 | 0x60 | swap modes |
| 7 | 0x28 | colour channels (8 bytes) | 22 | 0x64 | swap tables |
| 8 | 0x2C | ambient colours | 23 | 0x68 | fog |
| 9 | 0x30 | lights | 24 | 0x6C | alpha compare (8 bytes) |
| 10 | 0x34 | texgen count (u8) | 25 | 0x70 | blend (type, src, dst, logic op) |
| 11 | 0x38 | texgens (type, src, mtx) | 26 | 0x74 | Z mode (enable, func, update) |
| 12 | 0x3C | post texgens | 27 | 0x78 | Z-compare location (u8) |
| 13 | 0x40 | texture matrices (0x64 bytes) | 28 | 0x7C | dither (u8) |
| 14 | 0x44 | post texture matrices | 29 | 0x80 | NBT scale |

MAT2 (`J3DMat2_FactoryCtor`) is the same list without indirect, ambient and lights (27 offsets: 0x0C…0x74). Its material entries are 0x138 bytes because the ambient[2] and light[8] index fields are dropped. The texNo field moves from +0x84 to +0x70, which `J3DMat2_GetTexNo` (`801C3444`) confirms.

Material entry (MAT3; the offsets used by the decoder):

| Off | Field |
|---|---|
| 0x00 | flag (1 opaque, 4 translucent) |
| 0x01 | cull index |
| 0x02 | channel-count index |
| 0x03 | texgen-count index |
| 0x04 | TEV-count index |
| 0x05 | Z-compare-location index |
| 0x06 | Z-mode index |
| 0x07 | dither index |
| 0x08 | matColor[2] |
| 0x0C | colorChan[4] |
| 0x14 | ambColor[2] |
| 0x18 | light[8] |
| 0x28 | texCoord[8] |
| 0x38 | postTexCoord[8] |
| 0x48 | texMtx[10] |
| 0x5C | postTexMtx[20] |
| 0x84 | texNo[8] |
| 0x94 | kColor[4] |
| 0x9C | kColorSel[16] (u8) |
| 0xAC | kAlphaSel[16] (u8) |
| 0xBC | tevOrder[16] |
| 0xDC | tevColor[4] |
| 0xE4 | tevStage[16] |
| 0x104 | tevSwapMode[16] |
| 0x124 | tevSwapTable[4] |
| 0x12C | 12 unknown u16 |
| 0x144 | fog |
| 0x146 | alphaComp |
| 0x148 | blend |
| 0x14A | NBT scale |

Index fields are u16 unless marked u8. 0xFFFF or 0xFF means none.

Other entry layouts:

- **TEV stage (0x14 bytes):** unknown u8, then colour a/b/c/d, op, bias, scale, clamp, out register, then alpha a/b/c/d, op, bias, scale, clamp, out register, then unknown u8.
- **Texture matrix (0x64 bytes):** u8 projection, u8 info, pad, f32 centre[3], f32 scale[2], s16 rotation, pad, f32 translation[2], f32 effect matrix[16].
- **Colour channel (8 bytes):** lighting enable, material source, light mask, diffuse function, attenuation function, ambient source, then pad.

Notes:

- There are no field accessors for ambient colour or light in the MAT3 factory. In `k_vrbx.bmd` the offsets for both tables point inside the colour-channel table. The decoder parses them but doesn't use them.
- MAT2 files store 0xFF in kColorSel/kAlphaSel and in the colour-channel ambient source.

## TEX1

| Off | Field |
|---|---|
| 0x08 | u16 count |
| 0x0C | 0x20-byte BTI headers |
| 0x10 | names |

The image and palette offsets inside each BTI header are relative to that header, so `tools/formats/bti.py` decodes them directly. Duplicate textures are stored once per material use. TEV sampling treats I4/I8 intensity as alpha too, which effect materials need. PNG exports keep `gxtexture`'s opaque convention.

## Renderer

`render` is a numpy rasteriser with:

- perspective-correct interpolation and near-plane clipping
- GX culling
- an approximation of the TEV:
  - all 16 stages, with colour and alpha inputs and konst selection
  - swap tables, bias/scale/clamp, and output registers
  - texgens from TEXn, a sphere-map approximation for POS/NRM sources, and SRTG from COLOR0
  - texture-matrix SRT
- alpha compare, Z mode, and blend factors

The initial TEV registers are tevColor[0..2] → REG0..2 and tevColor[3] → PREV. This mapping is assumed; it fits the data, because tevColor[3] is (0,0,0,0) in all 248 materials.

Opaque materials (flag ≠ 4) are drawn before translucent ones. For skyboxes (`--view sky`, chosen automatically for `vr*` names), four 90° views from the model centre are stitched side by side. Shapes are painted largest first, because most sky layers have Z-compare off and the game's real draw-buffer order isn't modelled. Billboard shapes are drawn unrotated, and lights are a fixed directional light plus 0.3 ambient.

## Validation

The scratch script `/tmp/claude-0/s/870687023889/scratchpad/agentJ3D/validate.py` checks:

- all chunks parse
- the display lists of all 248 shapes decode with no unknown opcodes
- every vertex index is within its array, and every DRW1 and texNo index is valid
- every texture decodes

Results:

- **110 / 110 files parse completely.** That is 25,542 triangles, 248 shapes, 248 materials, 369 joints and 599 TEX1 entries.
- All 73 distinct models render. A contact sheet was produced and inspected. Recognisable output includes:
  - the door (bmd2/MAT2)
  - the coin and the G-mark bills
  - the gems, pearls, hearts and gold bar
  - the fire/water/ice element medals
  - icicles, the moon glow, the ghost-ball cores
  - four skyboxes: two blue night-sea skies with a moon, a purple one, and a fire horizon (`vrKoopa`)
- About 10 effect models (for example `warp`, `telshu`, `lg_icestate`, `oryap`) come out invisible in their rest state. Their TEV colour or konst alpha is 0 and is driven by `.brk` animations. `render --flat` shows their geometry.
- `obj` output was checked for `door` (bmd2, 960 triangles) and `vrball01`: all face indices resolve.

## Unknowns

- The JNT1 matrix-type field (values 0/1/2) and how billboard joints interact with it.
- The 12 unknown u16 at material +0x12C (`0x1080` repeated in `coin.bmd`).
- The unknown bytes at TEV-stage +0x00 and +0x13 (always 0xFF here).
- Post-texgen and post-texmtx contents.
- The exact `J3DTexMtx` calculation for each `info` mode (an SRT about the centre is used).
- Fog.
- Which J3D draw-buffer sort mode the game uses for skyboxes, which sets the real layer order.
- Whether REG/PREV are initialised from tevColor as assumed above.

## Sources

The general J3D/GX knowledge comes from these public pages. No game-specific source was used.

- CloudModding TWW wiki, "BMD and BDL", <https://wiki.cloudmodding.com/tww/BMD_and_BDL>. It confirmed:
  - INF1 node types
  - VTX1 offset slots and format entries
  - EVP1/DRW1/JNT1 headers and joint fields
  - SHP1 header, shape entry and matrix data
  - display-list opcodes
  - 0xFFFF matrix-table carry-over
  - MAT3 entry size 0x14C and the texNo/tevOrder/tevColor/tevStage offsets
  - the TEX1 header
- Luma's Workshop wiki, "BMD/BDL (File Format)", <https://lumasworkshop.com/wiki/BMD/BDL_(File_Format)>. It confirmed:
  - the magic-to-loader version mapping (bmd2 = v21, bmd3 = v26)
  - the SVR3 header
  - EVP1 u16 joint indices, u8 sizes and f32 weights
  - the inherit-scale flag
- GX enumerations (attributes, component and colour types, TEV inputs and ops, blend and compare functions) are general GameCube GX knowledge. They were checked against how the data behaves when rendered.

Everything in the "Loader in main.dol" table was read from this game's own disassembly.
