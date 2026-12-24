# Audio banks: `JaiInit.aaf` and the `.aw` wave banks

Decoders:

| Module | Input | Commands |
|---|---|---|
| [`tools/formats/aaf.py`](../tools/formats/aaf.py) | `AudioRes/JaiInit.aaf` | `aaf.py FILE` (summary), `aaf.py FILE --json` (everything) |
| [`tools/formats/aw.py`](../tools/formats/aw.py) | `JaiInit.aaf` + `AudioRes/Banks/` | `aw.py AAF BANKS_DIR OUT_DIR` (one WAV per wave + `waves.json`), `aw.py AAF BANKS_DIR --check` (decode and self-check, writes nothing) |

Everything here comes from the USA disc files and the game code in
`main.dol`. Each field is marked with where it comes from:

- **code**: a function reads or writes it; the address is given so it can be
  checked in `build/GLME01/asm`.
- **data**: seen in the file, confirmed by a test on all the data, but no
  reader was traced.
- **unknown**: stated as such.

All values are big-endian. USA disc totals: 4 wave systems, 4 groups (one
`.aw` file each), 1030 waves, 27,068,211 samples (923.7 s), 6 instrument
banks, 593 instruments, 6 percussion sets with 228 keys.

## How the pieces fit

`JaiInit.aaf` is one file with a command list at the start and a number of
chunks after it. Two kinds of chunk matter here:

- **Wave system** (`WSYS`): a table of waves. It names one or more `.aw` files
  ("groups") and gives, for each wave in a file, its offset, size, sample
  rate, format and loop. It also gives each wave a 16-bit **wave id**.
- **Instrument bank** (`IBNK`): programs 0..239. A program maps a key and a
  velocity to a wave, named by (wave system id, wave id), plus volume, pitch
  and envelopes.

An `.aw` file has no header and no table of its own. It cannot be decoded
without the `.aaf` file.

Run-time path, all **code**:

1. `AudioSys_LoadInitAaf` (`0x8018EA8C`) loads `JaiInit.aaf` (name at
   `0x8038F140`) and walks the command list.
2. `AudioSys_LoadBanks` (`0x8018EDE0`) sets the bank folder to `Banks/`
   (`0x8038F160`, `AudioBank_SetDirectory` `0x801A3940`), registers every wave
   system (`AudioWaveSys_Register` `0x801A25A0`) and every instrument bank
   (`AudioBank_RegisterFromHeader` `0x801A2200`) under its list index, and
   loads group 0 of the wave systems whose list flag is 0.
   If the defer bit is set (`AudioSys_SetDeferWaveLoad` `0x80190DA8`) this
   first pass is done later by `AudioSys_LoadPendingWaveGroups`
   (`0x8018F018`).
3. `AudioSys_Update` (`0x8018F3A0`) later loads group 0 of the wave systems
   whose list flag is 1 (once, when the state byte it tests is 3).
4. `AudioWaveSys_LoadGroup` (`0x801A29A0`) calls the load hook
   (`0x804D7938` = `AudioBank_LoadWaveBank`, `0x801A3980`), which builds
   `Banks/` + group name, asks for the file size and loads the **whole file
   unchanged** into audio RAM. Each wave then gets the address
   `base + offset` (`AudioWaveSys_AssignGroupWaves` `0x801A2780`).
5. A note is started by `AudioSeqTrack_NoteOn` (`0x801A8CA0`): program
   below 228 -> `AudioCh_StartInstNote` (`0x801AAA20`), 228..239 ->
   `AudioCh_StartPercNote` (`0x801AACA0`), 240 and above ->
   `AudioCh_StartOscNote` (`0x801AAEC0`, built-in DSP waveforms, no bank
   data). The first two find the wave and hand its info record and address to
   `AudioDspBlk_SetWaveSource` (`0x801A1860`), which fills the DSP channel
   block. The DSP program (`0x8038F340`, 0x17E0 bytes, not PowerPC code)
   decodes the samples.

## Command list

Read by `AudioSys_LoadInitAaf` through the jump table at `0x8038F034`
(**code**). The list is an array of 32-bit words from offset 0. Offsets are
relative to the file start and are turned into pointers in place.

