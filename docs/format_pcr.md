# Particle effect format (`.pcr`)

Decoder: [`tools/formats/pcr.py`](../tools/formats/pcr.py) (`info`, `dump`,
`json`, `build`, `check`). `build` turns the JSON back into the game's file.

This page was worked out only from the disc files and the game's own code in
`main.dol`. Function addresses are for the USA version. The field names are
ours; each meaning comes from what the code does with the value.

A `.pcr` file describes one particle emitter: where particles start, how they
move and how their size and colour change. The texture is not in the file. The
code picks it, for example from the name table `Effect_ByIdTable` (`803825DC`:
effect, texture, second texture).

The game has room for 128 emitters, 1024 particles and 1024 children at a time
(`ParticleMgr_Init`, `8015FA9C`).

There are 534 files, 269 different ones: 236 in `game_usa.szp` (and the same 236
in `game.szp`), 28 in `map4` and `map12`, 4 in `map3` and 1 in `res_slct.szp`.

## File

Big endian. All 534 files end exactly after the last block, without padding.

| Offset | Type | Meaning |
|---|---|---|
| +00 | char[4] | `1-00`, `1-01` or `1-02`; no code reads it, and all three have the same layout |
| +04 | u16 | offset of the motion block |
| +06 | u8 | 1 billboard (`LPSDrawBbm`), 0 oriented quad (`LPSDrawOrm`) |
| +07 | u8 | 0; no code reads it |
| +08 | | look block |

`KH_E`, which the code passes with every effect name, is not in the file. It is
the type of the archive folder `kh_effect` (its first four letters).

## Look block

An oriented quad starts with two more floats:

| Type | Meaning |
|---|---|
| f32 | stretch: length along the quad's direction, relative to the width |
| f32 | offset along that direction, in half lengths (1 puts the end at the particle) |

Both kinds go on with:

| Offset | Type | Meaning |
|---|---|---|
| +0 | u8 | colour mode, see below |
| +1 | u8 | loop length of the colours in frames |
| +2 | u8 | bit 0: colour time is the particle's age / life instead of the loop |
| | | bit 1 (oriented): draw two crossed quads |
| | | bit 2 (oriented): point away from the emitter instead of along the velocity |
| +3 | u8 | number of keys n |
| +4 | f32[n] | key times, 0 to 1 |
| | RGBA[n] | colours; alpha is multiplied by the texture's alpha |
| | RGBA[n] | second colours, colour modes 2 and 3 only; their alpha is not read |

Colours between two keys are blended linearly. Texture x colour is per channel.

| Mode | Result colour | Files |
|---|---|---|
| 0 | from the colour (dark texture) to white (bright texture) | 15 |
| 1 | texture x colour | 20 |
| 2 | from the second colour (dark) to the colour (bright) | 168 |
| 3 | texture x colour + second colour | 11 |
| 4 | the colour; the texture gives only the alpha | 55 |

File counts on this page are of the 269 different files.

A billboard always faces the camera. An oriented quad with no direction (speed
0, or a particle exactly at the emitter) is not drawn and its particle ends.

## Motion block

| Offset | Type | Meaning |
|---|---|---|
| +00 | u32 | flags |
| +04 | f32[3] | start point, added to the emitter's position |
| +10 | f32[3] | direction, a unit vector; the code replaces it when it gives the emitter one |
| +1C | f32[3] | extent of the box or cylinder; the code can replace it too |
| +28 | f32 | cone: tangent of the largest angle to the direction |
| +2C | curve | rate: new particles per frame |
| | f32 | random part of the rate, as a fraction (+-) |
| | f32 | inner: 0 fills the shape, 1 uses only its surface |
| | curve | radius of the sphere |
| | curve | start speed, units per frame |
| | 0x48 bytes | fixed fields |
| | | one block per flag bit |

A **curve** is a single f32. When one of its two flag bits is set it is a u8 key
count n, three 0 bytes, f32[n] times and f32[n] values. The time is the frame
within the emitter's cycle, from 0 to 1.

### Flags

| Bits | Meaning | Files |
|---|---|---|
| `3` | shape: 1 sphere, 2 box, 3 (or 0) cylinder around the direction | |
| `C` | aim, see below | |
| `10` | limit the speed to the maximum | 0 |
| `40` / `80` | rate has keys: held until the next key / blended | 113 / 33 |
| `100` / `200` | radius has keys: held / blended | 0 / 4 |
| `400` / `800` | speed has keys: held / blended | 0 / 9 |
| `2000` | children block | 13 |
| `4000` | children take the particle's colour | 1 with children |
| `10000` to `800000` | the other blocks, below | |

