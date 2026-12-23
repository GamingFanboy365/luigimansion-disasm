# File formats: coverage, and small ones not described elsewhere

Evidence: **code** = read in `main.dol` (USA addresses), **data** = read in the files of
both discs, **inferred** = our conclusion. Not run in an emulator.

## 1. What is decoded

Every file on both discs was opened, and every archive in it. All types have a reader in
`tools/formats`. Counts include archive members and the
archive inside `main.dol`.

| Type | USA files / bytes | Japan files / bytes | Status |
|---|---|---|---|
| `mdl` (loose or inside; plus 101 `.mdl` files that are archives, 7,249,280) | 719 / 95,276,378 | 688 / 83,958,236 | done but for a few flags |
| `key` | 2,016 / 14,709,574 | 1,777 / 12,928,570 | done; header +06 open |
| `bin` (rooms, furniture; plus `gallery.bin`, Yay0, 1,119,133) | 643 / 29,977,728 | 628 / 29,883,680 | done but for a few flags |
| `bti`, `tim` | 1,501 / 17,957,952; 10 / 74,176 | 826 / 14,668,384; 5 / 37,088 | done |
| `aw`, `afc`, `pcm` | 4 / 15,245,056; 2 / 3,333,184; 1 / 127,680 | 4 / 15,431,360; same; same | done |
| `h4m` | 1 / 65,840,864 | none | done |
| `bmd`, `bck`, `btk`, `bpk`, `brk` | 110, 26, 74, 33, 6 / 2,654,400 | 96, 25, 68, 31, 5 / 2,414,432 | done but for material leftovers |
| `sls`, `slk`, `txp`, `tmb`, `pth`, `anm` | 70, 70, 143, 335, 138, 165 / 2,473,652 | 48, 48, 122, 283, 109, 159 / 1,769,712 | done |
| `mp`, `col` | 14 / 1,978,848; 1 / 704 | 14 / 1,978,144; same | trailer of `col.mp`, two blocks of `.col` open |
| tables `jmp/*`, `path/*` | 202 / 716,768; 436 / 96,672 | 202 / 717,472; 436 / 96,736 | done; 6 column names open |
| `prm` | 378 / 184,900 (189 different) | 189 / 92,450 | done |
| `pcr` | 534 / 112,464 | 297 / 62,476 | done but for the magic |
| `scd`, `sco`, `clk`, `clr`, `cmn`, `lig`, `lio`, `pos`, `geb` | 92, 92, 18, 16, 43, 20, 5, 2, 44 / 309,406 | 85, 85, 14, 16, 43, 20, 5, 2, 43 / 294,042 | two `Light_Add` halfwords open |
| `bas` | 785 / 89,776 | 691 / 79,584 | done |
| `blo`, `bfn` | 32 / 130,880; 1 / 16,736 | 19 / 82,592; same | done |
| `txt`, `csv` (scripts, messages) | 99 / 257,511; 89 / 62,714 | 99 / 257,238; 89 / 66,040 | done |
| `aaf`, `JaiArcS.arc` | 1 / 243,968; 1 / 581,280 | 1 / 250,016; 1 / 562,400 | commands 6 and 7: section 2; a few words open |
| `bnr` | 1 / 6,496 | same size | section 4 |
| containers: RARC, Yay0 | 122 loose `.arc`; 485 `.szp` | 104; 476 | done, nothing hidden: section 5 |
| CVS text, `jmpconvert.exe.core` | 90 / 38,539; 1 / 1,678 | 86 / 38,608; same | text |

### Only partly understood