| Id | Words after the id | Stored at (sound system object) | Meaning |
|---|---|---|---|
| 0 | none | | End of list. |
| 1 | `offset, size, 0` | `+0x100`, `+0xB0` of the object at `+0x00` | Sound table. If the third word is not 0 the form is `offset, size, offset, size, offset, size` (two more tables at `+0x84/+0x34` and `+0x17C/+0x12C`). The disc file uses the short form. Contents not examined. |
| 2 | `{offset, size, flag}` repeated, then `0` | `+0x7C` | Instrument bank list. Only the offset is read. |
| 3 | `{offset, size, flag}` repeated, then `0` | `+0x80` | Wave system list. `flag` 0: loaded in the first pass, 1: in the second pass (`AudioSys_LoadBanks`, `AudioSys_Update`). |
| 4 | `{offset, size}` repeated, then `0` | `+0x84` | Sequence archive index (`BARC`). |
| 5 | `{offset, size}` repeated, then `0` | `+0x88` | Stream file table. |
| 6 | `offset, size, 0` | `+0x8C`, count at `0x804D78B4` | Chunk = `u32 count` + `count` offsets relative to the chunk; the offsets are relocated. Contents not examined. |
| 7 | `offset, size, 0` | `+0x90` | Contents not examined. |
| other | words up to and including a `0` are skipped | | |

Quirk (**code**): for ids 4 and 5 the loop reads the list in 8-byte steps but
addresses the word it relocates in 12-byte steps, so only the first entry is
relocated correctly. The disc file has one entry in each list.

The disc file's list (**data**): id 1 (0xE0, 0x5500), id 2 with 6 banks, id 3
with 4 wave systems, id 4 (0x32240), id 5 (0x32D80), id 6 (0x32E00), id 7
(0x32E40), id 0. The chunks named by the list cover the file from 0xE0 to
its end (0x3B900) with no gap and no overlap.

| List | Index | Offset | Size | Flag | Chunk id |
|---|---|---|---|---|---|
| banks | 0 | 0x055E0 | 0x6060 | 0 | 0 |
| banks | 1 | 0x0B640 | 0x3520 | 0 | 1 |
| banks | 2 | 0x11B20 | 0x4EE0 | 0 | 6 |
| banks | 3 | 0x0EB60 | 0x0580 | 0 | 8 |
| banks | 4 | 0x0F0E0 | 0x2A40 | 0 | 5 |
| banks | 5 | 0x32F80 | 0x8980 | 0 | 4 |
| wave systems | 0 | 0x16A00 | 0x3400 | 1 | 0 |
| wave systems | 1 | 0x32000 | 0x0240 | 0 | 8 |
| wave systems | 2 | 0x19E00 | 0xED60 | 1 | 1 |
| wave systems | 3 | 0x28B60 | 0x94A0 | 1 | 2 |

**Ids and indexes (code).** A chunk has a list index (its position) and an id
(the word at 0x08 of the chunk). `AudioWaveSys_SetIdMapping` (`0x801A2D80`)
and `AudioBank_SetIdMapping` (`0x801A2DE0`) fill two 256-entry tables
(`0x804584A0`, `0x804586A0`) that map an id below 256 to the index of the
first chunk registered with it. Sequences name banks by id
(`AudioBank_MapId` `0x801A2D60` in `AudioSeqTrack_NoteOn`); instruments name
wave systems by id (below).

## Wave system (`WSYS`)

Parsed by `AudioWaveSys_Parse` (`0x801A2300`). Offsets inside the chunk are
relative to the chunk start and relocated by `AudioWaveSys_RelocPtr`
(`0x801A22C0`).

### Header

| Offset | Type | Field | Evidence |
|---|---|---|---|
| 0x00 | char[4] | `WSYS` | data; not tested by the code |
| 0x04 | u32 | size of the chunk without its end padding | data: the list size minus 0x10 in all four; the `WBCT` block ends there |
| 0x08 | u32 | wave system id | code: `AudioWaveSys_Register` passes it to `AudioWaveSys_SetIdMapping` |
| 0x0C | u32 | 0 | unknown; 0 in all four |
| 0x10 | u32 | offset of `WINF` | code: `AudioWaveSys_Parse` relocates it and checks the tag |
| 0x14 | u32 | offset of `WBCT` | code: same |

