# Small animation formats (`.txp`, `.anm`, `.tmb`, `.sls`/`.slk`, `.clk`)

Decoders:

| Module | Formats | Commands |
|---|---|---|
| [`tools/formats/txp.py`](../tools/formats/txp.py) | `.txp` texture pattern | `info [--model ARC]`, `dump`, `stats` |
| [`tools/formats/lmanim.py`](../tools/formats/lmanim.py) | `.anm`, `.tmb`, `.clk` (also shared container and curve helpers) | `info`, `dump [--frames]`, `plot OUT.png`, `stats` |
| [`tools/formats/sls.py`](../tools/formats/sls.py) | `.sls` + `.slk` vertex morph | `info`, `dump`, `stats` |

Every command takes `FILE`, or `FILE:MEMBER` for a file inside a Yay0/RARC
archive (nested archives too). A member can be named by its full path, a path
tail or a bare file name, for example
`lmanim.py info files/Iwamoto/map2/room_27.arc:tana1_1.anm`. `stats` walks a
whole extracted disc folder, archive members included.

Everything here comes from the disc files and the game code in `main.dol`.
Function addresses are given so each claim can be checked in
`build/GLME01/asm`. All values are big-endian.

## Shared: Hermite keys

Apart from `.txp`, every format stores curves as keys of
`(time, value, tangent)`, or `(time, value, in-tangent, out-tangent)`. All the
evaluators use the same cubic. With `s = (f - t0) / (t1 - t0)` and
`d = (t1 - t0) * scale`:

    v = (2s³ - 3s² + 1)·v0 + (3s² - 2s³)·v1 + d·(s³ - 2s² + s)·out0 + d·(s³ - s²)·in1

`out0` is the out-tangent of the left key: the third value, or the fourth for
4-value keys. `in1` is the third value of the right key. The time scale
`scale` is 1/30 for `.tmb`/`.clk` (`lbl_804DBB68` = 30.0) and 1/60 for
`.anm`/`.slk` (`lbl_804D9C28` / `lbl_804DA560` = 1/60). Times are in frames,
so the scale only affects the tangents, which are in value units per 30 or 60
frames. Implemented once as `lmanim.hermite`.

The evaluators differ in how they find the segment and handle its ends:

| Evaluator | Used by | Segment search | Before first / after last key |
|---|---|---|---|
| `KeyEval_F32` (`800F1C58`) (f32), `KeyEval_S16` (`800F1E1C`) (s16) | `.tmb`, `.clk`, other cutscene data | first key with `time >= f` | value of the first / last key |
| `Anm_CalcNodeMatrix` (`8001E04C`) + `Anm_Hermite` (`8001DF3C`) | `.anm` | first key with `time > f` | **not handled** (reads key -1, or stale registers) |
| `Slk_EvalWeight` (`8005C374`) + `Slk_Hermite` (`8005C2D4`) | `.slk` | linear, `f >= next time` | value of the first / last key |

Track descriptors are three 16-bit words. Their exact meaning differs per
format (see each section).

## Where model animation state lives

Several fields of the 0x114-byte 04B4 model instance (constructor
`MdlInst_Ctor`) hold this animation state:

| Offset | Meaning | Written / read by |
|---|---|---|
| `+0x2C + 8·i`, `+0x30 + 8·i` (i < 16) | txp pointer, txp frame (f32) | cleared by `Txp_ClearSlots`, set from the archive tables (`Character_ApplyAction`, `ObjArc_GetTxp` (`80187974`)), played by `Txp_Play` (`8005C9E4`) / `Txp_Apply` (`8005CBBC`) |
| `+0xAC + 0xC·i`, `+0xB0`, `+0xB4` (i < 8) | morph frame, sls pointer, slk pointer | `Morph_SelectForMotion` (`80069CF4`) (slot 0), `Morph_UpdateAll` (`8005C760`) → `Morph_Blend` (`8005C464`) |
| `+0x10C`, `+0x110` | clk frame, clk pointer | `StaffRoll_LoadResources` (`8000F3F4`), `Character_ApplyAction`; played by `Clk_Play` (`8005C7AC`) |

Note: `docs/format_mdl.md` says the txp is read through `Key_CalcJointLocal` (`8005AF0C`).
That function is actually the per-joint evaluator of the `/key` animation,
called from `Key_CalcJointTree` (`8005B660`). It reads scale, s16 rotation and translation
tracks, not txp data.

