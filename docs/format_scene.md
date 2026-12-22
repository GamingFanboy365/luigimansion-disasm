# Cutscene files (`.cmn`, `.pth`, `.lig`, `.scd`, `.sco`)

Decoder: [`tools/formats/scene.py`](../tools/formats/scene.py) (`info`, `json`,
`csv`, `check`). The asset extractor writes each file as JSON.

This page was worked out only from the disc files and the game's own code in
`main.dol`. Function addresses are for the USA version.

| Ending | Files | Holds | Read by |
|---|---|---|---|
| `.cmn` | 43 | camera of an event | `EvtCamera_EvalKeys` (`80024168`) |
| `.pth` | 138 | movement that goes with a character animation | `ObjArcPth_Eval` (`800F405C`) |
| `.lig` | 20 | moving lights of an event | `EvtPathLight_Start` (`800F3D38`), `DemoLight_UpdateKeyed` |
| `.scd` | 91 | camera, ambient colours, lights and fog of a scene, as curves | the `Sco_Eval…` and `Demo_Apply…` functions |
| `.sco` | 91 | settings of the same scene | the same |

One more `.scd`/`.sco` pair, `gb_demo`, is inside `main.dol`, in the archive
`gameboy.szp`.

All 383 files parse, and the values in use end where the file ends, apart from
zero padding of less than 32 bytes. Times are frames, 30 per second.

## Curves

Every moving value is a 6-byte **track**: u16 number of keys, u16 first value,
u16 stride. The values are in a table of f32 or s16 that the whole file shares.

| Stride | One key |
|---|---|
| 1 | the value itself: a constant |
| 3 | time, value, slope |
| 4 | time, value, slope coming in, slope going out |

`KeyEval_F32` (`800F1C58`) joins two keys with a cubic Hermite curve; slopes are
per second. Before the first key and after the last one the value holds. A count
of 0 means that the curve is not there. The code does not test for this: it
still reads the value at that place, but does not use it for anything visible in
the files where it happens (the target of a light without a direction).

## `.cmn`: event camera

| Offset | Type | Meaning |
|---|---|---|
| +00 | u16 | length in frames |
| +04 | track[6] | eye x, y, z; target x, y, z |
| +28 | track | roll in degrees |
| +2E | track | field of view in degrees, kept at 10 or more |
| +34 | track[2] | near and far (always 1 and 327,680); not read |
| +40 | f32 | aspect, always 1.18; not read |
| +44 | f32[] | values |

The event's position is added to eye and target. The names near, far and aspect
come from the camera block of `.scd`, which has the same layout.

## `.pth`: character movement

| Offset | Type | Meaning |
|---|---|---|
| +00 | u16 | length in frames |
| +04 | track[3] | position x, y, z (f32) |
| +16 | track[3] | rotation x, y, z (s16, 4,096 to a full turn) |
| +28 | u32 | offset of the f32 values |
| +2C | u32 | offset of the s16 values |

## `.lig`: event lights

u16 length, u16 number of lights, then the offsets of the lights, the f32 values
and the s16 values. One light is 0x5C bytes:

| Offset | Type | Meaning |
|---|---|---|
| +00 | u16 | flags; `4` makes a light with a direction. All files have `2` |
| +02 | u16[2] | passed on to `Light_Add`; meaning not traced |
| +08 | track[6] | position and target |
| +2C | track | cone angle (the code uses half of it) |
| +32 | track | not read |
| +38 | track[2] | read, but the result is not used |
| +44 | track[3] | colour (s16, clamped to 0-255) |
| +56 | track | not read; always 1 |

Since no file sets flag `4`, every event light shines in all directions.

## `.scd`: scene curves

| Offset | Type | Meaning |
|---|---|---|
| +00 | u16 | length in frames |
| +02 | u16 | ambient colours |
| +04 | u16 | lights |
| +08 | u32[4] | offsets of the camera, ambient colours, lights and fog; 0 = none |
| +18 | u32[2] | offsets of the f32 and s16 values |

- **Camera:** f32 aspect, then the ten tracks of a `.cmn` camera.
- **Ambient colour** (0x24 bytes): name (16 bytes), three colour tracks.
- **Light** (0x68 bytes): name (16 bytes), u16 type (5 with a cone, 3 without),
  then from +14 the same tracks as a `.lig` light has from +08. The two tracks
  at +44 and +4A are added up as the light's reach.
- **Fog:** red, green, blue and alpha tracks (s16), start and end tracks (f32).
  No file has it.

## `.sco`: scene settings

Fixed layout of 0x294 bytes. Every block starts with s16 **curve**, the number of
the `.scd` entry that moves it (-1 = none), and s16 **flags**, where bit 0 turns
the block on. The result is always the value here plus the value of the curve.

| Offset | Block |
|---|---|
| +000 | f32 animation frames per game frame: 0.5 in 56 files, 1 in 33 |
| +004 | camera: eye, target, roll, aspect, field of view, near, far |
| +034 | two ambient colours, 0xC bytes each |
| +04C | eight lights, 0x38 bytes each: spot and distance function, position, target, colour, cone angle, distance, brightness. Flags: `2` distance, `4` spot, `8` highlight |
| +20C | fog: type, range adjustment, colour, start, end |
| +22C | shadow light: eye, target, cone angle, scale, colour (`Demo_ApplyKeyedLightCamera`) |
| +25C | second camera, drawn into the texture of an actor's model: actor and texture number at +28C and +28E (`Demo_ApplyKeyedRenderTextureCamera`) |
| +290 | u8 ambient alpha for that second picture |

The last two blocks point to `.scd` *lights*, not to cameras: the scene is seen
from where that light is.

## Not in use

- All fog comes from the `.sco`, because no `.scd` has fog curves.
- `Kawano/res_stf1.szp` to `res_stf4.szp` hold the staff-roll scenes `srcut1` to
  `srcut4` a second time. The game loads `res_aaa1` to `res_aaa4` instead, in
  both versions.

## Checks

- `scene.py check` parses every file: no track points outside its table, key
  times are in order, and nothing but padding is left over.
- The curve formula is the one in the code; the pictures were not compared with
  the running game.