### `WINF`: groups

| Offset | Type | Field | Evidence |
|---|---|---|---|
| 0x00 | char[4] | `WINF` | code: tag test at `0x801A2340` |
| 0x04 | u32 | group count | code: loop bound at `0x801A23E0` |
| 0x08 | u32[] | offset of each group | code |

Group record (one `.aw` file):

| Offset | Type | Field | Evidence |
|---|---|---|---|
| 0x00 | char[] | file name, zero terminated | code: `AudioWaveSys_LoadGroup` passes the record to the load hook, and `AudioBank_LoadWaveBank` appends it to `Banks/` with `strcat` |
| 0x40 | 0x2C bytes | zero in the file; memory block of the loaded file | code: `AudioMemBlock_InitWithId` (`0x801A4740`) on `+0x40`; `+0x48` is the audio RAM address |
| 0x6C | u32 | zero in the file; load state | code: `AudioWaveSys_LoadGroup` clears it and gives its address to the loader |
| 0x70 | u32 | wave count | code: loop bound at `0x801A23CC` |
| 0x74 | u32[] | offset of each wave info | code |

Wave info, 0x2C bytes:

| Offset | Type | Field | Evidence |
|---|---|---|---|
| 0x00 | u8 | 0 | unknown; 0 in all 1030 waves |
| 0x01 | u8 | format | code: `AudioDspBlk_SetWaveSource` indexes two 8-byte tables with it (see "Sample formats") |
| 0x02 | u8 | root key | code: `AudioCh_StartInstNote` uses pitch table entry `key + 60 - root key` (`0x801AAACC`); entry 60 of the table at `0x80391020` is 1.0 |
| 0x03 | u8 | 0 | unknown; 0 in all waves |
| 0x04 | f32 | sample rate in Hz | code: divided by the output rate 32028.5 (`0x804D7900`) to get the pitch ratio (`0x801AAB2C`) |
| 0x08 | u32 | offset of the data in the `.aw` file | code: `AudioWaveSys_AssignGroupWaves` adds it to the file's audio RAM address |
| 0x0C | u32 | size of the data in bytes | code: same function rounds it up to 32 for the memory block. data: always a multiple of 9 |
| 0x10 | u32 | loop flag, 0 or 0xFFFFFFFF | code: `AudioDspBlk_SetWaveSource` stores the low 16 bits in the DSP block (0x102) and tests them |
| 0x14 | u32 | loop start, sample index | code: copied to DSP block 0x110 when looped |
| 0x18 | u32 | loop end, sample index | code: copied to DSP block 0x114 when looped; otherwise 0x114 gets the sample count |
| 0x1C | u32 | sample count | code: copied to DSP block 0x11C. data: always in the last frame (`frames*16 - 15 .. frames*16`) |
| 0x20 | s16 | loop history 1 | code: copied to DSP block 0x104 when looped. data: the decoded sample just before the frame that holds the loop start |
| 0x22 | s16 | loop history 2 | code: DSP block 0x106. data: the sample before that one |
| 0x24 | u32 | 0 in the file; pointer to the group's load state | code: written by `AudioWaveSys_LoadGroup`, read by `AudioWaveSys_GetLoadedWave` (`0x801A2CC0`) |
| 0x28 | u16, u16 | 14, 14 in all waves | unknown; no load from 0x28/0x2A through a wave info pointer in `0x8019F660..0x801AC000` |

Unlooped waves (**data**): loop start is 0 and loop end equals the sample
count in all 833. Their history words are leftovers: in 770 of them they
repeat the previous record's values, in 32 they are 0. The code does not read
them when the flag is 0.

### `WBCT`: scenes

A scene lists the wave ids of one group. Scene `g` belongs to group `g`
(**code**: `AudioWaveSys_LoadGroup` uses the same index for both).

| Offset | Type | Field | Evidence |
|---|---|---|---|
| 0x00 | char[4] | `WBCT` | code: tag test at `0x801A2358` |
| 0x04 | u32 | 0xFFFFFFFF in the file; index of the loaded scene | code: set to 0 by `AudioWaveSys_Register`, to the group index by `AudioWaveSys_LoadGroup`, read by `AudioWaveSys_GetLoadedWave` |
| 0x08 | u32 | scene count | code |
| 0x0C | u32[] | offset of each `SCNE` | code |