| What | Where | Size of the gap | What is known |
|---|---|---|---|
| Instrument and wave bank words that are always 0 | `JaiInit.aaf` | some words per bank | always 0 on both discs (data) |
| `BARC` entry: u16 at +0E and words +10, +14 | 89 entries | 8 to 10 bytes each | the u16 is FFFF or the number of the sequence whose data the entry shares; the two words are (0, 1) for `LuigiSe.bms` and (2, 3) for all others (data). No reader found |
| material +0x12C (12 halfwords), some TEV stage bytes, joint matrix type, fog | `bmd` | per material | see `format_j3d.md` |
| room material 0x02, 0x0A; node flag 0x20 | `bin` | per material/node | not traced |
| `mdl` layer kind 1, shape flag 0x40 | `mdl` | per shape | not traced |
| `key` header +06 | 2,016 files | 2 bytes each | no reader found |
| `bas` +02 | 785 files | 1 byte | 10, 11, 12; not read |
| `.col` second and third block | 1 file | small | no code reads the file |
| two halfwords given to `Light_Add` | `scd`/`lig` | 4 bytes per light | not traced |
| columns 0x03D3614 (map 8), 0x1A6D92F, 0x179E1CF, 0x1B9B074 (map 8 `polygoninfo`), 0x0D9B7C6, 0x0809B31 (paths) | tables | 6 names | nothing asks for them, so only the hash is left |

## 2. `JaiInit.aaf`: init commands 6 and 7

Fills the gap named in format_audio_bank.md and format_audio_seq.md section 3. The bytes
are the same on both discs.

### Command 6: voices per sound group (code, data)

At 0x32E00 (Japan 0x345A0), 0x40 bytes: `u32 count` (3), then `count` offsets relative to the
chunk (0x10, 0x1A, 0x24). `AudioSys_LoadInitAaf` (`8018EA8C`) turns them into pointers
and puts the list at sound core +0x8C, the count at `804D78B4`. `AudioSys_LoadSoundInfo`
copies the pointer to +0x04 of the sound system. If a file has no such chunk, every entry
points to `AudioSys_Table6DefaultEntry` (`8038F20C`), pairs of 4 and 2.

An entry holds two bytes for each sound-effect group (group = bits 12-15 of the sound number):

| Entry | group 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| 0 | 4, 4 | 6, 3 | 2, 1 | 4, 4 | 6, 4 |
| 1, 2 | 4, 4 | 6, 2 | 2, 1 | 4, 4 | 6, 4 |

- First byte: how many sounds of the group are given a voice at a time
  (`AudioSys_AllocateSeVoices`, `AudioSys_UpdateSeTracks`).
- Second byte: the limit used in `AudioSys_StartSeSound` while it counts the sounds of the group that
  come from the same place in memory, so from one speaker (inferred: one character).

The entry is picked by the scene number at sound object +0x3D, set by
`AudioSys_ResetForScene`. Its only caller, `Sound_ResetForScene`, is called twice and always
with 0. Entries 1 and 2 are never used.

### Command 7: echo buses (code, data)

At 0x32E40 (Japan 0x345E0), 0x140 bytes:

```
0x00 u32     number of presets (2)
0x04 u32[4]  buffer length of each of the 4 buses, in units of 0x140 bytes (32, 32, 32, 80)
0x14 u32[n]  offset of each preset (0x24, 0xA4)
0x1C u32[2]  4, 4; not read
preset: 4 records of 0x20 bytes, one per bus
  +00 u8     on/off
  +02 u16    target 1, index into AudioDspAux_BusOffsets (80391220)
  +04 s16    level 1
  +06 u16    target 2, same table
  +08 s16    level 2
  +0C u32    delay length in units of 0xA0 bytes
  +10 s16[8] filter
```

`AudioSys_LoadSoundInfo` allocates the four buffers; `AudioDspAux_Setup` (`801A1D80`) fills the blocks
from the record.

| Bus | Targets and levels | Delay | Filter word 6 |
|---|---|---|---|
| 0 | 0 at 0x2000, 1 at 0 | 32 | 0x3FFF |
| 1 | 0 at 0, 1 at 0x2000 | 32 | 0x3FFF |
| 2 | 0x0A and 7 at 0x4000 | 24 | 0x4FFF (preset 1: 0x3FFF) |
| 3 | 0x0A and 7 at 0x4000 | 40 (preset 1: 64) | 0x3FFF (preset 1: 0x4FFF) |

`AudioSys_AuxBusPreset` (`804D92E8`) picks the preset. It gets the same scene number, so
preset 1 is never used. If a unit of 0xA0 bytes is 80 samples at 32 kHz, the delays are 80, 60, 100 and
160 ms; the sample rate of the buses was not checked.