---

## `.txp`: texture pattern

**What it is:** per-frame selection of the sampler that a material layer
uses. Eye blinks (`usual_bk`, `bibi_bk`), Luigi's expressions and the
poison effect (`doku_lp`), ghost faces, the bombs, the torch and candle
flames in the opening cutscenes, and the staff-roll pictures.

**Where:** `/txp` in the character archives (`model/*.szp`, 133 files), the
staff-roll archives (`Kawano/res_stf*.szp`, 4 files) and the
`Ajioka/ADemo/*.szp` cutscenes (6 files). 143 files in total.

### Loading and playback

| Function | Role |
|---|---|
| `CharArc_Load` (`80061C94`) | Character archive loader. It walks `/txp` (string `0x804D082C`) but keeps no pointers. |
| `ObjArc_LoadTxps` (`80187D68`) | Loads every `/txp` file of an object archive (string `0x804DD038`) into the table `lbl_80389B68` (0x40 bytes per archive, txp count at +0x20, array at +0x24), and relocates each one with `Txp_Relocate` (`8005C8E4`). `ObjArc_GetTxp` (`80187974`) returns one by index. |
| `StaffRoll_LoadResources` (`8000F3F4`) | Staff roll: loads `/mdl`, `/key`, `/clk`, `/txp`, `/scd`, `/sco`. The txp goes to model+0x2C (slot 0). |
| `Txp_Relocate` (`8005C8E4`) | Relocator (model layout): adds the file base to each entry's +0x08 offset. Skips the work if the top bit is already set. |
| `Txp_Play` (`8005C9E4`) | **Player (model layout)**, 16 slots. `frame += 1.0`. If `frame >= frames - 1`, then `frame = 0`. Then for each entry, `material[m].layer[l].sampler = list[int(frame)]`. |
| `Txp_Apply` (`8005CBBC`) | The same without the frame step (the caller sets the frame). Called from `Character_DrawAll`. |
| `Mat_SetLayerSampler` (`8005C9BC`) | Helper that sets material *m*, layer *l*, sampler *v* (`+0x22 + 0x20·l` in the 0x120-byte material). |
| `DemoMorphRes_Relocate` → `DemoTxp_Relocate` (`800F32BC`) | Demo player: relocates only header+0x08 (the value pool). Type 2 files use `fn_800F32E0` instead. |
| `DemoMorphInst_UpdateTxp` → `DemoTxp_Play` (`800F3304`) | **Demo player (demo layout)**: index = `clamp(int(frame), 0, frames-1)`, sets each entry's sampler, then `frame += step` and applies the wrap mode. |
| `DemoMorphInst_UpdateTxp` → `DemoTxpColor_Play` (`800F347C`) | Demo player for **type 2** files (material colour, see below): the 15 `.clr` files. |
| `Demo_FindTxp` (`800F31C4`) | Demo resource lookup by extension `.txp` (`0x804D4090`) or `.clr` inside the cutscene archive. |

The value is written to the material layer's sampler index
(`Mat_SetLayerSampler` (`8005C9BC`), `Txp_Play` (`8005C9E4`): `mulli 0x120` + `0x20·layer` + `0x22`). That
index is the `s16` at layer +0x02 in `docs/format_mdl.md`. The texture then
follows from the sampler's texture index.

### Layout

Header (0x0C):

| Off | Type | Meaning |
|---|---|---|
| 0x00 | u16 | type: 1 = texture pattern (all files). The demo player also accepts 2 = colour. |
| 0x02 | u16 | wrap mode, demo player only: 0 run on (the frame keeps growing, so the last frame holds), 1 stop (the frame is parked at `frames`), 2 loop (`frame -= frames`). The model player ignores it and always loops. |
| 0x04 | u16 | entry count |
| 0x06 | u16 | frame count |
| 0x08 | u32 | offset of the frame data (the demo player relocates it and uses it as the pool base) |

The two layouts are told apart by the header offset: `0x0C + 0x0C·n` means
the model layout, `0x0C + 8·n` the demo layout.

Model layout entry (0x0C, from 0x0C):

| Off | Type | Meaning |
|---|---|---|
| 0x0 | u16 | number of values (= frame count in all 264 entries) |
| 0x2 | u16 | material index |
| 0x4 | u16 | layer index |
| 0x6 | u16 | 0 |
| 0x8 | u32 | offset of this entry's `s16` sampler list (relocated in place) |

