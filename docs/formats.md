# File formats

Decoders live in [`tools/formats/`](../tools/formats). Each script's
docstring documents the byte layout. Everything here is worked out from the
game's own files and `main.dol`; where public documentation was used to
get started, it is named, and every claim was checked against the data.

Counts are files on the USA disc, including files inside archives.

## Containers and compression

| Format | Files | Status | Tool | Notes |
|---|---|---|---|---|
| Yay0 (`.szp`) | 480 | **Done** | `yay0.py` | Output byte-identical to decomp-toolkit on all 480 files. |
| RARC (`.arc`, `.mdl` outer, `.szp` inner) | 36 + 480 | **Done** | `rarc.py list/extract` | Listing matches decomp-toolkit. |

## Audio and video

| Format | Files | Status | Tool | Notes |
|---|---|---|---|---|
| H4M / HVQM4 1.3 (`.h4m`) | 1 | **Done** (container, audio, video) | `h4m.py info/audio/video/frames/dump`, `hvqm4.py`, `hvqm4_verify.py` | `Movie/pikminS.h4m`: 640x480, 3669 frames at 29.97 fps, 123 GOPs (I + 29 P each). Audio format 4 = AFC ADPCM, 32 kHz stereo, 122.42 s (exactly the video length). |
| AFC stream (`.afc`) | 2 | **Done** | `afc.py` | `Stream/TMOpen.afc`, `Stream/TMansion.afc`, 44.1 kHz stereo. |
| AW wave bank (`.aw`) | 4 | **Done** | `aw.py AAF BANKS_DIR OUT_DIR`, `aw.py AAF BANKS_DIR --check` | Headerless sample data; offsets, rates, loops and wave ids come from `JaiInit.aaf`. 1030 waves, all 4-bit ADPCM in 9-byte frames (the `.afc` frame, mono), 923.7 s. Wave bytes plus padding to 32 equal the file size for all four files. See [format_audio_bank.md](format_audio_bank.md). |
| AAF audio init (`.aaf`) | 1 | **Done** (wave systems, instrument banks), sequence index, sound table; two small tables not examined | `aaf.py FILE [--json]` | Command list, 4 wave systems (`WSYS`), 6 instrument banks (`IBNK`: 593 instruments, 6 percussion sets), sequence archive index, stream table. See [format_audio_bank.md](format_audio_bank.md). |
| Sequence archive (`Seqs/JaiArcS.arc`: `.com`, `.bms`) | 1 | **Done** (byte code, sound ids); MIDI export is an approximation | `jaiseq.py AAF ARC [--list, --extract DIR, --dump ENTRY, --check, --midi ENTRY OUT.mid]` | 82 sequences behind 89 index entries. Every command reached decodes and no byte is left undecodable. See [format_audio_seq.md](format_audio_seq.md). |

### H4M reverse-engineering notes

