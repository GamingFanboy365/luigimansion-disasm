# Joint animation format (`.key`)

Decoder: [`tools/formats/mdl.py`](../tools/formats/mdl.py) (`KeyAnim`, the
`anims` command, and `--anim` / `--frame` on `obj` and `render`). The model
format it animates is in [format_mdl.md](format_mdl.md).

This page was worked out only from the disc files and the game's own code in
`main.dol`. Function addresses are given so each claim can be checked in
`build/GLME01/asm`.

A `.key` file holds one skeletal animation for a `.mdl` model. Character
archives (`model/*.szp`, and the `.arc` files inside `Game/game.szp`) keep
them in a `/key` folder next to `/model`. A few sit elsewhere: the demo
archives in `Ajioka/ADemo`, `Effect/door.key`, and `/keyd/oba.key` in
`Nakamura/gallery.bin`.

## Where the game reads it

| Address | Role |
|---|---|
| `CharArc_Load` (`80061C94`) | Character archive loader. It reads every file in `/key` and passes each one to `Key_Relocate` (`80061A24`). |
| `Key_Relocate` (`80061A24`) | **Relocator.** It adds the file's base address to the five pointers at 0x0C-0x1C. It asserts that 0x0C, 0x14 and 0x18 are 4-aligned and 0x10 and 0x1C are 2-aligned. If the top bit of 0x0C is already set, the file was relocated before and it returns. The gallery (`Gallery_Init`) calls it directly on `/keyd/oba.key`. |
| `MdlInst_SetKey` (`8005AA3C`) | Sets the instance's animation (instance +0x08). When the animation changes, it clears the per-joint rotation search caches. |
| `MdlInst_ResetKeyCache` (`8005A978`) | Clears the same caches without changing the animation. |
| `MdlInst_SetFrame` (`8005AA34`) | Sets the instance's frame (instance +0x0C, f32). |
| `MdlInst_CalcJoints` (`80058918`), `MdlInst_Calc` (`800589B0`) | Compute the joint matrices. Both call `Key_CalcJointTree` (`8005B660`) on the first node, with the given root matrix (or identity at `0x8021DA4C`) and scale (1, 1, 1) from `0x8020C1C8`. `MdlInst_Calc` (`800589B0`) then builds the envelope matrices (`MdlInst_CalcEnvelopes` (`80058850`)). |
| `Key_CalcJointTree` (`8005B660`) | **Joint tree walk** (recursive: child first, then sibling). It evaluates each node's joint and composes it with its parent. See *Hierarchy*. |
| `Key_CalcJointLocal` (`8005AF0C`) | **Evaluates one joint's local matrix.** It reads the nine channels and builds the matrix with `Mtx_MakeSRT_S16` (`8000A40C`) (flags bit 1 set) or `Mtx_MakeRT_S16` (`8000A330`) (bit 1 clear). It leaves the scale in the global `lbl_803CFAF0`. |
| `Key_EvalF32` (`8005AB04`) | Evaluates a float (scale or translation) channel with at least two keys: a Hermite curve. |
| `Key_EvalAngle` (`8005AC34`) | Evaluates a rotation channel with at least two keys: a Hermite curve on s16 keys, with a per-joint cache of the last key index. It returns a 16-bit angle. |
| `Mtx_MakeSRT_S16` (`8000A40C`) | Builds `T · Rz · Ry · Rx · S` from three 16-bit angles, a scale and a translation. |
| `Mtx_MakeRT_S16` (`8000A330`) | Builds `T · Rz · Ry · Rx` from three 16-bit angles and a translation. |
| `DemoMorphInst_UpdateKey`, `Event06_UpdateModels`, `StaffRoll_Run`, `DataSelect_UpdateModels` | Actor and menu code that advances the frame. They compare it with the header's length at 0x04. `DemoMorphInst_UpdateKey` holds the last frame when flags bit 0 is set and wraps otherwise. |

