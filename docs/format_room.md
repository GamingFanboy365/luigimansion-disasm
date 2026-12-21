# Room / scene model format (`.bin`, first byte `02`)

These files hold the mansion's room shells (`room.bin` in each
`Iwamoto/map2/room_NN.arc`), the furniture and props stored beside them in
the same archives, the doors (`iwamoto/Door/door_NN.bin`, also in
`Game/game.szp`), the Game Boy Horror map pieces (`map2/gidemap.szp`) and
the stand-alone scenes in `Iwamoto/mapN/` (`h_02.bin`, `h_05_00.bin`, the
`map0/test_0N.bin` test rooms, ...).

Tool: `tools/formats/room.py` (`info [-v]`, `obj`, `render`, `scan`).

Everything here comes from the game data and the loader and renderer in
`main.dol`. All values are big-endian.

## Code that reads the format

| Function | What it shows |
|---|---|
| `RoomArc_OpenRoomBin` (`80011E68`) | Opens `/room.bin` inside a room archive and hands the buffer to `RoomBin_Load` (`8001D3F4`). |
| `RoomBin_LoadPath` (`8001D300`) / `RoomBin_ReadCallback` (`8001D2AC`) | Load by path. If the name ends in `.bin`, a DVD read whose callback (`RoomBin_ReadCallback` (`8001D2AC`)) calls `RoomBin_Load` (`8001D3F4`). |
| `RoomArc_AddBin`, `RoomArc_LoadBinList` | Other loaders (furniture/doors) that also end in `RoomBin_Load` (`8001D3F4`). The runtime objects are 0x7C bytes each. |
| `RoomBin_Load` (`8001D3F4`) | Load: relocates the offsets (`RoomBin_Relocate` (`8001D150`)), builds node world matrices from node 0 (`RoomBin_CalcNodeTree` (`8001CFB4`)), then calls `DCFlushRange`. |
| `RoomBin_Relocate` (`8001D150`) | Turns header words into pointers. 0x0C, 0x10, 0x14 and 0x34..0x44 are always added to the base. 0x18, 0x1C, 0x24, 0x28, 0x2C and 0x30 are added only when nonzero. 0x20 is never read. |
| `RoomBin_SetArrays` (`8001D4C0`) | `GXSetArray` for each vertex array and its stride. Header word 0x48 bit 1 selects f32 positions (stride 12) over s16 positions (stride 6). |
| `RoomBin_VtxAttrFmtList` | The vertex-format list given to `GXSetVtxAttrFmtv`: POS xyz s16 (no fraction bits), NRM xyz f32, CLR0 RGBA8, TEX0..TEX7 st f32. |
| `RoomBin_SetBatchVtxDesc` (`8001D5B8`) | Batch vertex descriptor. POS, NRM, CLR0 and TEX0..3 are `GX_INDEX16`, enabled by bits 9..16 of the batch attribute mask. A nonzero batch byte 0x0B switches to NBT (attribute 25, format NBT3, f32). |
| `RoomBin_CallBatchDL` (`8001D92C`) | `GXCallDisplayList(batches + dl_offset, dl_blocks * 32)`. |
| `RoomBin_SetBatchCullMode` (`8001D894`) | `GXSetCullMode(batch[0x09])`. |
| `RoomBin_InitTexObj` (`8001D6E0`) | Material to `GXInitTexObj`/`GXInitTexObjLOD`. Reads texture width, height, format and offset, and the material's wrap S/T, mip flag and LOD bias. |
| `RoomBin_GetBatchRenderPass`, `RoomBin_GetMatSkipTev` | Read part byte 0x02, or else material byte 0x06 (the render pass), and material byte 0x0A. |
| `RoomBin_SetPartMatColor` (`8001DB4C`) | Part RGBA at 0x03..0x06, the lighting material colour (`GXSetChanMatColor`). |
| `RoomBin_SetupChannels` (`80014C78`) | Channel setup. Batch byte 0x08 enables lighting. Part byte 0x00 == 1 takes the material colour from a register rather than from vertices. |
| `RoomBin_SetupMaterialTevStages`, `RoomBin_SetupTexAnimStage`, `RoomBin_SetupEmbossBumpTevStages` | One TEV stage per texture. Batch byte 0x0A gives the count, material slot *i* uses texcoord *i*. A nonzero batch byte 0x0B adds emboss stages. |
| `RoomBin_GetTexAnimEntry`, `RoomBin_CalcTexAnimMtx` | Texture-matrix animation. Header 0x48 bit 0 turns it on. |
| `RoomBin_CalcNodeTree` (`8001CFB4`), `RoomBin_CalcNodeLocal` (`8001D96C`) | Node tree walk and node local matrix. |
| `RoomBin_DrawNodeTree`, `RoomBin_DrawBatch` | Per-node drawing: node flags, the (part, batch) draw list and the per-pass filter. |

