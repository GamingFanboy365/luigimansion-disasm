# Model format (`.mdl`, magic `04 B4`)

Decoder: [`tools/formats/mdl.py`](../tools/formats/mdl.py)
(`info`, `obj`, `render`). It accepts a bare `.mdl`, a Yay0 `.szp`, or a
RARC archive (including RARC-wrapped `.mdl` files and nested archives such as
`Nakamura/gallery.bin`).

This page was worked out only from the disc files and the game's own loader
and draw code in `main.dol`. Function addresses are given so each claim can
be checked in `build/GLME01/asm`.

## Where the game reads it

| Address | Role |
|---|---|
| `CharArc_Load` (`80061C94`) | Character archive loader. It walks the archive directories `/key`, `/sls`, `/slk`, `/txp` and `/model` (strings at `0x804D0814`..`0x804D0834`) and passes the first `/model` file to the relocator. |
| `Mdl_Relocate` (`80061B40`) | **Relocator.** Adds the file's base address to each header pointer in place, and to each entry of the texture offset table. If the pointer at `0x48` already has its top bit set, the file was relocated before and it returns. This gives the list of header pointers. |
| `MdlInst_Ctor` / `MdlInst_Init` | Model instance constructor (assert strings name `s3dmodel.cpp`). It allocates `joints + envelopes` matrices for each of four matrix arrays. |
| `MdlInst_CalcEnvelopes` (`80058850`) | Builds the envelope (weighted) matrices from the joint matrices, the inverse bind matrices, and the weight tables. |
| `Mdl_DrawOpa` (`80059C54`) / `Mdl_DrawXlu` (`80059F6C`) | Draw entry points (opaque and translucent passes). They set the vertex formats and `GXSetArray` for each attribute, then walk the node tree. |
| `Mdl_DrawNodeTree` (`80059AE8`) | Recursive node walk (first child, then next sibling). |
| `Mdl_DrawNodeOpa` (`800597C0`) / `Mdl_DrawNodeXlu` (`800598E0`) | Draws one node's draw elements. The first skips translucent materials, the second draws only those. |
| `Mdl_SetupMaterial` (`80058C30`) | Material setup: material colour, texture objects, and the TEV/texgen helpers `Mdl_SetupMaterialChannels`, `Mdl_SetupMaterialTevStages` and `Mdl_SetupEnvMapTexGenFromNormals`. |
| `Mdl_GetMaterialBlendClass` (`80058B90`) | Works out a material's transparency class (0 opaque, 1 alpha test, 2 blended). |
| `Mdl_SetShapeVtxDesc` (`80058A60`) | Vertex descriptor for one shape. |
| `Mdl_DrawShape` (`800595B8`) | Draws a shape: lighting channels, then its packets. |
| `Mdl_DrawPacket` (`80059468`) | Draws a packet: loads the matrix slots, sets the cull mode, calls `GXCallDisplayList` (`0x801F9F94`). |
| `Mdl_DrawSilhouette` (`8005A280`) | Single-colour (silhouette) pass. It moves the packet base past the first *n* packets and draws the same shapes with a position-only vertex. |

The GX functions it calls (`GXSetArray`, `GXSetVtxAttrFmt`, `GXSetVtxDesc`,
`GXCallDisplayList`) are named in `config/GLME01/symbols.txt`; the evidence
for each is in `docs/naming_log.md`.

## Header (0x80 bytes, big-endian)