`SCNE`:

| Offset | Type | Field | Evidence |
|---|---|---|---|
| 0x00 | char[4] | `SCNE` | data; not tested by the code |
| 0x04 | u32 | link flag | code: `AudioWaveSys_LoadGroup` `0x801A2AA0`: 0 = `C-EX` entries continue the group's own wave list, not 0 = they are linked to waves of other scenes (`AudioWaveSys_LinkSharedWaves` `0x801A2820`). 0 in all four |
| 0x08 | u32 | dependency count | code: `0x801A2ACC`. 0 in all four |
| 0x0C | u32 | offset of `C-DF` | code: tag tested in `AudioWaveSys_Parse` |
| 0x10 | u32 | offset of `C-EX` | code |
| 0x14 | u32 | offset of `C-ST` | code: only relocated and initialised; not used after that |
| 0x18 | u32[] | group indexes to load with this one | code: `0x801A2AE4` |

`C-DF`, `C-EX`, `C-ST`: tag, `u32 count` at 0x04, `u32` entry offsets from
0x08. All `C-EX` and `C-ST` lists on the disc are empty. Entry, 0x38 bytes:

| Offset | Type | Field | Evidence |
|---|---|---|---|
| 0x00 | u16 | scene index of the wave's owner | code: only read for linked `C-EX` entries (`0x801A2850`). 0 in all entries |
| 0x02 | u16 | wave id | code: `AudioWaveSys_FindWaveInList` (`0x801A2B40`) compares the low 16 bits |
| 0x04 | 0x2C bytes | zero in the file; memory block of the wave | code: `AudioMemBlock_InitWithId`; `+0x0C` is the wave's audio RAM address |
| 0x30 | u32 | zero | code: cleared in `AudioWaveSys_LinkSharedWaves` |
| 0x34 | u32 | 0xFFFFFFFF in the file; pointer to the wave info | code: `AudioWaveSys_AssignGroupWaves`: entry `i` of the scene gets wave info `i` of the group |

So the wave id of the `i`-th wave info of a group is the id in the `i`-th
`C-DF` entry of the scene with the group's index. On the disc the ids of
every group are 0..n-1, each used once, but not in file order.

### Wave lookup

`AudioWaveSys_GetForWave` (`0x801A2680`) takes the 32-bit wave reference of
an instrument region and the bank's list index. High 16 bits 0xFFFF: the wave
system with the bank's own index. Otherwise the high 16 bits are a wave
system id, mapped to an index. `AudioWaveSys_FindLoadedWave` (`0x801A2BA0`)
then searches the loaded scene's `C-DF`, its `C-EX`, and its dependencies for
the low 16 bits.

## Sample formats

`AudioDspBlk_SetWaveSource` (`0x801A1860`) translates the format byte with
two tables in `.sdata` (**code**):

| Format | Table `0x804D7920` -> DSP block 0x64 | Table `0x804D7928` -> DSP block 0x100 | Reading |
|---|---|---|---|
| 0 | 16 | 9 | 16 samples in a 9-byte frame: 4-bit ADPCM. **Confirmed on the data.** |
| 1 | 16 | 5 | 16 samples in a 5-byte frame: 2-bit ADPCM. Inferred from the numbers only. |
| 2 | 1 | 8 | 8-bit PCM. Inferred from the numbers only. |
| 3 | 1 | 16 | 16-bit PCM. Inferred from the numbers only. |
| 4..7 | 1, 16, 16, 1 | 1 | The function returns before copying the loop fields when the second value is below 4. |

The second value is also what `AudioDspBlk_SetRawSource` (`0x801A1800`)
writes for the built-in oscillator notes (program - 240), so it is a source
type for the DSP, not only a frame size.

All 1030 waves on the disc are format 0. `aw.py` decodes format 0 and
refuses the others, because there is no data to test a decoder on.

### Format 0: 4-bit ADPCM

Frame = 9 bytes = 16 samples:

    byte 0      high nibble: shift (0..12)   low nibble: coefficient pair (0..15)
    bytes 1..8  sixteen 4-bit codes, high nibble first, signed (-8..7)

    sample = (code << shift) + ((c1 * hist1 + c2 * hist2) >> 11)