## Header (0x60 bytes)

| Off | Type | Field |
|---|---|---|
| 0x00 | u8 | version, always 2 |
| 0x01 | char[11] | name, NUL-padded (`room`, `door`, `pic27_1`, ...) |
| 0x0C | u32 | textures section |
| 0x10 | u32 | materials (0x14 each) |
| 0x14 | u32 | positions (s16 x3, or f32 x3 if flags bit 1) |
| 0x18 | u32 | normals (f32 x3); 0 if none |
| 0x1C | u32 | vertex colours (RGBA8); 0 in every file |
| 0x20 | u32 | never read; 0 in every file |
| 0x24 | u32 | texcoord set 0 (f32 x2) |
| 0x28 / 0x2C / 0x30 | u32 | texcoord sets 1..3. Only set 1 is used (NBT files) |
| 0x34 | u32 | parts (0x28 each) |
| 0x38 | u32 | batches (0x18 each), then their display lists |
| 0x3C | u32 | nodes (0x8C each), then the nodes' draw lists |
| 0x40 | u32 | texture-animation slots (0x20 each) |
| 0x44 | u32 | texture-animation entries (0x30 each) |
| 0x48 | u32 | flags: bit 0 texture animation, bit 1 float positions |
| 0x4C | | zero padding up to 0x60 |

All offsets are from the start of the file, and sections are 32-byte
aligned. Element counts are not stored. They follow from the references:
- **Nodes** are reached from node 0 by following the tree links.
- **Parts and batches** come from the nodes' draw lists.
- **Materials** come from the parts' slots, and **textures** from the materials.
- **Vertex-array sizes** come from the display-list indices.

On the disc, every texture, batch and part entry is referenced, and the
only bytes left over are zero padding.

## Texture section (header 0x0C)

An array of 0x0C-byte headers followed by the image data:

| Off | Type | Field |
|---|---|---|
| 0x00 | u16 | width |
| 0x02 | u16 | height |
| 0x04 | u8 | GX texture format, used directly: seen 0 I4, 2 IA4, 4 RGB565, 5 RGB5A3, 6 RGBA8, 14 CMPR (3729 of 3827) |
| 0x05 | u8 | not read. Depends only on the format: 8 for I4/IA4, 16 for RGB565/RGB5A3, 32 for RGBA8/CMPR |
| 0x06 | u16 | 0 |
| 0x08 | u32 | data offset, **relative to the texture section** |

No palette formats occur, and there are no mipmaps: each image is exactly
`data_size(fmt, w, h)`.

## Material (0x14, header 0x10)

| Off | Type | Field |
|---|---|---|
| 0x00 | s16 | texture index |
| 0x02 | s16 | always -1 (not read by the code above) |
| 0x04 | s8 | wrap S (0 clamp, 1 repeat, 2 mirror) |
| 0x05 | s8 | wrap T |
| 0x06 | u8 | render pass. 0: opaque. 1: cut-out (every pass-1 texture has only 0/255 alpha). 2: blended (most have graded alpha) |
| 0x07 | u8 | 0: plain linear filtering. Nonzero: the LOD bias from 0x08 is used |
| 0x08 | s16 | LOD bias (seen 1 and 3) |
| 0x0A | u8 | nonzero: this slot is skipped by the normal TEV stage setup (13 materials) |
| 0x0B.. | | 0 |

## Part (0x28, header 0x34)

A part is the draw state shared by batches.