- Header and block layout were first described by the MultimediaWiki
  [H4M page](https://wiki.multimedia.cx/index.php?title=H4M). Every field
  was checked against `pikminS.h4m`. That page lists audio format 4 as
  "DPCM"; in this game it is AFC ADPCM.
- **Audio codec, from main.dol.** The stream has 9-byte frames with
  low-entropy header bytes every 9 bytes (and an 18-byte period:
  left/right). The header's nibble ranges (shift 0-12, index 0-15) match
  JAudio AFC. The coefficient table was found in `.data` at `0x8038F080`,
  followed by the signed nibble table at `0x8038F0C0`. The function that
  reads them (`0x8019426C`) gives the exact arithmetic: 16-bit wrap
  (`extsh`), no clamping, and a ping-ponged history pair per channel.
- Validation: decoded stereo channels correlate at 0.89, and the decoded
  length equals the video length to the sample.
- **Video decoder location (from main.dol):** the HVQM4 library is a
  self-contained cluster at `0x801FA5EC`-`0x80200094`, between the GX SDK
  and the MSL runtime. The game's player (`AudioFileStream_DecodeVideoFrame`) switches on the
  packet frame type:

  | Frame type | Calls | Role |
  |---|---|---|
  | `0x10` | `Hvqm4_DecodeIFrame` | decode I-picture |
  | `0x20` | `Hvqm4_DecodePFrame` | decode P-picture: tail-calls the B routine with the future reference set to the past one (`r7 = r5`) |
  | `0x30` | `Hvqm4_DecodeBFrame` | decode B-picture |

  Setup entry points called from `AudioFileStream_Start`: `Hvqm4_Init` (builds
  lookup tables via `Hvqm4_InitTables`), `Hvqm4_SetVideoInfo`, `Hvqm4_GetWorkSize`, and
  `Hvqm4_SetupContext` (uses the 70x38 basis "nest" dimensions). Four functions
  with no direct callers (`Hvqm4_McCopy4x4`, `Hvqm4_McCopy4x4AvgV`, `Hvqm4_McCopy4x4AvgH`,
  `Hvqm4_McCopy4x4Avg2x2`) are reached through the pointer table `Hvqm4_McCopyFuncs`;
  they are the 4x4 motion-compensation copies. The original names of
  these library functions are not publicly documented, so they keep
  their `fn_` names.
- **Verification.** `tools/formats/hvqm4.py` is a reimplementation
  written from the routines below. `tools/hvqm4_verify.py` runs the game's
  own decoder functions from `main.dol` under the Unicorn CPU emulator and
  compares every frame byte for byte. All 3669 frames of `pikminS.h4m` are
  identical.

### Wave bank notes

- **Code and data.** The tables are parsed the way `AudioWaveSys_Parse` and
  `AudioBank_Relocate` walk them. The samples are decoded by the DSP program,
  so the frame layout was confirmed on the data: each looped wave stores the
  two samples before its loop frame, and `aw.py` reproduces them for all 197
  looped waves.
- **Nothing hidden.** Every wave is used by an instrument, and the bytes
  between waves are leftovers of earlier waves. 193 looped waves keep samples
  after their loop end (2.77 million samples in all); the WAV files include
  them.

### HVQM4 video bitstream (from main.dol)

Output is planar YCbCr 4:2:0, the Y plane followed by Cb and Cr
(`0x70800` bytes per 640x480 frame). The PNG output in `h4m.py frames`
converts with full-range BT.601 coefficients; the Y4M output leaves the
conversion to the player.

**Bit reading.** Every sub-stream is read MSB-first from big-endian
32-bit words (`Hvqm4_ReadBit`). Huffman trees are sent in-band at the start
of a stream (`Hvqm4_ReadHuffTree`). A `1` bit means an internal node, followed by
its 0-branch and 1-branch. A `0` bit means a leaf, followed by an 8-bit
symbol. The leaf value is the symbol, optionally sign-extended, shifted
left by a per-tree amount and stored as `s16`.

**Block map.** Each plane is cut into 4x4 blocks. The decoder keeps one
`(dc, type)` byte pair per block, plus a one-block border initialised to
`(0x7F, 0xFF)`. The three planes' maps are contiguous in the work buffer
(`ctx+0x6CD8`).

**I frames (`Hvqm4_DecodeIFrame`).** Header: `u8 dc_shift, u8 basis_shift,
u16 0, u16 nest_x, u16 nest_y`, then 16 `u32` stream offsets relative to
header + 0x48. Each stream is a `u32` size followed by data.

| Slot | Stream | Tree built from it |
|---|---|---|
| 0x08 | luma block types | types (unsigned, shift 0) |
| 0x0C | luma type zero-runs | runs (unsigned, shift 0); shared by every run reader |
| 0x10 / 0x14 | chroma types / zero-runs | (shared trees) |
| 0x18, 0x24, 0x30 | DC, planes 0/1/2 | DC (signed, shift `dc_shift`), from plane 0 |
| 0x1C, 0x28, 0x34 | basis coefficients, planes 0/1/2 | basis (unsigned, shift 2), from plane 0 |
| 0x20, 0x2C, 0x38 | byte streams, planes 0/1/2 | none: raw 4x4 blocks and 16-bit basis descriptors |
| 0x3C, 0x40, 0x44 | DC zero-runs, planes 0/1/2 | (run tree) |

1. Types (`Hvqm4_ReadBlockTypes`): one code per luma block, raster order. Code 0
   is followed by a zero-run count of further type-0 blocks. Each chroma
   code covers both chroma planes (low nibble Cb, high nibble Cr).
2. DC (`Hvqm4_ReadBlockDCs`): one delta per block. Codes at or beyond
   `0x7F << dc_shift` / `-0x80 << dc_shift` are escapes and continue the
   sum. A zero sum is followed by a zero-run. The prediction starts each
   row from the block above. After each block it becomes
   `(dc + dc_above_right + 1) >> 1`. Values wrap to 8 bits.
3. Nest (`Hvqm4_BuildNest`): a 70x38 table (38x70 for portrait video) of
   `dc >> 4` taken from the luma DC map at `(nest_x, nest_y)`. It is
   mirrored, then zero-padded, when the picture is smaller. Rows are read
   with the bordered stride and can run past the luma map into the chroma
   maps, exactly as in the game.
4. Render (`Hvqm4_DrawIntraPlane` / `Hvqm4_DrawIntraBlock`), per block type:
   - **0:** smooth DC block (`Hvqm4_DrawSmoothDCBlock`). A fixed 4x4 interpolation
     from the block's DC and its four neighbours' DCs. A neighbour whose
     type has any bit of `0x77` set counts as the block's own DC.
   - **8:** flat fill with the DC.
   - **6:** raw 4x4 block from the plane's byte stream.
   - **n (other):** n basis vectors (`Hvqm4_DrawBasisBlock` / `Hvqm4_SumBasisVectors`). Each
     vector reads a 16-bit descriptor `v` from the byte stream:
     - Landscape: `x = v & 63`, `y = (v >> 6) & 31`, x step
       `1 << ((v >> 11) & 1)`, y step `nest_w << ((v >> 12) & 1)`.
     - Bit 15 is the sign; `(v >> 13) & 3` is added to the coefficient.
     - The 4x4 nest samples (and their min/max) are fetched.
     - A basis code is added to a running per-block sum.
     - `coef = ±(sum + ((v >> 13) & 3)) * scale[max - min]`, where
       `scale[d] = (0x1000 / (16 d)) << 4` (`Hvqm4_DivTables`).
     - The weighted vectors are summed, their mean is replaced by the DC,
       and the result becomes `clip((acc + (dc << basis_shift) - mean) >> basis_shift)`.

**P / B frames (`Hvqm4_DecodeBFrame`).** Header: `u8 dc_shift, u8 basis_shift`,
then the MV bit counts `x_fwd, y_fwd, x_bwd, y_bwd`, then 17 `u32` offsets
relative to header + 0x4C. Slots 0x08-0x38 are the same as for I frames
(there are no DC zero-run streams). The extra slots are:

| Slot | Stream |
|---|---|
| 0x3C / 0x40 | motion vector x / y (tree from 0x3C: signed, shift 0) |
| 0x44 | macroblock mode changes (tree: unsigned, shift 0; shared with 0x48) |
| 0x48 | "no residual" flag changes |

1. Macroblock pass (`Hvqm4_ReadMacroblockModes`), 8x8 luma macroblocks in raster order:
   - Two run-length state machines, each with an escape-summed run
     (codes of 0xFF continue).
   - The mode has three states: intra, forward, backward. A mode-change
     bit moves it by +1 (bit 0) or +2 (bit 1), modulo 3 (`lbl_80217610`).
   - Intra macroblocks read a DC for each of their blocks (4 luma, 1 per
     chroma plane), using a running predictor that restarts at 0x7F after
     every inter macroblock.
   - Block types are then read as in I frames (`Hvqm4_ReadMbBlockTypes`) and tagged
     with `mode << 5 | no_residual << 4`. Macroblocks with no residual
     read no types at all.
2. Render (`Hvqm4_DrawInterFrame`), per macroblock:
   - **Intra:** each block is rendered as in I frames (`Hvqm4_DrawIntraMacroblock`),
     except that type 8 is not special.
   - **Inter:** a motion vector delta is read per component. It is a tree
     code shifted left by that component's bit count, plus that many raw
     low bits.
     - Deltas add to a running vector that resets whenever the reference
       changes. The vector wraps to `±(1 << (bits + 5))`, in half-pel
       luma units.
     - Chroma uses the same vector halved, but takes its half-pel case
       from the luma vector's low bits.
     - The four 4x4 copies are: plain, vertical average, horizontal
       average, and 2x2 average, each rounded.
   - **No residual:** the macroblock is predicted only (`Hvqm4_PredictMacroblock`).
   - **With residual** (`Hvqm4_DrawResidualMacroblock`): per block, type 0 = predicted
     only, 6 = raw, n = `Hvqm4_DrawInterBasisBlock`.
     - The prediction's mean is removed.
     - Two escape-summed DC codes give the new mean and a gain for the
       prediction's own shape (`0x1000 / (max - min)`, `lbl_804CD348`).
     - n - 1 basis vectors are added. Their samples are `pixel >> 4` from
       a 64x32 window of the luma reference at the motion-compensated
       position minus (32, 16) (`Hvqm4_SampleRefWindow`).
     - The result is added to the prediction and clipped.

The player (`AudioFileStream_DecodeVideoFrame`) passes the previous output as the P reference,
and the two newest I/P outputs as the B references.

## Data embedded in main.dol

Two resources are linked straight into `main.dol`'s `.data` section. Each is
one object in `config/GLME01/symbols.txt`, marked `noreloc` so decomp-toolkit
does not read pointers out of its bytes. (Before this, random words inside
them had produced about 160 fake labels across `.data` and `.bss`.)

| Object | Address | Size | Contents |
|---|---|---|---|
| `StaticDataArc` | `0x8021E000` | `0xDD380` | RARC archive with one folder, `staticdata_usa` (below) |
| `StaticDataArc_Padding` | `0x802FB380` | `0x3C80` | zeros up to `0x802FF000` |
| `SystemFontData` | `0x80306560` | `0x2D780` | `FONTbfn1` resource font; `SystemFont_Init` (`8003EB44`) builds the boot font from it |

`SceneBoot_Init` (`8000E824`) mounts `StaticDataArc` with `JKRMemArchive_Ctor`
(`801D3E14`) and loads `/nintendo.szp` from it. `SceneBoot_LoadJob`
(`8000E7A4`) reads the rest through the path list at `0x802FF024`. Because
these files live in RAM from boot, the title, pause and list screens never
wait on the disc.

| File | Stored | Unpacked | Contents |
|---|---|---|---|
| `nintendo.szp` | 13,248 | 614,432 | Yay0 BTI texture, 640x480 RGB565: the full-screen Nintendo logo shown at boot |
| `ninlogo.pcm` | 127,680 | | raw big-endian 16-bit mono PCM (sample rate not yet traced) |
| `res_titl.szp` | 171,968 | 366,208 | Yay0 RARC `tim_title`: title logo, background, "Press Start" |
| `gameboy.szp` | 90,848 | 135,104 | Yay0 RARC: Game Boy Horror model; differs from both disc copies (`model/`, `Ajioka/ADemo/`) |
| `guidemap.szp` | 264,640 | 477,696 | Yay0 RARC: the map screen |
| `res_paus.szp` | 122,528 | 289,440 | Yay0 RARC `pause_new`: pause menu |
| `res_list.szp` | 114,784 | 218,720 | Yay0 RARC `list`: ghost and treasure lists |

`tools/extract_assets.py` finds RARC archives in `sys/main.dol` (next to the
disc's `files/` folder) and extracts them under `main.dol/`.

## Textures and models

| Format | Files | Status | Tool | Notes |
|---|---|---|---|---|
| BTI (`.bti`) | 1342 | **Done** | `bti.py info/png`, `gxtexture.py` | All GX formats: I4, I8, IA4, IA8, RGB565, RGB5A3, RGBA8, C4, C8, C14X2, CMPR. Checked visually. |
| J3D model (`.bmd`, `J3D2bmd2/3`) | 110 | **Done** | `j3d.py info/obj/textures/render` (animations: `--anim`) | All 110 parse; OBJ+MTL+PNG export. See `docs/format_j3d.md`. |
| J3D animations (`.bck`, `.btk`, `.bpk`, `.brk`) | 139 | **Done** | `j3d.py anim-info`, `render/obj --anim A --frame N [--wrap]`; `j3d_anim.py` | All 139 parse (88 distinct); joint, texture-matrix, colour and TEV-register tracks. See `docs/format_j3d_anim.md`. |
| LM model (`.mdl`, magic `04 B4`) | 718 | Done | `tools/formats/mdl.py` (`info`/`obj`/`render`) | Game-specific model format; all 718 parse, textures decode. Skeletal `.key` animations pose it (`mdl.py anims`, `--anim/--frame`); `/txp`, `/sls`+`/slk`, `/clk` in `docs/format_lm_anim.md`. See `docs/format_mdl.md`. |
| Room model (`.bin`, starts `02 "room"`) | 630 | **Done** | `room.py info/obj/render/scan` | All 630 parse; loader `RoomBin_Load` (`8001D3F4`). See `docs/format_room.md`. Game-specific scene-graph format. |
| Texture pattern (`.txp`) | 143 | **Done** | `txp.py info/dump/stats` | Per-frame sampler swaps (eye blinks, mouths). All 143 parse. See `docs/format_lm_anim.md`. |
| Vertex morph (`.sls` + `.slk`) | 70 pairs | **Done** | `sls.py info/dump/stats` | Facial blend shapes: weighted absolute vertex positions per group. See `docs/format_lm_anim.md`. |
| Material colour animation (`.clk`) | 18 | **Done** | `lmanim.py info/dump/plot` | RGBA Hermite tracks per material. See `docs/format_lm_anim.md`. |
| Collision (`.mp`, `col.mp`) | 14 | **Done** | `mp.py info/obj/floor/check` | Triangles with edge normals, group masks and a search grid. All 14 parse and every stored vector checks out. See `docs/format_mp.md`. |

## Game data

| Format | Files | Status | Tool | Notes |
|---|---|---|---|---|
| JMP tables (`map*/jmp/*`, `map*/path/*`) | ~640 | **Done** (field names partial) | `jmp.py dump/names` | Name hash `h = (((h << 8) + byte) mod 2^32) mod 33554393`, as `Jmp_HashName` (`800BCD5C`) computes it. 209 of 226 field hashes named. |
| Skeletal animation (`.key`) | 2015 | **Done** | `mdl.py anims`, `render/obj --anim NAME --frame N` | All 2015 parse; cubic Hermite keys per joint channel. See `docs/format_mdl_anim.md`. |
| Room object animation (`.anm`) | 165 | **Done** | `lmanim.py info/dump/plot/stats` | Furniture, drawers and doors; per-node SRT Hermite tracks matching the room `.bin` nodes. See `docs/format_lm_anim.md`. |
| Timing curves (`.tmb`) | 335 | **Done** | `lmanim.py info/dump/plot` | Named curves (footsteps, breathing, effects) looked up beside character motions. See `docs/format_lm_anim.md`. |
| Animation sounds (`.bas`) | 785 | **Done** | `bas.py info/tsv/check` | Which sound an animation plays at which frame, with pitch, volume and conditions. See `docs/format_bas.md`. |
| Parameters (`.prm`) | 378 | **Done** | `prm.py`, `prm.py --check DIR`, `prm.py --table DIR NAME...` | Count, then hash, name, size and value per entry, as `Param_ParseEntries` (`800BA5F0`) reads them. All 7,660 entries parse and every stored hash matches its name. The file does not store value types. |
| Particle effect (`.pcr`) | 534 | **Done** | `pcr.py info/dump/json/build/check` | One emitter: start, movement, size and colours. Rebuilds byte for byte. See `docs/format_pcr.md`. |
| Cutscene (`.scd`, `.sco`, `.cmn`, `.pth`, `.lig`) | 383 | **Done** | `scene.py info/json/csv/check` | Cameras, lights, fog and character paths as Hermite curves. See `docs/format_scene.md`. |
| Event scripts (`Event/eventNN.szp`: `text/*.txt` + `message/*.csv`) | 99 | **Done** | `event_script.py list/stats/check` | Tag language run by `EvtScr_Interpret` (`8006385C`); 131 tags. See `docs/event_scripts.md`. |
| Other text (`.txt`, `.csv`) | rest of the 188 | Plain text | | Shift-JIS / ASCII. |
| Screen layout (`.blo`, `SCRN`) | 28 | **Done** | `blo.py info/tree/json/check` | Pictures, windows and texts of a screen. Four more are in `main.dol`. See `docs/format_blo.md`. |
| Font (`.bfn`, `FONT`) | 1 | **Done** | `bfn.py info/png/text/check` | Glyph sheets, widths and character maps; the font in use is in `main.dol`. See `docs/format_bfn.md`. |
| Ghost glow (`.geb`), cutscene colours (`.clr`), gallery places (`.pos`), old collision (`.col`) | 62 | **Done** | `misc.py info/json/sample/obj/check` | See `docs/format_misc.md`. |
| Disc banner (`opening.bnr`) | 1 | **Done** | `bnr.py info/png` | Picture and texts for the console menu. See `docs/format_coverage.md`, which also lists what is still open in every format. |
| Texture (`.tim`) | 10 | **Done** | `bti.py` | A BTI whose image offset is 0. |

### JMP field names

`tools/formats/jmp_names.txt` holds every known name. A name is only
added with evidence:

1. it appears verbatim as a string in `main.dol`, or
2. it is 3 bytes or shorter (the hash is then the raw value, so the
   inversion is unique), or
3. other evidence, such as code in main.dol reading that field.

Dictionary attacks on longer names give many chance collisions (the
modulus is only ~2^25), so matches from them are **not** accepted.
Structural hints are recorded without guessing names. For example, room
fields `0x040B0C9 / 0x040B0BE / 0x040B0B9` differ by `'r'-'g'` and
`'g'-'b'`, so they are an `...r / ...g / ...b` colour triple (since
confirmed as `LightColorR/G/B`, below).

The field lookup is `Jmp_HashName` (`800BCD5C`). It hashes the requested name and scans
the table's field list. Each step runs in 32-bit registers: the shifted
value wraps at 2^32 before the modulo, and bytes are sign-extended. An
earlier version of `jmp_hash` skipped the wrap, which gave wrong hashes for
most names longer than four characters. With the exact arithmetic, every
NUL-delimited string in `main.dol`'s data sections was hashed against all
226 field hashes on the disc: 121 match, none ambiguously, and 88 of them
were new names (for example `EventNo`, `CodeName`, `appear_flag`,
`next_room`).

76 more names followed later, which leaves 17 fields unnamed:

- 7 are strings in `main.dol` that follow bytes which look like text, so the
  first search missed where they start (`init_room`, `accel`, `parent`, ...).
- 68 belong to families whose other members are known: `item0` to `item59`,
  `scale_y/z`, `pnt1_x/y/z` and `pnt2_x/y/z`. All members match.
- `num_pnt` was a guess confirmed by the data: it equals the number of rows of
  the path table that the row names in 178 of 179 rails.

`eventinfo` (read by `EventInfo_Load` (`8002DA34`)) is now named except for two fields
that the code never asks for by name (`scale_y` and `scale_z`, see above). `EventNo` is the event archive number
(`/Event/event%02d.szp`, opened by `EventMgr_Update` (`8002B7BC`)), and the event-entry array
at `EventMgr_Events` is written only by `EventMgr_AddEvent` from those records.