No code tests bits `20`, `1000` or `8000` or anything above `800000`, and no
file sets them. 43 files set `4000` without children, where it does nothing.

| Shape | Aim 1 | Aim 2 | Aim 3 (or 0) |
|---|---|---|---|
| sphere | away from the centre | from the centre, inside the cone | away from the centre, in the plane across the direction |
| box | along the direction | same | same |
| cylinder | away from the axis | along the axis | away from the axis |

Extent x, y, z are the half sizes of the box, which is always filled. For a cylinder x is the radius and
y half the height.

### Fixed fields

Offsets from the end of the speed curve. t is the particle's age / life.

| Offset | Type | Meaning |
|---|---|---|
| +00 | f32 | random part of the start speed, as a fraction (+-) |
| +04 | f32 | drag: the velocity is multiplied by this every frame |
| +08 | f32 | up to this much is taken off the drag at random |
| +0C | f32 | maximum speed (needs flag `10`; 0 in every file) |
| +10 | f32 | t where the size has grown to 1 |
| +14 | f32 | t where the size starts to change again |
| +18 | f32 | size factor at birth |
| +1C | f32 | size factor at the end |
| +20 | f32 | size; the quad's side is 50 units at size 1 |
| +24 | f32 | random part of the size, as a fraction (+-) |
| +28 | f32 | t where the fade-in ends |
| +2C | f32 | t where the fade-out starts; alpha reaches 0 at the end |
| +30 | f32 | flicker: up to this fraction of alpha is taken off at random each frame |
| +34 | f32 | up to this fraction of the life is taken off at random |
| +38 | s16 | spin per frame, 65536 to a full turn |
| +3A | s16 | random part of the spin (+-) |
| +3C | s16 | random start angle (+-) |
| +3E | s16 | particle life in frames |
| +40 | s16 | cycle: the emitter's own period in frames |
| +42 | u8 | age at which the blocks below start to act |
| +43 | u8 | random start frame in the colour loop |
| +44 | u8 | stop emitting after this many cycles, 0 never |
| +45 | u8 | blend factors: low half source, high half destination (`GXSetBlendMode`) |
| +46 | u8 | depth: bit 3 test, bits 0 to 2 compare function, bits 4 to 7 write (`GXSetZMode`) |
| +47 | u8 | 0; no code reads it |

Blending is `14` (add, 196 files) or `54` (normal alpha, 73). Depth is `0B`
(tested, not written, 259) or `03` (not tested, 10).

### Blocks

In this order in the file. They act on every particle, once per frame.

| Flag | Name | Fields | Effect | Files |
|---|---|---|---|---|
| `10000` | gravity | f32[3] | added to the velocity | 152 |
| `20000` | drift | f32[3] | added to the position | 57 |
| `40000` | vortex | f32[3] axis, f32 turn, f32 spread, f32 core gain, f32 core size | turns the particle around the axis by `turn` radians and moves it outward by `spread` x its distance; see below | 33 |
| `80000` | go to | f32[3] point, f32 factor | replaces the velocity with factor x distance toward the point (exactly so with drag 1) | 0 |
| `100000` | spring | f32[3] point, f32 factor | adds factor x distance toward the point to the velocity | 30 |
| `200000` | noise | f32[3] strength, u8 cell shift, u8 map, u8 distance, u8 0 | pushes along the slope of a noise map | 34 |
| `400000` | shake | f32 | random push on each axis (+-) | 84 |
| `800000` | flow | f32[3] axis, f32 along, f32 outward | replaces the velocity: `along` on the axis, `outward` x distance away from it | 2 |
| `2000` | children | 0x14 bytes, below | leaves copies behind | 13 |

- **Vortex.** With a core size other than 0, both effects are multiplied by
  `core size * (1 + core gain) / (core size + d * d)`, d being the distance
  from the axis: strongest in the middle.
- **Noise.** There are six maps of 32 x 32 texels in `main.dol`
  (`LPSDynamics_NoiseMapPtrs`, `80381678`). One cell is 2^shift units wide. The
  push is the difference between two samples, `distance` units to each side.
  Files use maps 0, 2, 3 and 5.

Children stay where they were made, keep their size and fade out evenly. They are
billboards with the second texture (or the first, if there is none).