| Off | Type | Field |
|---|---|---|
| 0x00 | u8 | 1: lighting material colour comes from 0x03..0x06 (always 1) |
| 0x01 | u8 | always 1 |
| 0x02 | u8 | render-pass override (0 = use the material's) |
| 0x03 | u8[4] | RGBA material colour (white in practice) |
| 0x07 | u8 | 0 |
| 0x08 | s16[8] | material per texture slot, -1 = unused. At most 2 are used (NBT parts) |
| 0x18 | u16 | if the high byte is 8, an extra lighting channel is set up from the float at 0x1C. Always 0 |
| 0x1A | s16 | texture-animation slot, -1 = none |
| 0x1C | f32 | see 0x18 |
| 0x20 | | 0 |

## Batch (0x18, header 0x38)

| Off | Type | Field |
|---|---|---|
| 0x00 | u16 | triangle count. It matches the decoded triangles in all 5223 batches, and the renderer adds it to a running counter |
| 0x02 | u16 | display-list size in 32-byte blocks |
| 0x04 | u32 | attribute mask, `1 << GX_VA_*`: 0x2600 (POS NRM TEX0), 0x2200, 0x0600, 0x0200, 0x6600 |
| 0x08 | u8 | lighting on (1 whenever normals are present) |
| 0x09 | u8 | GX cull mode: 0 none, 2 back |
| 0x0A | u8 | number of texture stages |
| 0x0B | u8 | NBT / emboss bump flag |
| 0x0C | u32 | display-list offset, **relative to the batch section** |
| 0x10 | | 0 |

**Display list.** Each primitive is opcode (0x80 quads, 0x90 triangles,
0x98 strip, 0xA0 fan), u16 vertex count, then one **u16 index per enabled
attribute** in GX order: POS, NRM, (CLR0), TEX0..3. With the NBT flag the
normal slot carries three indices into the normal array (normal, binormal,
tangent). Only the NBT batches (16, in 11 files) have TEX1. Zero bytes pad
the list to its size. Front faces are clockwise: with the stored normals,
94238 of 94316 sampled triangles have `cross(p1-p0, p2-p0)` pointing away
from the normal. The OBJ exporter therefore reverses the winding.

## Node (0x8C, header 0x3C)

| Off | Type | Field |
|---|---|---|
| 0x00 | s16 | parent (-1 at the root) |
| 0x02 | s16 | first child |
| 0x04 | s16 | next sibling |
| 0x06 | s16 | previous sibling |
| 0x08 | u16 | flags (see below) |
| 0x0A | u16 | 0 |
| 0x0C | f32[3] | scale |
| 0x18 | f32[3] | rotation X, Y, Z in degrees |
| 0x24 | f32[3] | translation |
| 0x30 | f32[3] | bounding-box min, in the node's local vertex space (matches 1305 of 1329 drawing nodes) |
| 0x3C | f32[3] | bounding-box max |
| 0x48 | f32 | radius: largest local vertex distance from the origin (1328 of 1329) |
| 0x4C | s16 | draw-list length |
| 0x4E | u16 | 0 |
| 0x50 | u32 | draw-list offset, **relative to the node section**. Entries are (s16 part, s16 batch) |
| 0x54 | 0x30 | runtime world matrix, filled at load (zero in the file) |
| 0x84 | 8 | 0 |

`RoomBin_CalcNodeLocal` (`8001D96C`) builds the local matrix as `T * Rz * Ry * Rx * S`:
- Each angle is multiplied by 65536/360 and rounded.
- The result is looked up in 4096-entry sine and cosine tables at `0x80218238` and `0x80219238`.

`RoomBin_CalcNodeTree` (`8001CFB4`) then computes `world = parent_world * local`, walking down
children (+2) and across siblings (+4), with node 0 under the identity.

Node 0 is an empty root. In room shells its children are the shell pieces, which are drawn
separately, for example the main shell, wall overlays and ceiling. Positions are in **mansion world
coordinates**:
- Every `map2` room drops into place beside its neighbours.
- `render --add` draws several files together.
- Floors sit at y ≈ -600 (basement), -50 (1F), 500 (2F), 1050 (3F).

### Node flags (behaviour from `RoomBin_DrawNodeTree`)

| Bit | Effect |
|---|---|
| 0x02 | In draw mode `MainGame_LightDepthPass == 1`, only nodes with this bit draw. |
| 0x04 | Drawn only when an alpha override (`RoomMgr_FadeLevel`) is set, or in the other mode. |
| 0x08 | Drawn only in pass 2, with alpha capped at 100. |
| 0x10 | Not drawn in mode 0 (not seen on the disc). |
| 0x40 | Sets a renderer state bit (`RoomRender_ChanCtrlFlags \|= 2`). |
| 0x80 | Alpha limited by `RoomMgr_FadeAlpha`. Not drawn when that is 0. |

0x20 also occurs (25 nodes) but this function does not test it.

Values on the disc: 0 (1613), 2 (330), 4 (127), 0x80 (85), 0x40 (64), 0x20, 0x22, 0x08, 0x42, ...

## Texture animation (header 0x40 / 0x44, flag bit 0)

Only one file uses this: `map2/gidemap.szp:/g_key1.bin`, which also has
float positions.
- A part's slot index (0x1A) selects a 0x20-byte slot.
- The slot's s16 at `0x04 + 2*texslot` selects a 0x30-byte entry.

| Off | Type | Field |
|---|---|---|
| 0x00 | u32 | bit 0: enabled. Bit 1: build the matrix from the fields below (otherwise a runtime matrix is used) |
| 0x04 | f32 | S scale |
| 0x08 | f32 | T scale |
| 0x0C | f32 | rotation |
| 0x10 | f32 | S translation |
| 0x14 | f32 | T translation |
| 0x18 | f32 | pivot S (0.5 in the one example) |
| 0x1C | f32 | pivot T (0.5 in the one example) |

The matrix is loaded with `GXLoadTexMtxImm`. The decoder parses these
fields but does not apply them.

## Relation to `.mdl` (04B4)

The formats are unrelated apart from both using indexed GX display lists:
- `.mdl` keeps counts in its header, maps its own texture-format codes and has skinning envelopes.
- Room files store no counts, use GX format numbers directly, have no skinning, and are drawn by separate code (`RoomBin_SetupChannels` (`80014C78`)..`Anm_Hermite` (`8001DF3C`)).

No room file is an `.mdl` or the reverse.

## Validation

- `room.py scan` on the extracted disc (loose files plus RARC/Yay0 members):
  **630 parsed, 0 failed**. There are 584 distinct files; 21 are loose and
  609 sit inside archives. `scan` requires all of the following:
  - every header offset is inside the file;
  - every display list decodes exactly within its size;
  - every vertex, normal and texcoord index is inside its array;
  - every texture lies inside the file.
- Batch triangle counts (0x00) equal the decoded triangles in all 5223 batches.
- Every texture header, batch and part entry is referenced; the only leftover bytes are zero padding.
- All 630 files were rendered. Contact sheets are in the scratch directory
  (`sheet_map2_rooms.png`, `sheet_other_maps.png`, `sheet_objects*.png`).
  Textures land correctly on walls, floors and furniture, and the cull modes
  give the expected doll's-house view.
- The 1F, 2F, 3F and basement `room.bin` files rendered together form
  seamless floor plans (`plan_*F_*.png`). This confirms the node transforms
  and that all rooms share one coordinate system.
- `room_02` is the entrance hall: the largest 1F room, with a double
  staircase and the entrance vestibule on the front (+z) wall.

Six models are plain white quads with no textures and no texture or
material sections. They are placeholders: room 41's `room.bin`, `ot`,
`ozou`, `o_e1`, `bednul` and `onuno`.

## `map1/h_01.bin` and `map1/h_02.bin` (unreferenced)

**`map1/h_01.bin`** is the Professor's lab: the same room as
`map1/hakase.arc:room.bin`, which the game does load.
- All 26 textures and all 44 batches match byte-for-byte.
- All node transforms and boxes match.
- The archive copy has **one extra node**: node 10, a small lumpy grey-green
  object about 46×21×25 units on the floor near (-3325, 53, -192). It uses
  one extra 32×32 CMPR texture.

So `h_01` is an earlier export of the lab, made before that object was added.

**`map1/h_02.bin`** is an alternate version of the referenced `h_02.bin`
(identical in map4 and map12). The two share:
- the same 6-node layout and the same overall size;
- 39 of their batches and 33 textures, all identical.

The differences are in the two drawing nodes:
- `map1/h_02.bin` has 59 parts and 63 batches; the map4 copy has 65 and 69.
- The map1 version's outer shell (node 5) reaches 48 units further toward +z,
  making a notch in the front wall.
- About a dozen props and wall pieces use different meshes and textures.
  map1 has 8 textures of its own and map4/map12 has 12. map1's texture
  section is larger even though it holds fewer textures, because its images
  are bigger (several are 128×128).

Side-by-side renders: `cmp_h02.png` and `cmp_h01.png` in the scratch directory.

## Unknowns

- Texture header byte 0x05: depends only on the format and is never read.
- Material 0x02 (always -1) and 0x0A (13 nonzero) are not fully understood.
- Part 0x01, and part 0x18/0x1C (always 0).
- Node flag 0x20, and the exact meaning of the renderer modes behind the other flag bits.
- Whether texture-animation rotation is in degrees or radians (it goes through `fn_8020641C` / `fn_80206288`).
- Where furniture is placed in a room. The furniture `.bin` files are in local
  space; their placement presumably comes from the map's JMP tables and was
  not followed here.