| Off | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | u16 | magic `0x04B4` | every file; no code compares it |
| 0x02 | u16 | 0 | all files |
| 0x04 | u16 | triangle count of all shapes | equals the decoded triangle count in 718/718 files; no reader found |
| 0x06 | u16 | 0 | |
| 0x08 | u16 | joint (= node) count | matrix allocation `MdlInst_Init`; envelope base `MdlInst_CalcEnvelopes` (`80058850`) |
| 0x0A | u16 | packet count *n*; the packet table holds 2·*n* entries | relocator loop `Mdl_Relocate` (`80061B40`) (stride 0x20); `Mdl_DrawSilhouette` (`8005A280`) skips *n*·0x20 to reach the second set |
| 0x0C | u16 | envelope count | `MdlInst_CalcEnvelopes` (`80058850`) loop count |
| 0x0E | u16 | joint count again | equal to 0x08 in every file |
| 0x10 | u16 | position count | data size |
| 0x12 | u16 | normal count | `Mdl_SetShapeVtxDesc` (`80058A60`) turns the normal attribute on when it is non-zero |
| 0x14 | u16 | colour count | `Mdl_SetShapeVtxDesc` (`80058A60`) turns `CLR0` on when it is non-zero |
| 0x16 | u16 | texcoord count | `Mdl_SetShapeVtxDesc` (`80058A60`) turns `TEX0` on when it is non-zero |
| 0x18-0x1E | | 0 | all files |
| 0x20 | u16 | texture count | relocator loop over the table at 0x60 |
| 0x22 | u16 | 0 | |
| 0x24 | u16 | sampler count | section sizes (710/718 exact; the rest are padded) |
| 0x26 | u16 | shape count | section sizes |
| 0x28 | u16 | material count | section sizes (718/718) |
| 0x2A | u16 | draw-element count | equals the sum of the nodes' element counts in every file |
| 0x2C | u16 | 0 | |
| 0x30 | ptr | nodes, 0x10 bytes each | `Mdl_DrawOpa` (`80059C54`), `Mdl_DrawNodeTree` (`80059AE8`) |
| 0x34 | ptr | packets, 0x20 bytes each | stored to `Mdl_CurrentDrawData` and indexed in `Mdl_DrawPacket` (`80059468`) |
| 0x38 | ptr | inverse bind matrices, 3x4 f32, one per joint | `MdlInst_CalcEnvelopes` (`80058850`) |
| 0x3C | ptr | envelope weights, f32 | `MdlInst_CalcEnvelopes` (`80058850`) |
| 0x40 | ptr | envelope joint indices, u16 | `MdlInst_CalcEnvelopes` (`80058850`) |
| 0x44 | ptr | weights per envelope, u8 | `MdlInst_CalcEnvelopes` (`80058850`) |
| 0x48 | ptr | positions, 3 x f32 | `GXSetArray(POS, +0x48, 12)` |
| 0x4C | ptr | normals, 3 x f32 | `GXSetArray(NRM, +0x4C, 12)` and `GXSetArray(NBT, +0x4C, 12)` |
| 0x50 | ptr | colours, RGBA8 | `GXSetArray(CLR0, +0x50, 4)` |
| 0x54 | ptr | texcoords, 2 x f32 | `GXSetArray(TEX0, +0x54, 8)` |
| 0x58, 0x5C | ptr | unused (0 in every file; not relocated) | |
| 0x60 | ptr | texture table: u32 offsets, count at 0x20 | relocator, `Mdl_SetupMaterial` (`80058C30`) |
| 0x64 | ptr | unused (0) | |
| 0x68 | ptr | materials, 0x120 bytes each | `Mdl_SetupMaterial` (`80058C30`), `Mdl_GetMaterialBlendClass` (`80058B90`) |
| 0x6C | ptr | samplers, 8 bytes each | `Mdl_SetupMaterial` (`80058C30`) |
| 0x70 | ptr | shapes, 8 bytes each | `Mdl_DrawShape` (`800595B8`), `Mdl_SetShapeVtxDesc` (`80058A60`) |
| 0x74 | ptr | draw elements, 4 bytes each | `Mdl_DrawNodeOpa` (`800597C0`) |
| 0x78, 0x7C | ptr | unused (0) | |

Vertex formats (VTXFMT0, set in `Mdl_DrawOpa` (`80059C54`)): position `XYZ F32`, normal
`XYZ F32` (or `NBT3 F32` for some shapes), colour `RGBA8`, texcoord `ST F32`.
Every attribute is indexed with 16-bit indices.

## Nodes (0x10 bytes)

There is one node per joint. The node tree is stored depth-first.

| Off | Type | Meaning |
|---|---|---|
| 0x0 | s16 | own index (= joint / matrix index) |
| 0x2 | s16 | first child, **relative** to this node (0 = none; usually 1) |
| 0x4 | s16 | next sibling, relative to this node (0 = none) |
| 0x6 | u16 | flags. The low two bits pick the matrix mode in `Mdl_DrawPacket` (`80059468`). Mode 2 calls `Mdl_MakeYBillboardMtxs` first, likely a billboard. Only one node on the disc has a non-zero value. |
| 0x8 | u16 | draw-element count |
| 0xA | u16 | first draw element |
| 0xC | u32 | 0 |

## Draw elements (4 bytes) and shapes (8 bytes)

Draw element: `u16 material, u16 shape`.

Shape:

| Off | Type | Meaning |
|---|---|---|
| 0x0 | u32 | flags. Bit 24: lighting enabled (`Mdl_DrawShape` (`800595B8`) passes it to `GXSetChanCtrl`). Bit 25: the normal is `NBT3` (three u16 indices) (`Mdl_SetShapeVtxDesc` (`80058A60`)). Bits 8-15 are an attribute mask the renderer does not read (0x02 pos, 0x04 normal, 0x08 colour, 0x20 texcoord, 0x40 unknown). Bit 0: the shape uses more than one matrix (true for all 4949 shapes; not read). |
| 0x4 | u16 | packet count |
| 0x6 | u16 | first packet |