`hist1` is the previous sample, `hist2` the one before it, both 0 at the
start of a wave. The 16 `(c1, c2)` pairs:

    (0,0) (2048,0) (0,2048) (1024,1024) (4096,-2048) (3584,-1536) (3072,-1024) (4608,-2560)
    (4200,-2248) (4800,-2300) (5120,-3072) (2048,-2048) (1024,-1024) (-1024,1024) (-1024,0) (-2048,0)

This is the frame of the `.afc` streams (`tools/formats/afc.py`).

What the **code** shows:

- The table of 16 pairs is in `.data` at `0x80390BE0`.
  `AudioDsp_SendChannelTable` (`0x801A1CC0`) passes its address to the DSP
  with command 0x81 (`AudioDsp_SendCmd81` `0x8019EC40`), together with the
  channel block array and the table at `0x80390C20`. The same 16 pairs are
  in the tables of the two CPU-side decoders (`0x8038F080`, the stream
  decoder that `afc.py` documents, and `0x80391B70`, the decoder at
  `0x801AC6E0`).
- Format 0 is "16 samples, 9" in the tables above.
- The file is loaded to audio RAM without any change, so the DSP sees the
  bytes of the `.aw` file.

What only the **data** confirms (the decoding runs on the DSP):

| Test | Result |
|---|---|
| Size is a multiple of 9 | 1030 of 1030 |
| Sample count lies in the last frame | 1030 of 1030 |
| Header high nibble (as shift) | values 0..12 only, in 1,692,130 frames; 13..15 never occur |
| Loop history: decode from the start of the wave up to the frame that holds the loop start; the last two samples must equal the stored words 0x20 and 0x22 | **197 of 197 looped waves, exact** (191 of them with non-zero values; loop starts up to sample 107,712) |
| Values outside 16 bits before truncation | 0 of 27,068,211 samples |
| Roughness = sum of squared sample differences / sum of squared samples, mean over 129 waves (every 8th) | this layout 0.176; shift and coefficient nibbles swapped 1.52 (and 1,140,618 overflows); low code nibble first 1.18 (823,731 overflows); bytes as 8-bit PCM 1.80..1.84; as 16-bit PCM 1.93 |

The loop history test is the strong one: the stored words were computed by
the tool that made the bank, and a decoder with a wrong shift, table, nibble
order or rounding would not reproduce them. With the header nibbles swapped,
or with the low code nibble first, only 6 and 7 of the 197 waves match (the 6
waves whose history is 0, plus one); see `tools/audio_bank_tests/loop_history_variants.py`.

Not determined: whether the DSP clamps or wraps a value outside 16 bits. It
does not matter for these files, because none occurs. `aw.py` clamps.

### Loops

When the loop flag is set, the DSP block gets the loop start (0x110), the
loop end as end position (0x114) and the two history words (0x104, 0x106)
(**code**). For an unlooped wave the end position is the sample count.

**Data**: the history words always match the state at the start of the frame
that holds the loop start, `loop_start & ~15`. For 176 looped waves the loop
start is on a frame boundary. For 21 (all in `LuiSec1_0.aw`) it is not, and
the words still belong to the frame start, not to the loop start itself.
Whether the DSP then resumes at the frame start or skips to the exact sample
is not known. The loop end is on a frame boundary in 175 of 197 waves and
never past the sample count.

## The `.aw` file

No header (**code**: the file is loaded whole and addressed by offset).
**Data**, checked on all four files with `aw.py --check`:

| File | Wave system (index, id) | Waves | Wave bytes | Padding | File size | Samples |
|---|---|---|---|---|---|---|
| `LuiSec0_0.aw` | 0, 0 | 120 | 2,301,822 | 1,602 | 2,303,424 | 4,091,521 |
| `LuiSe2_0.aw` | 1, 8 | 2 | 256,590 | 18 | 256,608 | 456,148 |
| `LuiSec1_0.aw` | 2, 1 | 559 | 6,508,386 | 8,862 | 6,517,248 | 11,567,439 |
| `LuiSec2_0.aw` | 3, 2 | 349 | 6,162,372 | 5,404 | 6,167,776 | 10,953,103 |
| total | | 1030 | 15,229,170 | 15,886 | 15,245,056 | 27,068,211 |