The sine and cosine tables used by the matrix builders are at `0x80218238`.
Both are indexed by `(angle >> 4) & 0xFFF`, so a full turn has 4096 steps.
The cosine table at `0x80219238` is the sine table moved on by a quarter turn.
`PSMTXConcat`, `PSMTXCopy` and `C_MTXScale` are a 3x4 matrix concat,
copy and scale. Their code matches the Dolphin SDK's `PSMTXConcat`,
`PSMTXCopy` and `PSMTXScale`.

Model instance fields used here (layout from `MdlInst_Init`): +0x04 model,
+0x08 animation, +0x0C frame (f32), +0x14 joint matrices (0x30 each), and
+0x28 one 12-byte record per joint. That record holds three u16 rotation
search caches (X, Y, Z) and, at +0x08, a pointer to an optional runtime
override block. The override block is not file data. Its flags make
`Key_CalcJointTree` (`8005B660`) use another animation and frame for that joint and its
children (bit 0). They also apply extra rotations (bits 1 and 2:
`Key_AimJointZKeepX`, `Key_AimJointZKeepY`), a quaternion (bits 3 and 8: `Key_MtxFromOverrideQuat`
builds a matrix from the quaternion at +0x34) or a further SRT (bits 4 and 5).
With bit 6, the walk clears the flags and calls `JointCtrl_SolveIKChain` with the node
and the joint's matrix slot. The world matrix is copied to +0x44.

## Header (0x20 bytes, big-endian)

| Off | Type | Meaning | Evidence |
|---|---|---|---|
| 0x00 | u16 | 0 | all 2015 files |
| 0x02 | u16 | joint count | per-joint tables below; equals the model's joint count |
| 0x04 | u16 | length in frames | frame wrap/hold in `DemoMorphInst_UpdateKey`, `Event06_UpdateModels`; equals the last key time in nearly every track |
| 0x06 | u16 | length + joint count | 2015/2015 files; no reader found |
| 0x08 | u32 | flags: bit 0 play once, bit 1 scale in SRT | bit 0: `DemoMorphInst_UpdateKey`; bit 1: `Key_CalcJointLocal` (`8005AF0C`), `Key_CalcJointTree` (`8005B660`) |
| 0x0C | ptr | scale value pool, f32 | `Key_CalcJointLocal` (`8005AF0C`) |
| 0x10 | ptr | rotation value pool, s16 | `Key_CalcJointLocal` (`8005AF0C`) |
| 0x14 | ptr | translation value pool, f32 | `Key_CalcJointLocal` (`8005AF0C`) |
| 0x18 | ptr | first-element table: 9 × u32 per joint (0x24 bytes) | `Key_CalcJointLocal` (`8005AF0C`) (`joint * 0x24`) |
| 0x1C | ptr | key-count table: 9 × u16 per joint (0x12 bytes) | `Key_CalcJointLocal` (`8005AF0C`) (`joint * 0x12`) |

Pointers are offsets from the file start. The game relocates them in place.
On the disc 0x0C is always 0x20, and the sections follow in header order. The
file ends right after the count table. In 1088 files the rotation pool has
one unused trailing s16 to keep the translation pool 4-aligned.

Flags on the disc: 0 (135 files), 1 (514), 2 (643), 3 (723). Looping
cycles such as `wait`, `walk` and `run` have bit 0 clear. One-shots such as
`jump`, `death` and `act` have it set.

## Channels

Both per-joint tables list nine channels in this order:

| Index | Channel | Pool | Default |
|---|---|---|---|
| 0-2 | scale X, Y, Z | 0x0C (f32) | 1.0 (`0x804DA534`) |
| 3-5 | rotation X, Y, Z | 0x10 (s16) | 0 |
| 6-8 | translation X, Y, Z | 0x14 (f32) | 0.0 (`0x804DA548`) |

For each channel, the count table gives `n` (bits 0-14) and a *wide* flag
(bit 15). The first-element table gives an element index *i* into that
channel's pool:

- `n = 0`: the default value. This never occurs on the disc.
- `n = 1`: a constant, `pool[i]`. For rotation, the value is shifted left
  by 4 to give a 16-bit angle.