Demo layout entry (8 bytes):

| Off | Type | Meaning |
|---|---|---|
| 0x0 | u16 | material index |
| 0x2 | u16 | layer index |
| 0x4 | u32 | index of the entry's first value in the `s16` pool at header+0x08. The entry has `frame count` values. |

Type 2 (colour; demo player `DemoTxpColor_Play` (`800F347C`); the `.clr` files, decoded by
`tools/formats/misc.py`, see [format_misc.md](format_misc.md)): the
entries are 0x1C bytes. +0x2 is the material and +0x4 holds four 6-byte
`s16` tracks (R, G, B, A, the same as `.clk`) with the pool at header+0x08.
The result is written to the material colour.

**Playback detail:** the model player increments before it samples and
resets once `frame >= frames-1`. A loop therefore shows frames
`1 … frames-2, 0, 1 …`, and the last stored frame is never shown
(`txp.py dump` prints the sequence).

### Validation

- `txp.py stats`: **143/143 parse.** Layouts: model 136, demo 5, empty 2.
  The empty ones are `opsu_handlight.txp` and `opod_handlight.txp`, with
  entry count 0 and an all-zero body. In all 136 model-layout files the
  wrap field is 0. The demo files have wrap 2, except `rousoku.txp`.
- Checked against the 04B4 model in the same archive: 138/141 files name
  a material, layer and sampler that exist. The exceptions:
  - `model/situji.szp:situji/txp/rousoku.txp` (the butler's candle) is in
    the **demo layout** inside a character archive. Material 15 and
    samplers up to 36 do not exist in `situji.mdl` (14 materials). Loaded
    through `ObjArc_LoadTxps` (`80187D68`)/`Txp_Relocate` (`8005C8E4`), its first value would be taken as
    a list pointer. It appears to be a leftover for another model.
  - `model/bat.szp:bat/txp/bat3.txp` and `bat4.txp` select samplers 7 and
    8, but `bat.mdl` has 7 samplers.
- **Visual check:** Luigi (`model/luige.szp`) with `usual_bk.txp` at frames
  0, 61, 63 and 65. Materials 4 and 6 (the eyes) go through samplers
  14 → 15 → 16 → 15 (open, half-closed, closed, half-closed). Images:
  `txp_luige_usual_bk.png` (renders) and `.textures.png` (the selected
  textures) in the session scratch folder `agentLMANIM/`.

---

## `.anm`: room, furniture and door node animation

**What it is:** a transform animation for each node of a room-format
`.bin` model (`docs/format_room.md`). Drawers, cupboard doors, chandeliers,
book shelves, the mansion doors (`/iwamoto/Door/pull.anm`, `push.anm`,
`*_H1/H2`).

**Where:** 153 files in `Iwamoto/map*/room_NN.arc:room_NN/anm/` (version 2),
and 12 door files in `Game/game*.szp:data/iwamoto/door/` (version 1). A room
anm `X_0.anm` / `X_1.anm` belongs to `X.bin` in the same archive. Its
`X_1.bas` partner (a different format) is loaded beside it.

### Loading and playback

| Function | Role |
|---|---|
| `RoomArc_LoadAnms` (`800311B0`) | Room archive loader. It walks `/Anm` (`0x804D01BC`), allocates 0x24-byte states (`RoomArc_AllocAnms`), and loads each `.anm` with its `.bas` (`RoomArc_AddAnmWithBas`, extension built from `0x804D01DC` "bas"). |
| `Furniture_CreateWithMoveHandlers` / `Furniture_FindAnmInArchive` | Attach `<name>_0.anm` / `<name>_1.anm` (`0x804D01C4`, `0x804D01CC`), and `kabe14_1.anm` by name, to the furniture objects (`FurnMdl_AddAnm`: object +0x44[i] = state). |
| `Anm_InitState` (`8001DE90`) | **Builds the 0x24-byte state:** +0x04 data, +0x0C version (byte 0), +0x0D loop (byte 1), +0x10 frame count, +0x14/+0x18/+0x1C scale/rotation/translation pools, +0x20 track table. Then calls `DCFlushRange`. |
| `Furniture_SetAnmFrameClamp` (`8001EC34`), `Furniture_SetAnmFrame` (`8001EE28`) | Pose a furniture object at a frame. `Furniture_SetAnmFrameClamp` (`8001EC34`) clamps the frame to `frames-1`. `Furniture_SetAnmFrame` (`8001EE28`) uses the loop byte: 0 clamps to `frames-1`, non-zero restarts at 0. |
| `Room_CalcAnimNodeTree` (`8001E9B4`) | Recursive node walk (child +2, sibling +4 of the room node). With an anm it calls `Anm_CalcNodeMatrix` (`8001E04C`) for the local matrix, otherwise the node's own SRT (`RoomBin_CalcNodeLocal` (`8001D96C`)). |
| `Anm_CalcNodeMatrix` (`8001E04C`) | Evaluates the 9 tracks of a node (0x36 bytes each, `mulli 0x36`) and builds `S · Rx · Ry · Rz` plus the translation. This is the same composition as the room node matrix. |
| `Anm_Hermite` (`8001DF3C`) | Hermite between two keys, time scale 1/60. |

Rotation is in **degrees**. It is converted with `×182.04444` (65536/360),
`+0.5`, then `>>4 & 0xFFF`, as an index into 4096-entry sine/cosine tables
(`lbl_80218238`, `lbl_80219238`).

### Layout

Header (0x18):

| Off | Type | Meaning |
|---|---|---|
| 0x00 | u8 | version: 2 for room anms, 1 for door anms. The layout is the same and the evaluator does not check it. |
| 0x01 | u8 | loop flag (`Furniture_SetAnmFrame` (`8001EE28`)): 1 in 54 files, 0 in 111 |
| 0x02 | u16 | 0 |
| 0x04 | u32 | frame count |
| 0x08 | u32 | offset of the scale pool (f32) |
| 0x0C | u32 | offset of the rotation pool (f32, degrees) |
| 0x10 | u32 | offset of the translation pool (f32) |
| 0x14 | u32 | offset of the track table, always 0x18 |

Track table: one 0x36-byte record per node, in node-index order. Each
record holds 9 descriptors `sx sy sz rx ry rz tx ty tz` of three `s16`:

| Word | Meaning |
|---|---|
| 0 | key count. 1 = constant: the value is `pool[first]`. |
| 1 | index of the first float in the channel's pool |
| 2 | key size: 0 → 3 floats (time, value, tangent), otherwise 4 floats (time, value, in, out) |

The table is padded with zeros to the first pool. The node count is not
stored. It equals `(first pool offset - 0x18) // 0x36`, and it matches the
paired model's node count in every file.

### Validation

- `lmanim.py stats`: **165/165 parse and check.** Every descriptor is in
  range, and key times are sorted.
  - Headers (version, loop): (2,0) ×99, (2,1) ×54, (1,0) ×12.
  - 646 nodes. 5592 constant tracks, 218 with 3-float keys, 4 with 4-float keys.
  - Animated channels: ry 69, rx 54, tz 34, rz 29, sz 11, sy 10, sx 9, ty 4, tx 2.
- **Node count:** it equals the paired model's node count in all 165 files
  (153 rooms, 12 doors against `door_01.bin`).
- **Frame-0 pose:** compared with the paired model's own node SRT, for all
  646 nodes. Scale matches in 646, rotation in 625, translation in 612. The
  rest are animations that start away from the rest pose, for example a
  book that starts tipped by 170°. This confirms the channel order and units.
- **Coverage:** 220/222 multi-key tracks have keys covering
  `0..frames-1`. Exception: `room_50.arc:trick_0.anm` (2 frames), where
  nodes 3 and 4 have rz keys that start at t = 1. At frame 0 the game would
  read before the track. The decoder holds the first value and flags it.
- **Visual check:** `tana1.bin` + `tana1_1.anm` at frames 0, 9, 12, 18. The
  drawer slides out (tz -30 → 26) and tips down (rx). The door with
  `pull.anm` swings on its hinge (node 1 ry 0 → ~66° → 0). Images:
  `anm_tana1_1.png` and `anm_door_pull.png`. The curve plot is
  `plot_tana1_1.png`.

---

## `.tmb`: named timing curves

**What it is:** named float curves that run alongside a character motion
(`.key`) of the same name. The game asks for a curve by name to trigger
footsteps, breath, hits and effects. It does not drive any transform
itself. In-game names found in the DOL include `Lfoot_timing`,
`Lhand_timing`, `Ldam_timing`, `Lbreath_timing`, `Lbreath_lv`,
`vhead_timing`, `hfoot_timing`, `fire_timing`, `bom_throw_timing`,
`death_timing`, `alfa1_timing`, `attack_timing` and `tai10`..`tai12`.

**Where:** `tmb/` in character archives (335 files). They are loaded per
archive by `Tmb_Load` (`80187FDC`) (`/tmb`, `0x804DD048`) into `lbl_80389B68`
(+0x28 count, +0x2C array), and `ObjArc_GetTmb` (`80187A70`) returns one by index.

| Function | Role |
|---|---|
| `Tmb_Load` (`80187FDC`) | Load and relocate: if `0 < +0x04 < 0x80000000`, it adds the base. |
| `Tmb_GetValue` (`800F4184`) | Look up a tmb by motion (through `KeyLink_GetTmbIndex`), find the curve by name (`strcmp`, 0x24-byte stride), and return its value at a frame (`KeyEval_F32` (`800F1C58`), on pool `file + 0x08`). 10 callers (Luigi, ghosts, bosses). |
| `Tmb_GetPeak` (`800F4270`) → `KeyEval_PeakInRange` (`800F2124`) | Looks over the keys with times in `[f0, f1)` for the largest key **value**, and returns that value and the value of the key before it. This is how a peak between two frames fires a footstep or effect. Called by `Tmb_CheckPeakPassed` and `Character_CheckTmbTiming`. |

### Layout

| Off | Type | Meaning |
|---|---|---|
| 0x00 | u16 | curve count |
| 0x02 | u16 | frame count (the length of the matching motion) |
| 0x04 | u32 | offset of the curve table |
| 0x08 | f32[] | value pool. Float index 0 is at file+0x08. |

Curve (0x24 bytes):

| Off | Type | Meaning |
|---|---|---|
| 0x00 | char[0x1E] | name, NUL-padded |
| 0x1E | u16 | key count |
| 0x20 | u16 | index of the first float |
| 0x22 | u16 | floats per key: 1 = constant `pool[first]`, 3 = (time, value, tangent), 4 = (time, value, in, out) |

### Validation

- **335/335 parse.** 490 curves: 385 with 3-float keys, 101 constant, 4
  with 4-float keys.
  - All indices are in range and times are sorted.
  - In 384/389 keyed curves the last key time is at least the frame count.
  - Bytes after the table are 0.
- Most common names: `Lfoot_timing` ×154, `kinuno1`/`kinuno2`/`tai11`/
  `tai12`/`tai18` ×23 each (ghost cloth), `Lbreath_timing` ×19,
  `hfoot_timing` ×15, `vhead_timing` ×14, `NULL_4` ×14 (a constant 0
  placeholder), `Lbreath_lv` ×14.
- Plot of `luige/tmb/l_tdm02.tmb`: `Lfoot_timing` is a train of unit pulses,
  one per step, and `Lbreath_lv` steps from 3 to 0 at frame 148
  (`plot_l_tdm02_tmb.png`).

---

## `.sls` / `.slk`: vertex morph (shape blend) animation

**What it is:** not silhouettes or scale. An `.sls` holds alternative
positions (shapes) for groups of model vertices. Its `.slk` partner of the
same name animates one weight per shape. They are used for Luigi's facial
expressions (mouth, cheeks, eyelids: `biku_01`, `lv0_face`, `dam_f01`,
`breath01`…) and for the cutscene Luigi and the professor (`opwf_luigi`,
`db_luigi`, `db_lohakase`, `entergate`).

**Where:** pairs in `/sls` and `/slk` of the character archives (63 each:
`luige`, `dluige01..03` and others), plus 7 pairs in the `Ajioka/ADemo`
cutscenes, loaded there by name (`.sls` `0x804D4080`, `.slk` `0x804D4088`).

| Function | Role |
|---|---|
| `CharArc_Load` (`80061C94`) | Character archive loader. Pairs of (`/sls` file, `/slk` file) go to the archive record +0x18 (8 bytes per pair), and the count to +0x14. |
| `Morph_SelectForMotion` (`80069CF4`) | For the character's current motion (+0xF8 index), puts the pair in model slot 0 (+0xB0 sls, +0xB4 slk) and resets the frame when the pair changes. Then `frame += 1`. Past `slk.frames`, a hold value of 1 parks the frame at `frames`, a hold value of 0 subtracts `frames`. It then calls `Morph_UpdateAll` (`8005C760`). |
| `Morph_UpdateAll` (`8005C760`) | Runs `Morph_Blend` (`8005C464`) for the 8 morph slots. |
| `Morph_Blend` (`8005C464`) | **Blend**, described below. It writes the model's position array (model +0x48) in place, then calls `DCStoreRange`. |
| `Slk_EvalWeight` (`8005C374`) / `Slk_Hermite` (`8005C2D4`) | slk key evaluation and Hermite (1/60). |
| `DemoActor_LoadMorph` (`800F2600`) | Demo actor: loads the pair by name. The demo code found so far does not play it. |

The blend, per group:

1. Set every vertex in the group's vertex list to (0, 0, 0).
2. For each of the group's K shapes: the weight is 1.0 if K == 1, otherwise
   it comes from the slk track `group_first[g] + k` at the current frame.
   For each vertex, `pos += w · shape_position`.
3. Divide by Σw. The result is the normalised weighted average of the
   shapes. The shapes are absolute positions, not deltas.

Only positions are changed. Normals are left as they are.

### `.sls` layout

Header (0x30):

| Off | Type | Meaning |
|---|---|---|
| 0x00 | u32 ×2 | 0 |
| 0x08 | u16 | group count G |
| 0x0A | u16 | shape count (= ΣK + G) |
| 0x0C | u16 | position-vector count |
| 0x0E | u16 | normal-vector count |
| 0x10 | u32 | groups (0x14 each), always 0x30 |
| 0x14 | u32 | shapes (8 each) |
| 0x18 | u32 | position vectors, 3×f32 |
| 0x1C | u32 | normal vectors, 3×f32 (never read) |
| 0x20 | u32 | position codes, u16 |
| 0x24 | u32 | empty in every file (it ends where it starts) |
| 0x28 | u32 | shape list, u16, one per (group, key), groups in order |
| 0x2C | u32 | vertex list, u16 model position indices, N per group, groups in order |

Group (0x14 bytes):

| Off | Type | Meaning |
|---|---|---|
| 0x00 | u16 | group index |
| 0x02 | u16 | 0 |
| 0x04 | u16 | one more shape, not in the shape list and not read by the game (see below) |
| 0x06 | 10 bytes | 0 |
| 0x10 | u16 | key count K (number of shapes blended) |
| 0x12 | u16 | vertex count N |

Shape (8 bytes): `u16 position count (= N), u16 first position code,
u16 normal count, u16 first normal code`.

Position code (u16): bits 0-12 are the vector index. Bits 15, 14 and 13
negate X, Y and Z. Mirrored halves of the face share vectors this way.

### `.slk` layout

| Off | Type | Meaning |
|---|---|---|
| 0x00 | u32 | 0 |
| 0x04 | u16 | frame count |
| 0x06 | u16 | hold: 1 stops at the end (60 files), 0 loops (10) |
| 0x08 | u16 | group count (= sls G) |
| 0x0A | u16, u32 | 0 |
| 0x10 | u32 | key pool (f32), always 0x20 |
| 0x14 | u32 | u32 per track: index of its first float |
| 0x18 | u32 | u16 per track: bits 0-14 are the key count, bit 15 selects 4 floats per key (otherwise 3) |
| 0x1C | u32 | u16 per group: first track. One track per (group, key), so ΣK tracks. |

Groups with K = 1 still get a track, but the game never reads it. It is a
2-float placeholder `(1.0, …)` that overlaps the next track's first float.

### Validation

- `sls.py stats`: **70/70 pairs parse and check.**
  - Section sizes match the header counts.
  - The position codes add up to the shape sizes.
  - Every code's vector index is in range.
  - Every group's shapes have exactly N positions.
  - Each slk has G groups, its group-first table matches the sls key
    counts, and its track count is ΣK.
- 409 groups. K = 1 in 170 of them, and up to K = 20. The slk tracks have
  1017 3-float keyed tracks and 170 placeholders. No 4-float keys occur.
- Against the 04B4 model in the same archive: every vertex index is below
  the model's position count, for all 70 files.
- Normals: 69 files carry normal vectors and per-shape normal code
  ranges, but no normal code array exists (the 0x24 section is empty).
  `Morph_Blend` (`8005C464`) never touches normals. The normal data is dead.
- **Visual check:** Luigi with `biku_01` (startled) at frames 0, 6, 13, 22
  and 30. Groups 1-4 cross-fade through 6 mouth and cheek shapes, from a
  clenched grin to a wide-open scream and back (`sls_luige_biku_01.png`).
  Drawing the unused +0x04 shape of every group (`sls_extra_shape_crop.png`)
  gives a face shifted and distorted as a whole. It looks like the source
  mesh in another space, not an expression.

---

## `.clk`: material colour animation

**What it is:** RGBA keyframes for the material colour (material +0x00, see
`docs/format_mdl.md`), mostly alpha fades. Examples: the ghost `kisen*`
fade-outs, Bowser's bomb `danger.clk` (red blink), `kopakage`,
`oba00n/kinuno3`, the staff-roll pictures (`srcut*.clk`) and
`k_select.clk`.

**Where:** `clk/` in the character archives (`ObjArc_LoadClks` (`8018810C`), `/clk`
`0x804DD050` → `lbl_80389B68` +0x30/+0x34, `ObjArc_GetClk` (`80187AAC`)), and the
staff-roll and select-screen archives (`StaffRoll_LoadResources` (`8000F3F4`), `/clk` `0x804CFFC8`).
18 files.

| Function | Role |
|---|---|
| `Clk_Relocate` (`8005C920`) | Relocator: writes `base + header[0x08]` into each entry's +0x1C (stride 0x20). |
| `Clk_Play` (`8005C7AC`) | **Player:** for each entry, `material[m].colour = KeyEval_RGBA(pool, entry+4, frame)`. Then `frame += 1`. Past `frames`: hold 1 → `frames - 1`, hold 0 → `frame - frames` (loop). |
| `KeyEval_RGBA` (`800F2090`) | Four channel evaluations (`KeyEval_S16` (`800F1E1C`), s16 pool, time scale 1/30). Each result is truncated to an int and stored as one byte. There is **no clamping**, so out-of-range values wrap. |

### Layout

| Off | Type | Meaning |
|---|---|---|
| 0x00 | u16 | type, 1 |
| 0x02 | u16 | hold: 1 stops on the last frame (15 files), 0 loops (3: `danger`, `k_select` ×2) |
| 0x04 | u16 | entry count |
| 0x06 | u16 | frame count |
| 0x08 | u32 | offset of the s16 pool (= 0x0C + 0x20·n) |

Entry (0x20):

| Off | Type | Meaning |
|---|---|---|
| 0x00 | u16 | frame count (= header in all 81 entries) |
| 0x02 | u16 | material index |
| 0x04 | 4 × (u16 ×3) | R, G, B, A tracks: key count, first index, values per key (1 = constant, 3 = (t, v, tangent), 4 = (t, v, in, out)) |
| 0x1C | u32 | 0 in the file; becomes the pool pointer |

### Validation

- `lmanim.py stats`: **18/18 parse and check.** 81 entries. Tracks:
  243 constant, 73 with 4-value keys, 8 with 3-value keys.
- Every key value is within 0..255, so the missing clamp never matters on
  the disc.
- `kisen2.clk` plotted (`plot_kisen2_clk.png`): RGB constant at 255, alpha
  a smooth 255 → 25 → 255 fade over 674 frames. That smooth shape is a
  sanity check on the 1/30 tangent scale.

---

## Open questions

- `.anm` version byte (1 for doors, 2 for rooms): no reader found. The
  layout and evaluator are the same for both.
- `.sls` group +0x04 "extra" shape: written for every group, never read.
  Its positions do not match the model.
- The `.sls` normal data (vectors and per-shape normal ranges) has no code
  array and no reader.
- Demo-layout txp in a character archive (`situji/rousoku.txp`) and the
  out-of-range samplers in `bat3`/`bat4.txp`: whether the game ever loads
  them was not traced.
- The cutscene actor (`DemoActor_LoadMorph` (`800F2600`)) loads `.sls`/`.slk` pairs, but no demo
  code that plays them was found.
- The `.bas` files loaded next to room anims, and the `/pth`, `/geb` and
  `/bas` folders handled beside `/tmb` (`ObjArc_LoadPths` (`80187E7C`), `ObjArc_LoadBas` (`80188220`),
  `ObjArc_LoadGeb` (`80188324`)), are separate formats and not covered here.