- Waves are stored in wave info order, each at an offset that is a multiple
  of 32. No two waves overlap.
- Wave bytes plus padding equal the file size exactly. Every byte range
  that no wave covers is the 0..31 bytes between the end of a wave and the
  next multiple of 32.
- The padding is **not always zero**: 923 of the 959 padding ranges hold
  other bytes. They are leftovers of the buffer the file was written from.
  Model: one buffer, each wave copied to its start and written out rounded
  up to 32 bytes, so the bytes after a wave are what an earlier, longer wave
  had at the same distance from its start (zero if nothing was there yet).
  This model reproduces all 959 padding ranges byte for byte
  (`tools/audio_bank_tests/padding_model.py`, also `verify_group` in `aw.py`). The padding
  therefore holds no data of its own.
- Sample rates on the disc: 8000, 16000, 22000, 22050, 22100, 24000, 26800,
  32000, 32100, 44100, 44101 and 48000 Hz. The value is a float; the WAV
  header gets it rounded.

## Instrument bank (`IBNK`)

Relocated by `AudioBank_Relocate` (`0x801A1F00`). Offsets are relative to the
start of the `IBNK` chunk; `AudioBank_RelocPtr` (`0x801A1EC0`) leaves 0 as 0.

| Offset | Type | Field | Evidence |
|---|---|---|---|
| 0x00 | char[4] | `IBNK` | data |
| 0x04 | u32 | chunk size | data: equals the size in the command list |
| 0x08 | u32 | bank id | code: `AudioBank_RegisterFromHeader` passes it to `AudioBank_SetIdMapping` |
| 0x0C | 0x14 bytes | zero | unknown |
| 0x20 | char[4] | `BANK` | code: tag test at `0x801A1F1C` |
| 0x24 | u32[128] | programs 0..127: offset of `INST` | code: first loop of `AudioBank_Relocate`; `AudioBankData_GetInst` (`0x801A2E80`) |
| 0x224 | u32[100] | programs 128..227 | code: second loop relocates a record with a count at 0x08 and offsets from 0x0C. All zero on the disc; record layout unknown |
| 0x3B4 | u32[12] | programs 228..239: offset of a percussion set | code: third loop; `AudioBankData_GetPerc` (`0x801A2EC0`) |

The program number is the low byte of sequence register 6, the bank id its
high byte (`AudioSeqTrack_NoteOn`, `0x801A8DF8`).

### `INST`

| Offset | Type | Field | Evidence |
|---|---|---|---|
| 0x00 | char[4] | `INST` | data; not tested by the code |
| 0x04 | u32 | flags | code: `AudioCh_StartInstNote` `0x801AABB4`: bits 0xC0 select a voice-limit mode (`AudioCh_CheckGroupLimit` `0x801AB820`); when that check fails the note is dropped if bit 0x10 is set and started paused otherwise. 0 in all 593 |
| 0x08 | f32 | volume | code: multiplied with the region volume (`0x801AAB54`) |
| 0x0C | f32 | pitch | code: multiplied into the pitch ratio (`0x801AAB38`) |
| 0x10 | u32[2] | offsets of oscillators | code: `AudioCh_ApplyInstEffects` (`0x801AB160`), `AudioOsc_Step` (`0x801A3200`) |
| 0x18 | u32[2] | offsets of random effects | code: `AudioInst_CalcRandomValue` (`0x801A31A0`). None on the disc |
| 0x20 | u32[2] | offsets of sense effects | code: `AudioInst_CalcSenseValue` (`0x801A3080`). None on the disc |
| 0x28 | u32 | key region count | code: `AudioInst_FindKeyRegion` (`0x801A2F00`) |
| 0x2C | u32[] | offsets of key regions | code |

Key region: `u8` highest key at 0x00 (the first region with `key <= highest`
is used), `u32` velocity region count at 0x04, offsets from 0x08
(**code**: `AudioInst_FindVelRegion` `0x801A2F60`).

Velocity region, 0x10 bytes (**code**: `AudioCh_StartInstNote`):