- `n ≥ 2`: `n` keys stored from `pool[i]`. Each key is `(time, value,
  tangent)`, or `(time, value, in-tangent, out-tangent)` when the wide flag
  is set. Rotation keys are s16 throughout. Their time and tangent are
  read through GQR5, which `Boot_InitSystem` sets to signed 16-bit with no
  scale.

Pools are shared: many constants point at the same element (for example
`1.0` at the start of the scale pool).

## Evaluation

### Float channels (`Key_EvalF32` (`8005AB04`))

1. If `frame ≤ t[0]`, return `v[0]`. If `frame ≥ t[n-1]`, return `v[n-1]`.
2. Otherwise, take the segment `k` with `t[k] ≤ frame < t[k+1]`.
3. Evaluate a cubic Hermite curve with times converted to seconds (×
   `1/60`, `0x804DA530`):

   ```
   s = (frame - t0) / 60          d = (t1 - t0) / 60          u = s / d
   v = v0·(1 - 3u² + 2u³) + v1·(3u² - 2u³) + m0·s·(1 - u)² + m1·s·u·(u - 1)
   ```

   `m0` is key *k*'s out-tangent (its only tangent if it is not wide).
   `m1` is key *k+1*'s in-tangent (field +2). Tangents are therefore in
   units per second.

### Rotation channels (`Key_EvalAngle` (`8005AC34`))

The same curve is used, with these differences:

- Values are in units of 1/4096 of a turn. They are converted to degrees
  (× 0.087890625 = 360/4096, `0x804DA540`) before the curve. Tangents are
  used as they are, in degrees per second.
- The result is converted to a 16-bit angle: × 182.04445 (65536/360,
  `0x804DA544`), rounded half away from zero (± 0.5, then `fctiwz`), and
  truncated to s16. The matrix builders then use only the top 12 bits.
- Outside the keys, the first or last value is held.
- The segment search starts from the joint's cached key index (instance
  +0x28). It walks backwards while `frame < t[k]`, and forwards while
  `frame > t[k+1]`. The result is the segment with
  `t[k] ≤ frame ≤ t[k+1]`, so playing forwards or backwards gives the same
  values. `mdl.py` searches from key 0 instead.
- A zero-length segment (two keys with the same time) would divide by zero.
  The NaN converts to angle 0. Only `okami1/ugoku.key` has such keys (3
  tracks), and the stateless search never lands on them except at frame 0
  of one track, where both values are 0.

### Joint local matrix (`Key_CalcJointLocal` (`8005AF0C`))

- `L = T · Rz · Ry · Rx · S` if flags bit 1 is set (`Mtx_MakeSRT_S16` (`8000A40C`)).
- `L = T · Rz · Ry · Rx` otherwise (`Mtx_MakeRT_S16` (`8000A330`)). The scale is handled
  by the walk below.

Here `Rx` is the rotation about X by the X angle, and so on. Because of the
order, X is applied to the vertex first. The builders take sine and cosine
from the 4096-entry tables.

### Hierarchy (`Key_CalcJointTree` (`8005B660`))

The walk follows the model's node tree (first child, then next sibling, both
relative). It uses each node's own index (node +0x0) as the joint index into
the `.key` tables and into the matrix array. Starting from the root matrix
`P` and scale `(1, 1, 1)`:

- **Flags bit 1 set (SRT):** `W = P · L`. The joint matrix is `W`, and the
  children get `W` as their parent. Scale is inherited like any other
  transform.
- **Flags bit 1 clear:** the joint's translation is first multiplied
  component-wise by the parent's accumulated scale `Sp`. Then `W = P · L`,
  and the accumulated scale is `Sa = Sp · S` (component-wise). The joint
  matrix is `W · diag(Sa)`. The children get `W` (without the scale) and
  `Sa`. A joint's scale therefore never shears or rescales its children's
  rotations. It only spaces them out and sizes their geometry.