## Packets (0x20 bytes)

The table at 0x34 holds two sets of *n* packets (*n* = header 0x0A). A
shape's packet index *p* selects entry *p* in the normal passes
(`Mdl_DrawOpa` (`80059C54`) / `Mdl_DrawXlu` (`80059F6C`)). In the single-colour pass (`Mdl_DrawSilhouette` (`8005A280`)),
it selects entry *n + p*.

| Off | Type | Meaning |
|---|---|---|
| 0x00 | u32 | display list offset from the file start. It is **not** relocated: `Mdl_DrawPacket` (`80059468`) adds the model base at draw time. |
| 0x04 | u32 | display list size (`GXCallDisplayList`) |
| 0x08 | u16 | cull mode (`GXSetCullMode` through the table at `0x80218210`: 0 none, 1 front, 2 back, 3 all; a second row swaps front and back for mirrored draws) |
| 0x0A | u16 | number of matrix slots used (up to 10) |
| 0x0C | u16[10] | matrix index for each slot. Slot *i* is loaded as position/normal matrix `i*3`. `0xFFFF` = **load nothing**: the slot keeps whatever an earlier packet loaded. |

Matrix indices count joints first (`0 .. joints-1`), then envelopes
(`joints + e`). This is the layout of the instance matrix arrays allocated
in `MdlInst_Init`.

**Display lists** use the standard GX opcodes. On the disc, only `0x98`
(strip) and `0xA0` (fan) occur, plus `0x00` padding. The vertex layout comes
from `Mdl_SetShapeVtxDesc` (`80058A60`):

1. `PNMTXIDX` u8: slot × 3.
2. Two texture-matrix index bytes, `TEX0/1MTXIDX` or `TEX6/7MTXIDX`
   depending on a global mode (`LightDepthMap_IsEnabled`). They are always present and
   ignored here.
3. Position index, u16.
4. Normal index, u16, if the normal count is non-zero; three u16 (N, B, T)
   if the shape has the NBT flag.
5. Colour index, u16, if the colour count is non-zero.
6. Texcoord index, u16, if the texcoord count is non-zero.

Second-set (silhouette) packets use a fixed 4-byte vertex, set up in
`Mdl_DrawSilhouette` (`8005A280`): `PNMTXIDX` u8, position index u16, `CLR0` index **u8**
(always 0). They hold the same triangles as the first set (the triangle
count equals header 0x04 in 718/718 files).

These counts are global to the model, so a shape whose mask lacks normals
still carries a normal index when the model has normals. GX treats clockwise
triangles as front faces; the exporter reverses them. 99% of triangles then
agree with their vertex normals.

## Skinning

`MdlInst_CalcEnvelopes` (`80058850`), for each envelope *e*:
`M[joints+e] = Σ w_k · (J[j_k] · IB[j_k])`. Here `J` is the joint's
animated world matrix (from the `/key` animation, `Key_CalcJointTree` (`8005B660`)) and `IB`
is the inverse bind matrix at 0x38. Per envelope, the weights are read
sequentially: count from the u8 table, then that many u16 joints and f32
weights. All 7111 envelopes on the disc sum to 1.

Rigid vertices (slot points at a joint) are therefore stored in that
joint's local space. Enveloped vertices are stored in model (bind) space.
The model holds no rest pose of its own: without an animation the joint
matrices stay at identity. The exporter uses `J = inverse(IB)`, which puts
every vertex in the bind pose. For the characters this is a T-pose.

## Materials (0x120 bytes)

| Off | Type | Meaning |
|---|---|---|
| 0x00 | u8[4] | RGBA material colour (`GXSetChanMatColor`, scaled by the instance colour) |
| 0x04 | u8 | colour from vertex colour instead of the register (`Mdl_SetupMaterialChannels`) |
| 0x05 | u8 | alpha from vertex alpha |
| 0x06 | u8 | base transparency class (0/1/2) |
| 0x07 | u8 | layer count (up to 8) |
| 0x08 | u8 | flags. Bit 0: two colour channels. Bit 1: hidden (skipped by the draw loops). |
| 0x20 + 0x20·i | layer | texture layers |

Layer (0x20 bytes), read in `Mdl_SetupMaterialTevStages` and `Mdl_SetupEnvMapTexGenFromNormals`:

| Off | Type | Meaning |
|---|---|---|
| 0x00 | u8 | kind. 0: texcoord from `TEX0`. 2: generated from the normal through a texture matrix (environment map; used by the keys, `door.mdl` and the `dNN_mdl` demo models). |
| 0x02 | s16 | sampler index |
| 0x04 | 7 × f32 | texture-matrix parameters for kind 2: scale S, scale T, rotation (degrees, used as a table index), translate S, translate T, centre S, centre T. Kind-0 layers usually hold 1, 1, 0, 0, 0, 0.5, 0.5. |

## Samplers (8 bytes) and textures

Sampler: `u16 texture index, u16 0xFFFF (unused), u8 wrap S, u8 wrap T`
(GX wrap: 0 clamp, 1 repeat, 2 mirror), `u8 flags`, `u8 0`. In the flags,
the low two bits are the transparency class (used by `Mdl_GetMaterialBlendClass` (`80058B90`)). Bit 2
selects a two-stage texgen path (`Mdl_AddEmbossBumpTevStages`).

Texture (at each offset in the table at 0x60): a 0x20-byte header, then the
image data at +0x20. Mipmaps and palettes are never used.

| Off | Type | Meaning |
|---|---|---|
| 0x00 | u8 | game format. The table at `0x80338C30` maps it to GX: 0 C4, 1 C8, 2 C14X2, 3 I4, 4 I8, 5 IA4, 6 IA8, 7 RGB565, 8 RGB5A3, 9 RGBA8, 10 CMPR |
| 0x02 | u16 | width |
| 0x04 | u16 | height |
| 0x06-0x1F | | 0 in all 3980 textures |

`Mdl_SetupMaterial` (`80058C30`) builds each `GXTexObj` from `+0x20`, width, height, the
mapped format and the sampler's wrap modes, with no mipmaps and linear
filtering.

Formats on the disc: CMPR 3351, RGB565 245, RGB5A3 243, RGBA8 86, I4 20,
IA8 20, I8 15. All decode with `gxtexture.py`.

## Section order in the file

Display lists start at 0x80 and come first, for both packet sets. The
texture images follow, then materials, samplers, shapes, draw elements,
packets, the texture table, positions, normals, colours, texcoords, nodes
and inverse bind matrices. The envelope tables (weights, joints, counts)
come last. This order only matters for size checks: the code uses the
header pointers.

## Validation

- **Corpus:** all 718 files starting with `04 B4`, including 101 inside
  RARC-wrapped `.mdl` files and 107 inside `Nakamura/gallery.bin`. The
  CLI `info` over every `.szp`/`.mdl`/`.arc`/`.bin` archive on the disc
  finds the same 718 models.
- **718/718 parse fully**:
  - All 5976 packets (every one is reached from one of the 4949 shapes)
    decode to exactly their stated size, and so do all 5976 silhouette
    packets.
  - Every position, normal, colour and texcoord index is in range.
  - Every matrix slot used is loaded by the packet or an earlier one
    (0 unresolved).
  - All 3980 textures decode.
  - The header triangle count at 0x04 matches.
  - The result is 935,352 triangles.
- **Renders:** Luigi, Mario, Toad, Boo, Bowser's head, the portrait ghosts
  (butler, pianist, family, dancer, builder…), furniture (rocking chair,
  doors, TV), the Game Boy Horror, keys and items. They come out as the
  expected shapes, with correct textures, alpha cutouts and T-pose rigs.
  Contact sheet: `mdl.py render` per model, assembled in the session
  scratch directory.

## Still unknown

- The renderer does not read shape flags bits 8-15. Bit 0x40 has no known
  meaning.
- What the u8 colour index of the silhouette vertices is meant for (always 0).
- Layer kind 1 (no occurrences); the exact TEV combine for multi-layer
  materials (`Mdl_AddChannelTevStages`, `Mdl_AddTevStageFromPreset`, not traced).
- Node flag modes 1-3 in `Mdl_MakeYBillboardMtxs`.
- What `LightDepthMap_IsEnabled` selects (it switches the texture-matrix index
  attributes between TEX0/1 and TEX6/7).
- The `/key` joint animations (`Key_CalcJointTree` (`8005B660`), which calls the per-joint
  evaluator `Key_CalcJointLocal` (`8005AF0C`)) are described in
  [format_mdl_anim.md](format_mdl_anim.md). `mdl.py` can pose a model with
  them (`--anim`). The `/txp` texture patterns (`Txp_Play` (`8005C9E4`)), `/sls`+`/slk`
  vertex morphs (`Morph_Blend` (`8005C464`)) and `/clk` colour animations (`Clk_Play` (`8005C7AC`))
  are described in [format_lm_anim.md](format_lm_anim.md).