| Offset | Type | Field |
|---|---|---|
| 0x00 | u8 | highest velocity (first region with `velocity <= highest`) |
| 0x04 | u16 | wave system id, or 0xFFFF for "the wave system with the bank's index" |
| 0x06 | u16 | wave id |
| 0x08 | f32 | volume |
| 0x0C | f32 | pitch |

Playback pitch ratio (**code**, `0x801AAACC..0x801AAB50`):

    ratio = wave.sample_rate / 32028.5 * region.pitch * inst.pitch * table[key + 60 - wave.root_key]

with the index clamped to 0..127 and `table` (`0x80391020`) holding semitone
steps around `table[60] = 1.0`.

Oscillator, 0x18 bytes (**code**: `AudioOsc_Step`, `AudioCh_ApplyOscOutput`
`0x801A0420`):

| Offset | Type | Field |
|---|---|---|
| 0x00 | u8 | target: 0 volume, 1 pitch, 2..4 three other channel values (channel +0xCC, +0xD8, +0xE4) |
| 0x04 | f32 | rate (time step per tick) |
| 0x08 | u32 | offset of the attack table |
| 0x0C | u32 | offset of the release table |
| 0x10 | f32 | scale |
| 0x14 | f32 | offset added after scaling |

Envelope table: rows of three `s16` `{mode, time, value}`. Mode 13 jumps to
row `value`, 14 holds the current value, 15 ends; any other mode is the curve
type of the segment (0 linear, 1 squared, 2 square root) towards
`value / 32768` over `time` units (the code scales `time` by output rate /
80 / 600). On the disc the most common attack table is
`{0,0,32767} {0,300,32767} {14,0,0}` and the most common release table
`{0,10,0} {15,0,0}`.

Random effect: `u8` target at 0x00, `f32` base at 0x04, `f32` range at 0x08;
value = random(0..1) * range + base. Sense effect: `u8` target, `u8` source
(1 = velocity, 2 = key; `AudioSeq_GetNoteKeyOrVel` `0x801AB000`), `u8` centre,
`f32` low, `f32` high; the value is interpolated between low, 1.0 and high
around the centre. Targets (`AudioCh_ApplyEffectValue` `0x801AB0E0`): 0
multiplies the volume, 1 the pitch, 2..4 set the same three channel values
as the oscillator targets. Neither record occurs on the disc, so these two
layouts rest on the code alone.

### Percussion set (`PER2`)

**Code**: `AudioCh_StartPercNote`, `AudioPerc_FindVelRegion` (`0x801A3000`),
third loop of `AudioBank_Relocate`.

| Offset | Type | Field |
|---|---|---|
| 0x00 | char[4] | `PER2`. Tested at `0x801AADFC`: any other tag uses pan 0.5 and release 1000 instead of the two tables below |
| 0x04 | 0x84 bytes | zero on the disc; unknown |
| 0x88 | u32[128] | offset of the key entry for each key, 0 = no sound |
| 0x288 | s8[128] | pan per key; pan = value / 127 (64 is the usual value) |
| 0x308 | u16[128] | release per key (10 for every key on the disc) |

Key entry: `f32` volume at 0x00, `f32` pitch at 0x04, two random effect
offsets at 0x08, `u32` velocity region count at 0x10, offsets from 0x14. The
velocity regions are the 0x10-byte records described above. Percussion does
not use the root key or the pitch table.

### Banks on the disc

| Index | Id | Instruments | Percussion sets (keys) | Wave references | Wave system ids used |
|---|---|---|---|---|---|
| 0 | 0 | 120 | 3 (96, 15, 56) | 292 | 0, 1 |
| 1 | 1 | 128 | 0 | 128 | 2 |
| 2 | 6 | 121 | 0 | 155 | 2 |
| 3 | 8 | 2 | 0 | 2 | 8 |
| 4 | 5 | 101 | 0 | 101 | 2 |
| 5 | 4 | 121 | 3 (49, 6, 6) | 524 | 1 |

No region uses 0xFFFF. Every instrument has one velocity region per key
region (974 key regions in all); 522 instruments have a single key region.

## Other chunks (data only)

These were not traced in the code; `aaf.py` reads the obvious parts.