## 3. Map tables

- **How a path is found.** `Mission_GetPathResource` -> `MissionMode_GetResource`. See findings.md.
- **Movement along a path** is in straight lines (`ToolData_InterpolatePnt0Path`). `pnt1_*` and `pnt2_*` are
  curve handles of the editor.
- **Bytes after the end of a string are leftovers.** Text fields have a fixed size. After the closing 0
  the export tool left whatever its memory held: 1,355 of 10,091 text cells on the USA
  disc have such bytes. They are PC memory addresses, pieces of other cells ("null") and parts of
  source names such as `...y:\Game\MapTool\work\map2\colmap02_t...`, `...ool.EnemyInfo` and
  `coltest_tool.c...`. So the tables were exported from a file per floor
  (`colmapb1`, `colmap02`, `colmap03`, `colmap04`, and one for the blackout, `...iden_tool`) with a sheet per table.
  The bytes explain why six tables of map 2 differ between the discs although all their values are the same. A
  tool that compares tables should compare cells, not bytes.
- **Column names found by hashing.** Tried words and word pairs against the open hashes
  (0.01 chance hits expected for single words, 0.3 for pairs).

| Hash | Name | Why |
|---|---|---|
| 0x070EB50, 0x0207508 | `child`, `brother` | sure: with `parent` they form the tree in map 8's `groupinfo` |
| 0x0A0ABA9 | `HealValue` | sure: 10, 20, 50 for the three hearts |
| 0x0F2A861 | `closed` (`railinfo`) | likely |
| 0x0F0A222, 0x19AF888, 0x077431F | `event_arg`, `event_id`, `group` | likely |
| 0x0093BB2, 0x0402C96, 0x0DDC23A, 0x061DCB2 | `key_arg`, `is_reset`, `cam_id`, `PntArg` | possible only; the columns are empty |

- **Columns read for some tables only:** `room_no` counts for furniture and map coins. Everything else gets its
  room from its position (`EnEntry_GetRoom`).
- **Map 8 has an older table layout** with columns no other map has.

## 4. `opening.bnr`

`tools/formats/bnr.py` reads it. Both files have 6,496 bytes (data):

| Offset | Size | Content |
|---|---|---|
| 0x0000 | 4 | `BNR1` |
| 0x0004 | 28 | 0 |
| 0x0020 | 0x1800 | picture, 96 x 32, RGB5A3, 4 x 4 blocks |
| 0x1820 | 0x20, 0x20 | short title, short maker line |
| 0x1860 | 0x40, 0x40 | title, maker line |
| 0x18E0 | 0x80 | description, two lines |

The texts are in the usual character set of the disc (Shift-JIS in Japan). No code of the game reads the file.

## 5. Nothing hidden in the containers (data)

- **RARC:** 709 archives in the USA files, 682 in the Japanese ones, nested ones included. No byte other than 0
  outside the listed files, no unused name, all spare fields 0.
- **Yay0:** 486 and 477 streams (with the one in `gallery.bin`). Each ends exactly where the data ends,
  followed by at most 31 zero bytes.
- Not looked at: the gaps between files on the disc itself.

## 6. Settings files

- A parameter object is 0x14 bytes: class pointer, link, name hash, name, and the value at +0x10. Sets are lists of
  these. Running the constructors by constant propagation gives names, types and default values of all 52
  sets, so files and program can be compared (results in findings.md).
- File names are compared without regard to case; the folder counts.

## 7. Animations of characters

- `MotionTbl_ByObjType` gives motion number to key number. Luigi, waluige, bmario and lohakase
  also have `PlayerOverlayAnimParams_*`: nine 0x10-byte records from +0x14 whose first halfword is the
  key for holding the vacuum in nine situations (`kam_lig`, `yuse_kam`, `turi_kam`, `kam_lig`, `hin_kam`,
  `cart_kam`, `sbj_kam0`, `sbj_kam1`, `lght_kam` for Luigi), and a list of {layer id, key} at +0xC8
  (1 `kam_cng`, 2 `back_lig`, 4 `dam_up01`, 5 `lookheat`, 6 `doku_end`, 7 `ac_call`, 8 `water_ed`).