The joint matrices feed the skinning described in
[format_mdl.md](format_mdl.md#skinning). Rigid geometry uses `J[j]`, and
envelopes use `Σ w·J[j]·IB[j]`.

### Matching an animation to a model

Nothing in the file names its model. The game simply sets an archive's key
on that archive's model instance (`MdlInst_SetKey` (`8005AA3C`)). The walk only visits the
model's nodes, so the key needs at least the model's joint count:

- 2013 of the 2015 files have the same joint count as a model in the same
  archive or sub-archive.
- `Effect/door.key` (5 joints) belongs to `Effect/door.mdl` (5 joints).
- `Nakamura/gallery.bin:/keyd/oba.key` has 23 joints. `Gallery_Init` puts it
  on each of the one-joint portrait models in `/mdld`, so only joint 0 is
  used.

`bmario.szp` (Mario) shares Luigi's 65-joint skeleton and a copy of Luigi's
animation set. Either archive's keys pose either model.

## Validation

- **Corpus:** 2015 `.key` files. 1819 are in `/key` folders, including
  those in the `Game/game.szp` and `Game/game_usa.szp` sub-archives. The
  other 196 are elsewhere: at the root of the `Ajioka/ADemo` demo archives,
  in the `Kawano` select-screen archives, `Effect/door.key` and
  `/keyd/oba.key`.
- **2015/2015 parse.** In every file:
  - The header pointers are in order.
  - The count table ends exactly at the end of the file.
  - 0x06 equals the length plus the joint count.
  - Every track lies inside its pool.
  - Key times never decrease.
  - The pools are fully referenced, apart from the rotation-pool alignment
    padding.
- **Channels:** 568,431 in total.

  | | Constant | Animated |
  |---|---|---|
  | Scale | 185,917 | 3,560 |
  | Rotation | 127,102 | 62,375 |
  | Translation | 183,245 | 6,232 |

  48 animated tracks use the wide (separate in/out tangent) layout. Key
  spacing is usually 1-12 frames. Length ranges from 0 to 1350 frames
  (median 45), and joint count from 1 to 124.
- **Posing:** every key that has a model (2013) was posed at frames 0,
  length/2 and length. All joint matrices are finite.
- **Renders:** Luigi, Mario (`bmario` and the demo `dmario`), the portrait
  ghosts (pianist, fortune-teller, painter) and a Boo were each rendered in
  several animations, covering both scale modes and both play modes. They
  come out in natural poses with no exploded or twisted limbs: walking,
  running, jumping, startled, playing the piano, painting, floating, and
  the Boo's squash on `appear`.
- **Bone lengths:** at frame 0 of the character animations, about 76% of
  parent-child joint distances match the bind pose within 1%. The rest come
  from animated translation or scale channels. This is a rough check only.

CLI:

```
mdl.py anims model/luige.szp                       # list a character's animations
mdl.py render model/luige.szp out.png --anim walk0 --frame 25
mdl.py obj model/telesa.szp outdir --anim fly --frame 15
mdl.py render model/bmario.szp out.png --anim model/luige.szp:run0
mdl.py render Game/game.szp out.png --anim vhead.arc:vhead/key/bk_vhd.key
```

`--anim` takes a `.key` file, `ARCHIVE:NAME`, or a name inside the model's
archive (full path, path tail, file name or stem). A frame past the end
wraps for looping animations and holds for play-once ones, as
`DemoMorphInst_UpdateKey` does. Without `--anim`, the output is unchanged: the bind
pose.

## Still unknown

- Header field 0x06 (always length + joint count) has no reader.
- What drives the frame speed per actor. `DemoMorphInst_UpdateKey` and `DataSelect_UpdateModels`
  add a caller-supplied step. The callers were not traced.
- The runtime override block at instance +0x28 (+0x08): which actors set
  it (head turning, look-at, hand-held objects) and what each flag means
  exactly.
- `mdl.py` evaluates in double precision. The game uses single precision,
  which can move a rotation by one unit of 1/65536 turn before the table
  drops the low 4 bits.