- **`BARC`** (id 4): `BARC`, `----`, `u32 0`, `u32 count` (89), `char[16]`
  archive name (`JaiArcS.arc`), then 0x20-byte entries: `char[14]` name,
  `u16`, `u32`, `u32`, `u32 offset`, `u32 size`. The entries cover
  `Seqs/JaiArcS.arc` from 0 to its end (581,280 bytes) with no gap; 7
  entries start inside the range of an earlier one.
- **Stream table** (id 5): `u32 count` (2), 12 zero bytes, then 0x30-byte
  entries: `char[16]` file name and a copy of the first 0x20 bytes of that
  `.afc` file's header (equal for both streams).

## Unused content

| Finding | How it was checked | Status |
|---|---|---|
| No wave is unreferenced: each of the 1030 waves is named by at least one instrument or percussion key. | `aw.referenced_waves`: every velocity region of every bank, wave system resolved as `AudioWaveSys_GetForWave` does; `tools/audio_bank_tests/instrument_refs.py`. No reference points to a missing wave either. | Verified on the data. Not every recording is played, though: 54 programs are never selected, and 57 recordings are never started (docs/unused.md). |
| No `.aw` byte range is unaccounted for. | `aw.coverage`: waves plus padding to 32 equal the file size for all four files, no overlaps. | Verified. |
| The padding between waves holds leftover fragments of earlier waves (923 of 959 ranges are not zero). | Buffer model reproduces all 959 ranges exactly (`tools/audio_bank_tests/padding_model.py`). | Verified; the fragments duplicate data that is also in a wave, so nothing new is hidden there. |
| Samples after the loop end: 193 of the 197 looped waves have samples between loop end and sample count, 2,769,598 samples in all (about 10% of the sample data). 41 waves have more than 0.5 s there, e.g. `LuiSec2_0` wave 91: loop 2608..10400 of 243,799 samples (7.3 s after the loop end), wave 35: loop 0..105,488 of 207,325. | Table values (`tools/audio_bank_tests/loop_tails.py`). The code gives the DSP the loop end as the end position of a looped wave. | The counts are verified. That the DSP never plays past the loop end is an inference from the block fields; the DSP program was not read. The WAV files contain these samples. |
| Up to 15 samples of the last frame lie past the sample count (767 waves). | `frames*16 - sample_count`, 0..15. | Verified; encoder padding. |
| No wave system or bank is left unloaded: all 6 banks are registered at start, and group 0 of all 4 wave systems is loaded (one in the first pass, three in the second). Every wave system has exactly one group. | Code: `AudioSys_LoadBanks`, `AudioSys_Update`; data: list flags and group counts. | Verified in code and data. |
| Unused format features: programs 128..227, `C-EX`/`C-ST` lists, scene links and dependencies, wave formats 1..7, random and sense effects, instrument flags, the 0xFFFF wave system reference. | Counted over all chunks (`tools/audio_bank_tests/instrument_refs.py`, `aaf.py --json`). | Verified absent on the USA disc; the code paths exist. |
| No unparsed record in the chunks: every non-zero byte of the 4 `WSYS` and 6 `IBNK` chunks belongs to a record the parser reaches; the rest is zero alignment padding. The 593 `INST` and 6 `PER2` tags found by a byte search are exactly the ones in the program tables. | `tools/audio_bank_tests/chunk_coverage.py`. | Verified. |
| `JaiInit.aaf` itself: the chunks in the command list cover 0xE0..end exactly. | Sorted offsets and sizes from `aaf.parse_commands`. | Verified. |

## Still unknown

- Wave info bytes 0x00, 0x03 and the two words at 0x28 (always 14, 14).
- `WSYS` 0x0C and `IBNK` 0x0C..0x1F (zero).
- The record type of programs 128..227 and `PER2` bytes 0x04..0x87 (unused
  on the disc).
- Decoders for wave formats 1..3 (no data), and what formats 4..7 are.
- DSP behaviour that the PowerPC code does not show: clamping, and where
  playback resumes for a loop start that is not on a frame boundary.
- The contents of the id 1, id 6 and id 7 chunks, and the remaining `BARC`
  entry fields.
- Answered: which programs and banks the sequences use is listed by
  `tools/audio_seq_tests/program_refs.py` (see `format_audio_seq.md`).