| Offset | Type | Meaning |
|---|---|---|
| +00 | f32 | size, relative to the particle's size at that moment |
| +04 | f32 | alpha, 0 to 1 |
| +08 | f32 | random offset on each axis (+-) |
| +0C | RGBA | colour, unless flag `4000` is set; its alpha is not used |
| +10 | u8 | life in frames |
| +11 | u8 | one child every this many frames of the particle's age |
| +12 | u8[2] | 0; no code reads them |

## Where the game reads it

| Address | Function | Role |
|---|---|---|
| `8015FE9C` | `ParticleMgr_Emit` | starts an emitter from a file and one or two textures |
| `80160064` | `ParticleMgr_ReloadEmitter` | gives a running emitter another file; it leaves the look alone when the new file is an oriented quad |
| `8015EE98` | `LPSDynamics_SetResource` | unpacks the motion block |
| `80161618`, `80161ECC` | `LPSDrawBbm_SetResource`, `LPSDrawOrm_SetResource` | unpack the look block |
| `8015D1C0` | `LPSDynamics_EmitParticles` | rate, shape, aim, start values |
| `8015E958` | `LPSDynamics_UpdateParticles` | drag, size, alpha, spin, cycles |
| `8015E2E8` | `LPSDynamics_ApplyFieldsToParticle` | gravity to flow |
| `8015F450` | `LPSDynamics_SpawnTrailParticles` | children |
| `8016169C`, `801620AC` | `LPSDrawBbm_Draw`, `LPSDrawOrm_Draw` | colours and quads |
| `801611CC` | `LPSDraw_DrawChildren` | children |
| `801604FC` | `ParticleMgr_Draw` | blend and depth modes |

The code sometimes overwrites values after loading, so an effect in the game can
differ from its file. `Effect_EmitSuiWarp` (`80167D54`) writes the vortex, the
flow and the start point, `Effect_EmitElementGhost` (`80165654`) the size, rate,
radius and drift.

## Names

- Almost every file is named in full in `main.dol`.
- `PECandleMgr_PlayNamed` (`80164D1C`) is the only code that uses the bare string
  `.pcr`: it adds it to the text of an event script's `EFFECT` command.
  `event07.txt` starts `candle_yure` and `candle_kie` this way, `event76.txt`
  `candle_fat` and `candle_moe`.
- Upper and lower case do not matter (`ebi_A.pcr` in the code, `ebi_a.pcr` in the
  archive).

## Parts nothing uses

- **Features with code but no file:** the speed limit, the "go to" block and
  held keys for radius and speed.
- **Keys that are never reached.** `bbbm_a`, `boba`, `kbm_02` and `bdhit03ok`
  have a third colour at time 1, where the second already is.

Files that no code string, event script or data table names, on either disc
(candidates; a name could still be built in a way we did not see):

| File | Notes |
|---|---|
| `element_test1a`, `b`, `c` | the name says test; `a` and `c` differ from `elemh_fire_a` and `c`, which the code names, in 7 bytes each, and have the older version `1-00` |
| `elh_fire_a`, `b`, `elh_ice_a`, `b` | fire and ice effects; `elh_ice_b` is the only file whose children take the particle's colour |
| `odo` | crossed quads shooting up from a wide disc |
| `smlp` | a large red and green ring that spreads and rises |
| `mhead` (map 4 and 12) | `mleg` with a shorter cycle and two other colours, 6 bytes in all; the code names `mleg` |

`orasui.pcr` is named only in row 20 of `Effect_ByIdTable`, and no call asks for
that number.

Two names in the code have no file on either disc: `obk_s_c1.pcr` (row 5, which
no call asks for) and `note_horn.pcr`, one of the six notes of
`Effect_EmitMusicNote` (`8016677C`). `ParticleMgr_Emit` does nothing without a
file.

## How it was checked

`pcr.py check` parses every file, requires the last block to end at the last
byte, rebuilds the file from the parsed values and compares it byte for byte, and
tests value rules (unit vectors, key times, fade limits, zero padding). It finds
no problem in the 534 USA files or the 297 Japanese ones, and reports files
damaged on purpose. The movement and the look have been read from the code; they
have not been compared with the running game.

## Japan and USA

The 297 files of the Japanese disc are identical to the USA files of the same
path. The USA disc adds copies in `game_usa.szp` and `Kawano/ENGLISH/res_slct.szp`.
