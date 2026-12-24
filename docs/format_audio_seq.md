# Sequence data: `AudioRes/Seqs/JaiArcS.arc` (`.bms`, `.com`)

Music and sound effects are programs for a small track interpreter. All 89
of them live in one archive file; the index of the archive and the table
that maps sound ids to them are chunks of `AudioRes/JaiInit.aaf`.

Tool: `tools/formats/jaiseq.py` (list, extract, disassemble, check, statistics,
approximate MIDI export). Checks: `tools/audio_seq_tests/`.

Everything is big-endian. Marking used below:

* **(code)** read from the functions named, in `main.dol` (GLME01).
* **(data)** observed in the disc files; the code does not require it.
* **not determined** the code read so far does not settle it.

Names of commands, registers and fields are descriptive names of our own.
The game itself only gives the file names (`LuigiSe.bms`, `*.com`,
`JaiArcS.arc`, `JaiArcS.hed`, `JaiSeInf.bst`, `JaiSqInf.bst`, `JaiStInf.bst`)
and the chunk tag `BARC`.

## 1. Where the data is

| Item | Where | Found by |
|---|---|---|
| sequence files | `Seqs/JaiArcS.arc`, 581,280 bytes, no header | offsets in the BARC chunk |
| archive index | `BARC` chunk of `JaiInit.aaf` (init command id 4), at file offset 0x32240 | `AudioSys_LoadInitAaf` 0x8018EA8C stores the list at core+0x84 |
| sound table | init command id 1 chunk of `JaiInit.aaf`, offset 0xE0, 0x5500 bytes | `AudioSys_LoadInfoFileAndBuildTables` 0x801968E4 |

**(code)** `AudioSys_SetupCore` (0x8018E770) builds the name `"Seqs/"` +
`"JaiArcS.hed"` (strings at 0x8038F180 and 0x8038F1C0). If the init file gave
an archive index (core+0x84 not null) it registers that chunk under this name
with `AudioFileReg_RegisterArchive` (0x801A4300); only otherwise would it load
a file of that name from the disc (`AudioFileReg_LoadArchive` 0x801A42C0). The
handle returned by `AudioFileReg_Find("JaiArcS.hed")` is kept at sys+0x58.
**(data)** There is no `.hed` file on the disc, and no `.bst` file either: the
game runs entirely from the chunks inside `JaiInit.aaf`. The three `.bst`
names (0x8038F0E0, 0x8038F100, 0x8038F120) are only used by the path that has
no embedded sound table.

## 2. Archive index (`BARC`)

**(code)** `AudioFileReg_GetEntry` 0x801A44C0, `AudioFileReg_GetEntryWord1C`
0x801A4540, `AudioFileReg_LoadEntrySync` 0x801A4580, `AudioFileReg_LoadEntryAsync`
0x801A4660.

```
0x00 char[4] "BARC"
0x04 char[4] "----"
0x08 u32     0 in the file
0x0C u32     entry count (89)
0x10 char[16] archive file name, "JaiArcS.arc"; the loaders append it to the
              directory given at registration ("Seqs/") and the separator "/"
0x20 entries, 0x20 bytes each
```

Entry:

| Offset | Type | Meaning | Source |
|---|---|---|---|
| 0x00 | char[14] | file name, zero padded; names longer than 13 characters are cut (`LuigiSings.co`, `PianistQuiz01`) | data |
| 0x0E | u16 | alias: 0xFFFF = the entry has its own data; else index of the entry to use instead (followed in a loop by `AudioFileReg_GetEntry`) | code |
| 0x10 | u32 | 0 for entry 0, 2 for all others | data; no reader found |
| 0x14 | u32 | 1 for entry 0, 3 for all others | data; no reader found |
| 0x18 | u32 | offset of the file in the archive | code (load) |
| 0x1C | u32 | size in bytes | code (`AudioFileReg_GetEntryWord1C`, load) |

First bytes of the chunk: `42 41 52 43 2D 2D 2D 2D 00 00 00 00 00 00 00 59`,
then the archive name.

**(data)** 89 entries. Entry 0 is `LuigiSe.bms` (61,184 bytes), the sound-effect
sequence; entries 1..88 are `.com` files (music, jingles, demo music). 82
entries have their own data and tile the archive exactly, without gaps
(`archive_index.py`). Seven are aliases and repeat name, offset and size of
their target: 9→5 (`Mario.com`), 12→6 (`OyamaLab.com`), 13→8 (`Training.com`),
26→11, 27→10, 61→14 (`GetKey.com`), 79→78 (`Light.com`). An alias has its own
row in the sound table (section 3), so the same sequence can be started with
different sound parameters. Every offset and size is a multiple of 0x20; a
file is padded with zero bytes.

## 3. Sound table: sound id → sequence

**(code)** A sound id is a 32-bit value (`AudioSoundTable_FindEntry` 0x80195F50):

| Bits | Meaning |
|---|---|
| 31..30 | class: 0 = sound effect, 2 (0x80000000) = sequence, 3 (0xC0000000) = stream |
| 19..12 | sound-effect category (class 0 only) |
| 9..0 | index inside the category / class |
| 11..10 | not used by the lookup; the game starts `LuigiSe.bms` as 0x80000800 |

`AudioSys_LoadSeqData` (0x80190BD4) loads archive entry `id & 0x3FF`: sequence
sound *n* is BARC entry *n*. The music numbers of the game go through
`Sound_BgmIdTable` (0x8038EAB4, 54 ids of the form 0x800000nn).

Table layout (`AudioSys_LoadInfoFileAndBuildTables`; the same layout a `.bst`
file would have):

```
0x00 u8      parameter-enable flags for sound effects   (6)
0x01 u8      parameter-enable flags for sequences       (0)
0x02 u8      parameter-enable flags for streams         (6)
0x03 u8      10; copied to the first byte of the run-time table
0x04 u16     total number of entries (1355)
0x06 {u16 count, u16 first entry} * 18
             categories 0..15 = sound effects, 16 = sequences, 17 = streams
0x50 entries, 16 bytes each
```

Entry:

| Offset | Type | Meaning | Source |
|---|---|---|---|
| 0x00 | u32 | flags. For sequences `AudioSys_LoadSeqData` tests 0x10 (data goes to the arena slots), 0x20 and 0x40 (load synchronously); bits 8..23 are passed as a 16-bit track mask to `AudioSeqSlot_BindTrack` (`JAIBasic_SeqCallback` 0x801906D0) | code; other bits not determined |
| 0x04 | u8 | priority (`AudioSoundEntry_GetPriority`) | code |
| 0x05 | u8 | sequence slot (`AudioSoundEntry_GetSeqSlot`) | code |
| 0x06 | u16 | remap index, 0xFFFF = none (`AudioSys_StartRemappedSound`) | code |
| 0x08 | f32 | pitch, used when enable flag 0x2 is set | code (`JAIBasic_ApplyEntryStartParams` 0x801908D8) |
| 0x0C | u8 | volume, used when enable flag 0x4 is set | code |
| 0x0D | u8 | effect send, used when enable flag 0x8 is set | code |
| 0x0E | u16 | not determined | |

**(data)** Categories: 0: 96 entries, 1: 224, 2: 360, 3: 40, 4: 544, 5..15:
empty, 16 (sequences): 89, 17 (streams): 2. The counts add up to 1355 and the
entries fill the chunk exactly. The 89 sequence rows correspond one to one to
the 89 archive entries; `jaiseq.py --sounds` prints them with the entry names.
70 of them have flags 0; the sequence rows all carry priority 64, pitch 1.0,
volume 255 (the enable flags for sequences are 0, so pitch/volume/send of
these rows are not applied).

Init commands id 6 (0x40 bytes at 0x32E00) and id 7 (0x140 bytes at 0x32E40)
of `JaiInit.aaf` are **not decoded** here.

## 4. How a sequence is started

**(code)**

1. The game asks for a sound id. For class 2 the sound table row gives slot,
   priority and flags; `AudioSys_LoadSeqData` loads BARC entry `id & 0x3FF`
   into a sequence data slot (there are 2 normal and 2 arena slots,
   0x804D78E0 / 0x804D78E4).
2. `AudioSeq_OpenRootTrack` (0x801A9860) / `AudioSeq_StartRootTrack`
   (0x801A99A0) create the root track with program counter 0.
3. `AudioSeqTrack_RootTick` (0x801A9D20) runs once per DSP sub-frame and calls
   `AudioSeqTrack_Exec` (0x801A5000) for each tick that has become due.
4. `AudioSys_SetupCore` starts sound 0x80000800 (`LuigiSe.bms`) at start-up;
   it stays running and plays every sound effect (section 9).

## 5. Tracks

**(code)** `AudioSeqTrack_Exec`, `AudioSeqTrack_Init` 0x801A93E0,
`AudioSeqTrack_OpenChild` 0x801A9A60, `AudioSeqTrack_Close` 0x801A9C20.

* A track has a program counter (an offset into the sequence file), a wait
  counter, a call stack of 8 return offsets with a 16-bit loop counter per
  level, up to 16 child tracks (index 0..15), 8 voice slots (0..7), registers,
  16 ports and 18 ramped parameters.
* The root track starts at offset 0. Child tracks are opened with command C1
  at an absolute offset. Opening an index that is in use closes the old child
  first. Closing a track releases its notes and closes its children.
* One tick of a track: handle interrupts; if the wait counter is running,
  count it down and do nothing else; otherwise execute commands until one
  ends the tick (a wait, a timed note, a handler that says so) or the track
  ends. Then the child tracks are run in index order in the same tick, so a
  child opened in a tick executes its first commands in that tick.
* A wait of N ticks lets the next command run N ticks later (0 behaves like 1).
* `FF` ends the track; the parent closes it. When the root track ends the
  sequence is over.

### Registers

16-bit registers, addressed by one byte (`AudioSeqTrack_GetRegisterValue`
0x801A60C0, `AudioSeqTrack_WriteRegister` 0x801A5AC0, end of
`AudioSeqTrack_OpRegisterArith`):

| Number | Meaning |
|---|---|
| 0x00..0x02 | general, 8 bits wide (writes keep the low byte, reads return 0..255) |
| 0x03 | result register: every register write also stores its value here (sign-extended for 8-bit registers); compare stores the difference; conditions test it |
| 0x04, 0x05 | general; also the high / low half of a multiplication result |
| 0x06 | bank id (high byte) and program (low byte), see section 7. Root default 0x00F0 |
| 0x07 | pitch range in semitones (default 12), see ramp slot 1 |
| 0x08..0x0C | five values handed to the channel at note-on (`AudioCh_SetMixWeights`: 0x08..0x0B; defaults 0, 1, 1, 0x7FFF, 0x4000). Their effect on the output is not determined here |
| 0x0D | default 0x40; copied to track+0x140 when written; meaning not determined |
| 0x20 | read/write: bank byte of register 6 |
| 0x21 | read/write: program byte of register 6 |
| 0x22 | registers 0 and 1 as one 16-bit value |
| 0x23 | registers 4 and 5 as one 32-bit value (write only seen in the multiply path) |
| 0x28..0x2B | four 32-bit registers (table reads can store here) |
| 0x2C | read: bit mask of open child tracks |
| 0x2D | read: bit mask of free voice slots |
| 0x2E, 0x2F | write: low / high byte of register 0x0D |
| 0x30 | read: loop counter of the innermost loop |

A child track starts with the parent's registers 6, 7, 8..0x0C and 0x0D unless
it is opened with mode bit 1 set, in which case it gets the root defaults
(`AudioSeqTrack_Init`).

Where a command argument is "register or port" (`AudioSeqTrack_ReadRegOrPort`
0x801A6360), a byte below 0x40 names a register and 0x40 + p names port p.

### Ports

16 ports per track, each a 16-bit value with two flags ("written from
outside", "written by the track"). The game reads and writes ports of a
running sequence by a track path (`AudioSeq_WritePortByPath` 0x801A63A0,
`AudioSeq_ReadPortByPath` 0x801A6400); tracks read their own ports (CB), write
their own (CC), their parent's (D1) and their children's (D2). A write through
`AudioSeqTrack_WritePort` (0x801A6560; used by D1, D2 and the game) to port 0
raises interrupt 3, to port 1 interrupt 4.

### Interrupts

**(code)** `AudioSeqTrack_RaiseInterrupt` 0x801A75C0,
`AudioSeqTrack_CheckInterrupt` 0x801A7600. A track has 8 interrupt sources,
each with an enable bit and a handler offset (set by DF). When an enabled
source is pending and no handler is running, the track saves its program
counter and wait counter, clears the wait and continues at the handler; E3
restores both. Lowest number first.

| Source | Raised by |
|---|---|
| 0 | `AudioSeqTrack_Pause` 0x801A7380 |
| 1 | `AudioSeqTrack_Unpause` 0x801A74C0 |
| 2 | not determined (no raiser found) |
| 3 | a write to port 0 through `AudioSeqTrack_WritePort` |
| 4 | a write to port 1 through `AudioSeqTrack_WritePort` |
| 5 | the game: `AudioSeqSlot_ApplyParams` (0x80197190) raises it at 0x801972C8 when a flag bit of the track's slot record is set. The existing name `AudioSeqSound_RequestTrackInterrupt` (0x80199010) marks the function that requests this; the path between the two was not re-traced here |
| 6 | the track's timer (E4) |
| 7 | every tick |

## 6. Command stream

One command byte, then its arguments. Decoding is by `AudioSeqTrack_Exec`
unless another function is named.

### 00..7F: note on

```
kk ff vv                 flags & 7 != 0   (voice 1..7, held until note off)
kk ff vv gg [dd [dd]]    flags & 7 == 0   (voice 0, timed)
```

| Field | Meaning |
|---|---|
| kk | key; the track's transpose (own + parents') is added. With flags bit 0x80 the key byte names a register or port holding the key (the code adds the transpose before the lookup and again after it) |
| ff bits 2..0 | voice slot. 0 = timed note on voice 0 |
| ff bits 4..3 | timed note: number of duration bytes (0..3; 1 and 2 occur). Otherwise, if not 0, the voice number is read from register (slot − 1); a value of 8 or more ends the tick without a note |
| ff bit 0x20 | tie: the next note re-tunes the sounding one instead of starting a new one (`AudioSeqTrack_NoteUpdate` 0x801A9100) |
| ff bit 0x40 | glide from the previous key (stored by D4 or the last note) |
| vv | velocity; 0x80 + n = read from register or port n |
| gg | gate in percent of the duration; 0x80 + n = register or port |
| dd | duration in ticks, big-endian; a single byte of 0x80 + n = register or port. The track then waits for the duration. Duration 0 (no duration bytes): the track waits until voice 0 is free |

A held note sounds until its note off; a new note on a busy voice releases
the old one first (`AudioSeqTrack_NoteOn` 0x801A8CA0). The sounding time of a
timed note is duration × gate / 100, converted by `AudioSeqTrack_ScaleTime`
(0x801A4F60) according to the time mode (D5): mode 1 (default) converts ticks
to sub-frames with the current tick rate, any other mode uses × 120 / timebase.

**(data)** 36,996 held and 1,674 timed note commands are reached. Music uses
plain held notes almost only (13 timed notes, no flag bits). `LuigiSe.bms`
uses timed notes with 1 or 2 duration bytes and all of tie, glide, key from
a register and velocity from a register. A voice number from a register and
a timed note without duration bytes do not occur.

### 80..8F: wait and note off

| Bytes | Meaning |
|---|---|
| `80 nn` | wait nn ticks |
| `88 nnnn` | wait nnnn ticks |
| `81`..`87` | note off, voice 1..7 (`AudioSeqTrack_NoteOffDefault` 0x801A90C0) |
| `89`..`8F` `rr` | note off, voice 1..7, with release value rr: 0 = default; above 100 it becomes (rr − 98) × 20 (`AudioSeqTrack_NoteOff` 0x801A9020). Not used by any sequence |

### 90..9F: set a ramped parameter (`AudioSeqTrack_OpSetRamp` 0x801A5900)

`9n ss <value> [<time>]`: slot ss gets the target value / 32768.0, reached
linearly after `time` ticks (no time or a time of 0: at once).

| n & 0x0C | value | n & 3 | time |
|---|---|---|---|
| 0x00 | one byte: register number, value = its signed 16-bit content | 0 | none |
| 0x04 | u8 | 1 | one byte: register number |
| 0x08 | s8, shifted left 8 | 2 | u8 |
| 0x0C | s16 | 3 | u16 |

Slots (18 records of {current, target, count, step} at track+0x148):

| Slot | Use | Source |
|---|---|---|
| 0 | volume (1.0 = full) | code (`AudioSeqTrack_UpdateOutputs` 0x801A6D60) |
| 1 | pitch: `AudioSeq_CalcPitchRatio` (0x801A9E20) turns value × 4 × register 7 into semitones, so a 16-bit value of 8192 raises the pitch by register 7 semitones | code |
| 2 | effect send | code |
| 3 | pan (default 0.5; 0 and 1 are the two sides) | code |
| 4 | fourth mix parameter (called surround in the game-side function names) | code |
| 5 | written ×32767 to track+0x124; use not determined | |
| 6..10 | fields of the track's two oscillator records at +0x33C and +0x354 (`AudioSeqTrack_ApplyRampToOsc` 0x801A9F00). With the record layout of the instrument banks (+4 rate, +0x10 scale, +0x14 offset): 6 = scale of record 0, 7 = rate of record 0, 8 = offset of record 0, 9 = scale of record 1, 10 = rate of record 1 | code; field names from the bank format |
| 12..15 | four coefficients (also set by EC and F1), written ×32767 from track+0x114 | code |
| 16 | volume multiplier while paused | code |
| 17 | written ×128 to track+0x132; use not determined | |

**(data)** Reached commands use `9C 00` (volume, 16-bit, always a multiple of
256 up to 0x7F00), `9A 03 pp 0A` (pan = pp << 8 over 10 ticks, pp 0..127),
`9E 01 vvvv 04` (pitch over 4 ticks), `9C 09` (slot 9: depth of the
oscillator loaded by D6, i.e. vibrato depth), `98 00`/`98 02` (volume / effect
send from a byte), and a few others in `LuigiSe.bms` (90, 92, 9B).

### A0..AF: registers (`AudioSeqTrack_OpRegisterArith` 0x801A5C20)

```
An dd <src>              n & 3: 0 move, 1 add, 2 multiply, 3 compare
AB dd rr                 dd = dd − register rr
A9 yy dd <src>           yy & 0xF0 selects the operation, yy & 0x0C the source
AA xx dd bb <src>        table read
```

Source `<src>` by (n or yy or xx) & 0x0C: 0x00 = one byte naming a register,
0x04 = u8, 0x08 = u8 shifted left 8, 0x0C = u16. For A9, source type 0x08
means "no source". dd is the destination register.

| Operation | Effect |
|---|---|
| move | dd = src |
| add | dd = dd + src (a u8 source is sign-extended) |
| multiply | 32-bit product of the two signed values into registers 4 (high) and 5 (low) (`AudioSeqTrack_WriteRegister32` 0x801A6300) |
| compare | register 3 = dd − src, dd unchanged |
| A9, yy & 0xF0 = 0x10 | shift dd left by src, or right (logical) when src is negative |
| 0x20 | the same with an arithmetic right shift |
| 0x30 / 0x40 / 0x50 | and / or / xor |
| 0x60 | dd = −dd |
| 0x90 | dd = random value modulo src (`AudioRand_Next` 0x801A35E0) |
| AA | dd = element [src] of a table in the sequence data whose offset is in register bb (`AudioSeqTrack_ReadTableEntry` 0x801A5B80); element size by (xx >> 4) + 4: 4 = u8, 5 = u16, 6 = u24, 7 = u32, 8 = u32 at a byte offset |

**(data)** Reached: A0, A1, A3, A4, A5, A6, A7, AB, AC, AD and A9 with
operations 0x30 (and) and 0x90 (random). AA is not used.

### B0..BF: commands with register arguments (`AudioSeq_ExecCommandRegArgs` 0x801A8BE0)

| Bytes | Meaning |
|---|---|
| `B0+n cc mm ...` (n = 0..7) | command cc (C0..FF); the top n + 1 bits of mm, from bit 7 down, mark which of its first n + 1 arguments are replaced by one byte naming a register or port |
| `B8+n rr [mm] ...` | as above, but the command number is the content of register rr; mm is only present when n is not 0 |

**(data)** B0 is used 18 times in `LuigiSe.bms` (with C9 and D4). B8..BF are
not used.

### C0..FF: commands (`AudioSeq_ExecCommand` 0x801A8AA0)

Argument layout comes from `AudioSeq_CmdArgFormats` (0x80391344: count in the
high half, two bits per argument: 0 = u8, 1 = u16, 2 = u24, 3 = one byte
naming a register or port) and the handler from `AudioSeq_CmdHandlers`
(0x80391444); `command_table.py` compares both with the tool's table. A
handler returns 0 (go on), 1 (end of tick), 2 (re-check interrupts) or 3
(track ends). In the table b = u8, h = u16, t = u24, r = register/port byte.
"Used" counts reached commands in all 82 sequences.

| Op | Our name | Args | Handler | Meaning | Used |
|---|---|---|---|---|---|
| C0 | – | – | none | no handler (null pointer in the table) | 0 |
| C1 | open_track | b t | 0x801A76A0 | open child track: index = b & 0x0F, start offset t; b bits 7..6 = open mode (bit 1 of the mode: do not inherit registers); b & 0x20: index taken from the register named by b & 0x0F, mode 4 (`AudioSeqTrack_OpenChild` 0x801A9A60) | 1918 |
| C2 | open_sibling | b t | 0x801A76E0 | the same on the parent track (opens a sibling) | 0 |
| C3 | call | t | 0x801A7740 | push return offset, continue at t | 0 |
| C4 | call_if | (inline) | 0x801A7780 | conditional call, bytes below | 1217 |
| C5 | ret | – | 0x801A7880 | return | 0 |
| C6 | ret_if | b | 0x801A78C0 | return if condition b & 0x0F holds; `C6 00` is the return used everywhere | 1042 |
| C7 | jump_slot1 | t | 0x801A7920 | sets the program counter from argument slot 1, which the one-argument layout does not fill: the target is whatever an earlier command left there | 0 |
| C8 | jump_if | (inline) | 0x801A7940 | conditional jump, same bytes as C4 (calls the C4 handler without pushing) | 892 |
| C9 | loop_start | h | 0x801A7960 | push the offset after this command and the count h | 13 |
| CA | loop_end | – | 0x801A79C0 | count down; while not 0 continue at the pushed offset, else pop. A count of 0 or 1 runs the body once | 13 |
| CB | read_port | b b | 0x801A7A40 | register (second byte) = value of own port (first byte); clears the port's "written from outside" flag | 127 |
| CC | write_port | b r | 0x801A7AA0 | own port b = r; sets its "written by the track" flag | 77 |
| CD | test_port_in | b | 0x801A7AE0 | register 3 = "written from outside" flag of port b | 0 |
| CE | test_port_out | b | 0x801A7B40 | register 3 = "written by the track" flag of port b | 0 |
| CF | wait_reg | r | 0x801A7BA0 | wait r ticks (0: go on at once) | 71 |
| D0 | set_id | h h | 0x801A7BE0 | track id word (+0x84) = first << 16 or second, used by E5 | 0 |
| D1 | write_parent_port | b r | 0x801A7C20 | parent's port b = r (`AudioSeqTrack_WritePort`) | 0 |
| D2 | write_child_port | b r | 0x801A7C60 | port (b & 0x0F) of child (b >> 4) = r | 106 |
| D3 | – | r r | none | layout in the table but no handler | 0 |
| D4 | set_last_key | b | 0x801A7CC0 | previous-key value used by glide = b + transpose | 268 |
| D5 | time_mode | b | 0x801A7D00 | time mode for note durations (see notes) | 0 |
| D6 | osc_preset | b | 0x801A7D20 | load a built-in record into the track's oscillator record 1: 0 = `AudioSeqTrack_OscPresetA` (target 1 = pitch, rate 0.8, scale 0: a vibrato whose depth is ramp slot 9), 1 = `AudioSeqTrack_OscPresetB` (target 0 = volume, rate 1.0) (`AudioSeqTrack_SetOscPreset` 0x801AA020) | 130 |
| D7 | env_table | b t | 0x801A7D60 | envelope table at offset t of the sequence for oscillator record 0: b = 0 attack table (with reset), 1 release table (`AudioSeqTrack_SetOscTable` 0x801AA100). Rows are s16 {mode, time, value} as in the instrument banks | 4 |
| D8 | env_custom | h×5 | 0x801A7DA0 | oscillator record 0 = built-in envelope with five values patched in: attack time, hold time, decay time, sustain level, release time (`AudioSeqTrack_SetOscCustom` 0x801AA1A0; rows 0..2 of the attack table and row 0 of the release table) | 640 |
| D9 | transpose | b | 0x801A7E20 | transpose in semitones (signed byte); adds to the parents' | 266 |
| DA | close_track | b | 0x801A7E80 | close child b | 44 |
| DB | ext_word8 | b | 0x801A7F00 | if the track has an external-parameter block: its word +8 = b, word +0xA = 0xFFFF | 1 |
| DC | update_outputs | h | 0x801A7F40 | `AudioSeqTrack_UpdateOutputs` with mask h | 0 |
| DD | set_param126 | b h | 0x801A7F80 | 16-bit value h into track+0x126+2×b for b < 6; use not determined | 26 |
| DE | pause_mask | b | 0x801A7FC0 | mask byte at track+0x399 (default 0x0A): with bit 0x02 a paused track executes no commands (`AudioSeqTrack_Exec`); with bit 0x40 a muted track starts no notes (`AudioSeqTrack_NoteOn`); other bits not determined | 0 |
| DF | intr_on | b t | 0x801A7FE0 | enable interrupt source b with handler at offset t | 9 |
| E0 | intr_off | b | 0x801A8040 | disable interrupt source b | 0 |
| E1 | intr_clear_busy | – | 0x801A8080 | clear the "handler running" flag | 2 |
| E2 | intr_set_busy | – | 0x801A80A0 | set it | 0 |
| E3 | intr_ret | – | 0x801A80C0 | return from handler: restore wait and program counter | 4 |
| E4 | timer | b h | 0x801A8100 | timer raising interrupt 6 every h ticks, b times (0 = for ever) | 0 |
| E5 | register_track | – | 0x801A8140 | enter the track in a table under its id (`AudioSeqTrackReg_Add`) | 0 |
| E6 | unregister_track | – | 0x801A8180 | remove it | 0 |
| E7 | callback | h | 0x801A81C0 | call the game's handler (`AudioSeq_CallbackHandler`) with number h; result to register 3 (0xFFFF without handler). See below | 591 |
| E8 | release_all | – | 0x801A8220 | release every playing note of the track and finish releasing ones | 0 |
| E9 | finish_releases | – | 0x801A8260 | cut notes that are in their release | 0 |
| EA | wait24 | t | 0x801A82A0 | wait t ticks | 0 |
| EB | set_regs_8_12 | b×5 | 0x801A84A0 | registers 8, 9, 0x0A = first three bytes; 0x0B, 0x0C = last two × 327.67 | 17 |
| EC | set_coefs | h×4 | 0x801A8560 | four signed values / 32768 into ramp slots 12..15 | 0 |
| ED | load_coefs | t | 0x801A8600 | eight s16 at offset t into the external-parameter block | 0 |
| EE | attach_ext | t | 0x801A8660 | use the sequence bytes at offset t as the track's external-parameter block (cleared first) | 0 |
| EF | blend_modes | b×3 | 0x801A86C0 | for each of three outputs: two mode bytes from small tables indexed by b >> 5, and a value b & 0x1F; what is blended is not determined | 0 |
| F0 | osc_route | b | 0x801A87A0 | routing of oscillator record i = b >> 4 (0 or 1), value v = b & 0x0F, applied at every note-on (`AudioSeqTrack_NoteOn`): 0x0F = record not used (default; a write to register 6 resets both, `AudioSeqTrack_ClearOscRouting`); 0..3 = the track's record drives the channel's oscillator v; 4..7 = the instrument's oscillator v − 4 is first copied into the record, keeping the record's release table; 8..11 = copied whole | 772 |
| F1 | coef_preset | b | 0x801A87E0 | ramp slots 12..15 from row b of `AudioSeq_CmdF1CoefTable` | 25 |
| F2 | osc_config | b t t | 0x801A8880 | configure an oscillator record: bit 4 = which one, 0x80 = reset and set target (low nibble), 0x40 = attack table at first offset, 0x20 = release table at second offset (`AudioSeqTrack_ConfigOsc` 0x801AA260) | 0 |
| F3..FA | – | – | none | no handler | 0 |
| FB | print | (inline) | 0x801A88C0 | debug text: zero-terminated string (`\` escapes the next character), then one byte per `%` directive; the handler only parses, nothing is printed | 0 |
| FC | nop | – | 0x801A8480 | nothing | 0 |
| FD | tempo | h | 0x801A8340 | tempo. On a child track it sets the "own tempo" flag instead of changing the tick rate | 2485 |
| FE | timebase | h | 0x801A82E0 | ticks per quarter note; same child rule | 82 |
| FF | end | – | 0x801A83A0 | the track ends | 1387 |

54 slots have a handler, 10 (C0, D3, F3..FA) do not.

Inline bytes of C4 / C8 (`AudioSeq_CmdC4`):

```
cc tttttt            cc < 0x80:  target = t
cc rr                cc & 0xC0 = 0x80: target = content of register rr
cc rr bbbbbb         cc & 0xE0 = 0xC0: target = u24 at b + 3 × register rr
cc rr bb             cc & 0xE0 = 0xE0: the same with the table offset in register bb
```

`cc & 0x0F` is the condition, tested on register 3 (`AudioSeqTrack_TestCondition`
0x801A4E80): 0 always, 1 zero, 2 not zero, 3 equal to 1, 4 0x8000 or above
(negative), 5 below 0x8000; 6..15 never. **(data)** conditions 0, 1, 3, 4, 5
occur with a direct target; the table form occurs only as `C4 C0 04 <table>`
(5 times, section 9); register targets do not occur.

Callback numbers (`JAAMain_SeqCallback` 0x8018DA3C, `JAIBasic_SeqCallback`
0x801906D0), result always 0:

| h | Effect | Used in |
|---|---|---|
| 0, 0x7F | bind the calling track to the parameter record of its sequence slot, so game-side volume / pan / pitch / mute reach it (`AudioSeqSlot_BindTrack`) | music (523 + 41 times) |
| 1 | copy the parameters of the sound-effect channel the track belongs to into the track (`AudioSeqTrack_SetExtParam` 1, 2, 4, 8, 0x10) | `LuigiSe.bms` (the 5 handlers) |
| 2 | game cue: stores a function pointer in `Sound_State`+0x1C | `Ending02.com` |
| 3 | game cue: `Sound_SeqCueFlag` = 1 | `StuffRoll.com` |
| 4 | copies the parent's port 7 value to track+0x32E; purpose not determined | `LuigiSe.bms` (once) |
| 5 | game cue: `Sound_SeqCue5Flag` = 1 (USA version only) | `LuigiSe.bms` (19 times) |

## 7. Bank and program

**(code)** `AudioSeqTrack_NoteOn` reads register 6 at every note: the high byte
is a bank id (mapped to a loaded bank by `AudioBank_MapId`), the low byte the
program: below 228 an instrument (`AudioCh_StartInstNote` 0x801AAA20), 228..239
a percussion set (`AudioCh_StartPercNote` 0x801AACA0), 240 and above a plain
oscillator note (`AudioCh_StartOscNote`). If the bank has no such program no
note starts.

**(data)** Sequences set it with `A4 20 bb` (bank), `A4 21 pp` (program) or
`AC 06 bbpp` (both). No reached note plays with a bank or program taken from
a register. Bank ids used: music 4 and 6 (exceptions: `Mario.com` uses bank 0
only, and one track of `BlueBattle.com` plays its first note before setting
the bank, i.e. with bank 0), `LuigiSe.bms` 0, 1, 4, 5, 6, 8. All six bank ids
of `JaiInit.aaf` are used. `jaiseq.py --stats` lists the pairs per sequence;
`program_refs.py` checks them against the banks.

## 8. Timing

**(code)**

* `AudioSeq_StartRootTrack` registers `AudioSeqTrack_RootTick` as an early
  frame callback (`AudioFrameCb_RegisterEarly`). `AudioDsp_SfrUpdate`
  (0x8019D4C0) runs those callbacks, and the audio thread calls it once per
  DSP sub-frame. A frame is 560 samples (0x804D7908) in 7 sub-frames
  (0x804D7904), i.e. one call per 80 samples at the output rate of 32028.5 Hz
  (`AudioSys_OutputRate`), about 400 calls per second.
* `AudioSeqTrack_UpdateTempo` (0x801A7180):
  ticks per sub-frame = tempo × timebase / (60 × rate / 80), therefore
  **ticks per second = tempo × timebase / 60**: timebase is ticks per quarter
  note and tempo is quarter notes per minute. Defaults 120 and 48
  (`AudioSeqTrack_Init`). `timing_constants.py` reads the constants.
* The root accumulates that fraction and runs a tick whenever it reaches 1.
  Children are ticked by their parent. A child that has executed FD or FE
  runs at (own tempo / parent tempo) of the parent's ticks, at most 1.
* The game can scale the tick rate of a running sequence (external-parameter
  flag 0x40, factor at +0x20 of the block; `AudioSeqSound_RampTempo`).

**(data)** Every music file sets `FE 120` once in the root and `FD` many
times (tempo curves are written out as a series of FD commands); no child
track of a music file sets tempo or timebase. `LuigiSe.bms` runs at timebase
48, tempo 120. Its sound tracks contain 121 FD commands (320 in 119 cases,
also 200 and 300); since the rate of a child is capped at its parent's, these
have no effect on timing by the code read here.

## 9. The sound-effect sequence `LuigiSe.bms`

Structure **(data)**, protocol **(code + data)**:

* The root sets registers and timebase 48, opens tracks 0 and 1, sets tempo
  120 and idles (`wait 65535` in a loop).
* Tracks 0 and 1 each open 16 children: the 32 sound-effect channel tracks.
  Five different handler programs are used: at 0x1EA (track 0 children 0..3
  and track 1 children 8..11), 0x1339 (track 0 children 4..9), 0x3ED2 (track 0
  children 10..11, track 1 children 12..15), 0x5EF6 (track 0 children 12..15),
  0x66F0 (track 1 children 0..7).
* A handler polls its port 0 once per tick. When the game has written 1 it
  closes its children, calls `callback 1`, reads port 3 (a start delay in
  ticks; the game writes 0..12 from the distance, `AudioSys_UpdateSeTracks`
  0x8019153C) and waits that long, reads port 4 into register 4 and executes
  `C4 C0 04 <table>`: a call through a table of 3-byte offsets indexed by
  register 4. The table entry is a short subroutine that opens one to three
  child tracks holding the actual notes and returns. The handler then reports
  through port 2 (2 = starting, 0xFFFF = running the table entry, 1 = playing,
  0 = idle), stops the children when port 0 becomes 0 and goes idle when all
  children have ended (register 0x2C).
* The game writes ports 3, 6, 4 and then 0 of the channel track with
  `AudioSeq_WritePortByPath`; the port 4 value is the sound's index inside its
  category (`id & 0x3FF`, plus a variant offset for sounds whose table row
  has flag 0x800; two sounds of category 0 have it).

| Table offset | Entries | Distinct targets | Handler | Sound-effect category (sounds) |
|---|---|---|---|---|
| 0x000294 | 96 | 85 | 0x1EA | 0 (96) |
| 0x0013E4 | 224 | 212 | 0x1339 | 1 (224) |
| 0x003F7C | 360 | 249 | 0x3ED2 | 2 (360) |
| 0x005FB0 | 48 | 34 | 0x5EF6 | 3 (40) |
| 0x0067C8 | 544 | 406 | 0x66F0 | 4 (544) |

The tables have no stored length. Each ends exactly where its lowest target
begins, and four of the five lengths equal the number of sounds of a
category in the sound table; that is the basis for assigning tables to
categories (`se_call_tables.py`). The pairing of a category with the tracks
that run its handler is made on the game side and was **not traced** here.

**Port 9 is Luigi's HP (code + data).** For sounds of the 0x2000 group,
`Sound_PlayPlayerSe` and `JAAAnimation_StartSound` write `Sound_PlayerHp` to port 9
right after the start. The entries of the third table read it, compare it with 40
(entry 142, sound 0x288E, with 70 and 40; condition 5 includes equality) and choose
the first key of a group of recordings. The subroutine at 0x4567 then adds a random
offset and keeps the last one in port 10, so that no recording comes twice in a row.
Checked in an emulator for entry 142.

**Port 4 is the low byte of the sound id.** The entries at 0x453F and 0x5092 serve
many ids at once: they add 0xF0 or 0xA0 to port 4 (modulo 256) to get the key, so
each id has its own recording. 0x287C gave key 28 and 0x2866 key 6 of program 230 in
an emulator; 0x287E would need key 30, which the bank lacks, and stays silent.

`jaiseq.py --dump 0` lists everything; a sound effect is the code reached
from its table entry.

## 10. Music sequences (`.com`)

**(data)** Typical layout: the root opens up to 16 child tracks (C1), sets
timebase and tempo, then only waits and changes tempo until `FF` (47 files) or
jumps back for ever (34 files). Each child sets bank and program, calls
`callback 0`, sets volume / pan / vibrato and plays notes on voices 1..7 with
explicit note offs, separated by waits. Music is made of few commands: held
notes, waits, note offs, ramps 98 / 9A / 9C / 9E, A4 register writes, C1, C8,
D6 with F0 (vibrato, 28 files), E7, FD, FE, FF. Everything else that music
reaches occurs in one or two files only: A5, AC, AD, CB, CC, D2, D9, DD, DF,
E3 and timed notes.

`LuigiSings.com` (entry 7) is driven by the game: the root reads port 0 and
selects one of 14 sections, and a handler for interrupt 5 is installed.

## 11. Tool

```
jaiseq.py JaiInit.aaf JaiArcS.arc                list the entries
jaiseq.py JaiInit.aaf JaiArcS.arc --extract DIR  write every entry to DIR
jaiseq.py JaiInit.aaf JaiArcS.arc --dump ENTRY   listing with labels, call tables,
                                                 data and unreached ranges
jaiseq.py JaiInit.aaf JaiArcS.arc --check [-v]   unknown commands, reads past the
                                                 end, byte coverage per file
jaiseq.py JaiInit.aaf JaiArcS.arc --stats        commands and bank:program pairs
jaiseq.py JaiInit.aaf JaiArcS.arc --sounds       sound table rows of the sequences,
                                                 call tables of entry 0
jaiseq.py JaiInit.aaf JaiArcS.arc --midi ENTRY OUT.mid [--port P=V] [--max-ticks N]
```

The walk (`--dump`, `--check`) starts at offset 0 and follows child tracks,
calls, jumps, interrupt handlers and the entries of call tables. A table
entry is accepted while it does not run into bytes already reached and its
value lies inside the file. Bytes not reached are then read as commands on
their own and classified: zero bytes, end/return commands only, other
commands, or not decodable.

### MIDI export

The timing model is fixed by the code (section 8), so the export simulates the
interpreter tick by tick (tracks, waits, calls, loops, registers, ports
between tracks, interrupts 3, 4, 6 and 7, transpose, tempo, timebase) and
writes what it plays as a format-1 file, one MIDI track per sequence track.
It is an approximation of the music, not a round trip:

| Kept | How |
|---|---|
| notes | key after transpose, velocity; timed notes get duration × gate / 100 ticks; held notes last until their note off |
| tempo and timebase | file resolution = the timebase most ticks run under; every FD/FE of the root becomes a tempo event of tempo × timebase / resolution |
| bank and program | text event, plus controller 0 and a program change when the program is below 128; programs 228..239 go to MIDI channel 10 |
| volume, pan, effect send (ramp slots 0, 3, 2) | controllers 7, 10, 91 = value >> 8, set to the ramp target at the start of the ramp |
| pitch (ramp slot 1) | pitch bend = value + 8192 (clipped), bend range (RPN 0) = register 7, set to the target at the start of the ramp |

Dropped or simplified: the instruments themselves (bank numbers are the
game's, not General MIDI), envelopes and oscillator commands (D6, D7, D8, F0,
F1, F2), ramp slots 4..17, ramp interpolation, ties and glides, release
values, register 8..0x0D effects, everything the game does from outside
(ports written by the game keep the value given with `--port`, default 0; the
callback returns 0; interrupt 5 never arrives; pause, mute and tempo scaling
are absent), random values (taken as 0). With more than 15 melodic tracks MIDI
channels are reused.

A sequence that loops is written up to the first tick at which the complete
interpreter state equals an earlier state (one pass through the loop); the
loop start gets a marker. `LuigiSe.bms` produces no notes this way because it
only waits for the game.

## 12. Verified / inferred / not determined

Verified by running the tool and tests on the disc files:

* The 82 files with own data tile `JaiArcS.arc` exactly; the 7 aliases point at
  entries with own data (`archive_index.py`).
* The tool's command table equals the game's two tables for all 64 slots
  (`command_table.py`).
* All 82 sequences walk without an unknown command, without reading past the
  end of the file and without a target outside the file; no reached call or
  jump takes its target from a register (`walk_all.py`).
* Byte coverage of the 581,280 archive bytes: 569,446 reached as commands
  (222,883 commands), 3,816 in call tables, 36 in envelope tables referenced
  by D7, 1,293 zero padding at file ends, 6,689 not reached. Of the unreached
  bytes 259 are end/return commands, 6,421 decode cleanly as other commands,
  9 are zero and 0 fail to decode.
* The five call tables of `LuigiSe.bms` end exactly at their lowest target and
  match the sound table's category sizes as described (`se_call_tables.py`).
* The tick-rate constants (`timing_constants.py`), and that the MIDI files
  read back with the same end tick, note count and play time as the
  simulation, for all 81 music sequences (`timing_and_midi.py`).
* Every bank id and every program below 240 that a reached note can use
  exists in the USA banks, except in `Mario.com` (section 13). Percussion keys can still be missing: program 229
  lacks the keys 1 to 51 that the script sounds 10 to 78 play
  (`program_refs.py`).

Inferred (from data, not forced by code):

* Which call table belongs to which sound-effect category (table lengths).
* The meaning of port 2 values and of port 3 as a start delay in the
  sound-effect handlers (read from the handler listing and the game's writes).
* D8 as attack / hold / decay / sustain / release: the five values are patched
  into a built-in envelope table whose row layout is the one of the instrument
  banks.
* Alias entries exist to give one sequence a second sound-table row.

Not determined:

* BARC entry words 0x10 and 0x14; sound-table entry bytes 0x0E..0x0F and most
  flag bits; init chunks id 6 and id 7.
* Sound id bits 10..11 (0x800 in the id used for `LuigiSe.bms`; the variant
  flag 0x800 of sound-effect entries is a different field).
* Registers 8..0x0D and ramp slots 4..17 in terms of what is heard; DD, EF,
  DB; the open-mode values of C1 other than "inherit or not"; interrupt
  source 2.
* What the game does with command C7 (its target argument slot is never
  filled by its own layout).
* How volume and velocity map to gain (linear or not).

## 13. Unused or odd content found

What was checked is stated with each item.

* **Commands with a handler that no reached code uses** (26 of 54): C2, C3,
  C5, C7, CD, CE, D0, D1, D5, DC, DE, E0, E2, E4, E5, E6, E8, E9, EA, EC, ED,
  EE, EF, F2, FB, FC. EA occurs 4 times in unreached code. Also unused: note
  off with release value (89..8F), AA (table read), B8..BF, a voice number
  taken from a register.
* **Tempo commands without effect**: the 121 FD commands inside sound tracks
  of `LuigiSe.bms` (see section 8).
* **Code nothing refers to**: 68 unreached ranges that decode as commands,
  6,421 bytes in 15 files. The large ones are whole track bodies: `Mario02.com`
  (9 ranges, 370 notes), `Babyroom.com` (3 large ranges, 232 notes),
  `OyamaLab.com` (2 ranges, 18 notes), and 28 ranges in `LuigiSe.bms` (sound
  bodies no table entry opens).
* **Table entries no sound id selects**: the table for category 3 has 48
  entries, the sound table 40 sounds. Entries 40..47 repeat the targets of
  entries 24..31; no sound of that category has the variant flag 0x800, so no
  id reaches them.
* **Music that is never started.** The code gets a music id in only three
  ways: a constant, `Sound_BgmIdTable` (the numbers used by event scripts), or
  a variable that was set from one of those. These entries appear in none of
  them, and neither does an alias of theirs. The 785 animation sound files
  (`.bas`) on the disc do not hold these ids either:

  | n | Entry | Content |
  |---|---|---|
  | 5, 9 | `Mario.com` | 10 tracks, 2,697 notes, about 85 s, but see below |
  | 17 | `Total.com` | empty: timebase, tempo, end |
  | 32 | `Room_Space.com` | 7 notes in 3.8 s, loops |
  | 35 | `Total_Score.com` | 6 notes, 3.7 s |
  | 48 | `TelesaDemo02.com` | 14 notes in about 2 s (the tempo track runs on for 84 s) |
  | 70 | `Demo_Lion1_2.com` | 18 notes, 3.2 s |

  The last two do stand in `Sound_BgmIdTable`, as script numbers 21 and 41, but no script uses these numbers (99 scripts, both versions).
  Script numbers 24 and 46 are unused as well; their tunes are started in another way (29 by number 11, 75 by code).

  Ids 6, 10, 11, 13 and 79 are not used either, but the same data is played
  through another entry (12, 27, 26, 8 and 78). In the Japanese version ids
  0x14 and 0x20 are unused as well.

  Entry 1, `Mario02.com`, used to be on this list by mistake. `Sound_SetInstrumentPlaying`
  (8018C698) starts it when Luigi knocks on an instrument in the Conservatory (area code
  0x15). The seven instruments unmute tracks 0, 1, 4, 5, 6, 7 and 8; track 9 is unmuted
  by `Sound_SetInstrumentTrackMute` (8018C5A0) once all of these are open (seen in an emulator).
* **`Mario.com`** (entries 5 and 9) selects only bank 0, programs 120, 121,
  122, 123 and 125. In the USA version bank id 0 does not define these programs, so none of its
  notes can start. The Japanese bank defines all five, and there the tune plays when it is started by hand (seen in an emulator).
* **Overlapping code**: one track in `LuigiSe.bms` (at 0x6FD2) calls 0x10B,
  which is the second byte of the command at 0x10A; 1,039 other tracks call
  0x108. The bytes from 0x10B decode as six nonsense commands before the
  stream falls back into step at 0x11F.
* **A sound that never returns to its handler**: entry 516 of the category 4
  table loops for ever (random notes) instead of returning.

## 14. Sequence sound id → archive entry

Sound id 0x80000000 | n plays archive entry n (section 3). "Data" is the
alias field of the BARC entry, flags and slot come from the sound table row,
and the last column says where the id is found in `main.dol`: the position
in `Sound_BgmIdTable` (0x8038EAB4, 54 words) and/or the function that loads
the id as a constant. "–" means neither was found (see section 13 for what
that shows).

| n | Entry name | Data | Table flags | Slot | Referenced in `main.dol` by |
|---|---|---|---|---|---|
| 0 | `LuigiSe.bms` | own | 00FFFF10 | 2 | code: AudioSys_SetupCore, AudioSys_ResetForScene (as 0x80000800) |
| 1 | `Mario02.com` | own | 0 | 0 | code: Sound_SetInstrumentPlaying |
| 2 | `PianistQuiz01` | own | 0 | 0 | BGM table index 2 |
| 3 | `PianistQuiz02` | own | 0 | 0 | BGM table index 3 |
| 4 | `PianistQuiz03` | own | 0 | 0 | BGM table index 4 |
| 5 | `Mario.com` | own | 0 | 0 | – |
| 6 | `OyamaLab.com` | own | 0 | 0 | – |
| 7 | `LuigiSings.co` | own | 00FFFF10 | 0 | BGM table index 7 |
| 8 | `Training.com` | own | 0 | 0 | BGM table index 8 |
| 9 | `Mario.com` | entry 5 | 0 | 0 | – |
| 10 | `Demo_FirstMon` | own | 0 | 0 | – |
| 11 | `Demo_FirstDoc` | own | 0 | 0 | – |
| 12 | `OyamaLab.com` | entry 6 | 0 | 0 | code: SceneMainGame_Init |
| 13 | `Training.com` | entry 8 | 0 | 0 | – |
| 14 | `GetKey.com` | own | 40000000 | 0 | code: Player_UpdateItemGet |
| 15 | `Gallery.com` | own | 0 | 0 | code: SceneMainGame_Init |
| 16 | `OyamaPress.co` | own | 0 | 0 | BGM table index 25 |
| 17 | `Total.com` | own | 0 | 0 | – |
| 18 | `GoodNight.com` | own | 0 | 0 | code: Player_SetHp |
| 19 | `Fishing_Zako.` | own | 0 | 0 | code: Sound_DeferredStartVacLinkBgm, Sound_SetPlayerVacLinked |
| 20 | `Fishing_Event` | own | 0 | 0 | code: Sound_DeferredStartVacLinkBgm, Sound_SetPlayerVacLinked |
| 21 | `PictureSays.c` | own | 0 | 0 | BGM table index 5 |
| 22 | `Telescope.com` | own | 0 | 0 | BGM table index 6 |
| 23 | `DanceHall.com` | own | 0 | 0 | code: SaEnDancer_StartBgmWhenPlayerInRoom |
| 24 | `Demo_BabyCrie` | own | 0 | 0 | BGM table index 9 |
| 25 | `Demo_Entrance` | own | 0 | 0 | BGM table index 10 |
| 26 | `Demo_FirstDoc` | entry 11 | 02000000 | 0 | BGM table index 1 |
| 27 | `Demo_FirstMon` | entry 10 | 0 | 0 | BGM table index 0 |
| 28 | `DoorLoop.com` | own | 08000000 | 1 | code: Player_UpdateDoorAndRoomChange |
| 29 | `Kinopio.com` | own | 0 | 0 | BGM table index 11, 24 |
| 30 | `Kinopio_Light` | own | 08000000 | 1 | BGM table index 12 |
| 31 | `Room_Baby.com` | own | 80000000 | 1 | code: Sound_OnPlayerAreaCodeChanged |
| 32 | `Room_Space.co` | own | 80000000 | 1 | – |
| 33 | `Tittle.com` | own | 0 | 0 | code: AudioSys_UpdateOncePerFrame, SceneTitle_Init |
| 34 | `Total_Picture` | own | 0 | 0 | code: AccountTally_Init |
| 35 | `Total_Score.c` | own | 0 | 0 | – |
| 36 | `Warp.com` | own | 0 | 0 | code: Player_UpdateExamine |
| 37 | `Training_Cont` | own | 0 | 0 | code: SceneMainGame_Init |
| 38 | `Training_Resu` | own | 0 | 0 | BGM table index 14 |
| 39 | `Training_Stop` | own | 0 | 0 | BGM table index 13 |
| 40 | `select.com` | own | 0 | 0 | code: DataSelectMenu_Load |
| 41 | `Babyroom.com` | own | 10000000 | 0 | BGM table index 33 |
| 42 | `BabyDemo.com` | own | 0 | 0 | BGM table index 15 |
| 43 | `BabyBattle.co` | own | 04000100 | 0 | BGM table index 16 |
| 44 | `BlueOhaka.com` | own | 0 | 0 | BGM table index 17 |
| 45 | `BlueDemo.com` | own | 02000000 | 0 | BGM table index 18 |
| 46 | `BlueBattle.co` | own | 04000100 | 0 | BGM table index 19 |
| 47 | `TelesaDemo01.` | own | 02000000 | 0 | BGM table index 20 |
| 48 | `TelesaDemo02.` | own | 0 | 0 | BGM table index 21, never used |
| 49 | `TelesaBattle.` | own | 04000000 | 0 | BGM table index 22 |
| 50 | `BattleClear.c` | own | 0 | 0 | code: PlayerState_UpdateActionEnd |
| 51 | `PianistBattle` | own | 0 | 0 | BGM table index 23 |
| 52 | `Room_AfterBos` | own | 02000000 | 0 | BGM table index 26 |
| 53 | `GetKey_Heart.` | own | 0 | 0 | code: Player_UpdateItemGet |
| 54 | `OyamaPress_Pr` | own | 0 | 0 | code: SceneMainGame_Init |
| 55 | `Ending01.com` | own | 0 | 0 | BGM table index 27 |
| 56 | `Ending02.com` | own | 0 | 0 | BGM table index 28 |
| 57 | `Ending03.com` | own | 0 | 0 | BGM table index 29 |
| 58 | `Event_Speak.c` | own | 0 | 0 | BGM table index 30 |
| 59 | `Event_Game.co` | own | 0 | 0 | BGM table index 31 |
| 60 | `Event_Speak.c` | own | 0 | 0 | BGM table index 32; code: AIGirl_ExecNormal |
| 61 | `GetKey.com` | entry 14 | 40000000 | 1 | code: Sound_StartMainBgm |
| 62 | `OyamaCall.com` | own | 0 | 0 | BGM table index 34 |
| 63 | `OyamaSpeak.co` | own | 0 | 0 | BGM table index 35 |
| 64 | `Change_Kabe.c` | own | 0 | 0 | BGM table index 36 |
| 65 | `Change_Water.` | own | 0 | 0 | BGM table index 37 |
| 66 | `Change_Mayoi.` | own | 0 | 0 | BGM table index 38 |
| 67 | `StuffRoll.com` | own | 0 | 0 | code: StaffRoll_Run |
| 68 | `Demo_GetPictu` | own | 0 | 0 | BGM table index 39 |
| 69 | `Demo_Lion1_1.` | own | 0 | 0 | BGM table index 40 |
| 70 | `Demo_Lion1_2.` | own | 0 | 0 | BGM table index 41, never used |
| 71 | `Demo_Lion2.co` | own | 0 | 0 | BGM table index 42 |
| 72 | `Demo_Sakasa.c` | own | 0 | 0 | BGM table index 43 |
| 73 | `Demo_TeleChec` | own | 0 | 0 | BGM table index 44 |
| 74 | `Demo_TeleOpen` | own | 0 | 0 | BGM table index 45 |
| 75 | `Telesa.com` | own | 0 | 0 | BGM table index 46 |
| 76 | `TelesaSpeak.c` | own | 0 | 0 | BGM table index 47 |
| 77 | `TelesaSpeak2.` | own | 0 | 0 | BGM table index 48 |
| 78 | `Light.com` | own | 08000000 | 1 | code: EnDoLightOn_EnterState |
| 79 | `Light.com` | entry 78 | 0 | 0 | – |
| 80 | `KuppaDemo01.c` | own | 0 | 0 | BGM table index 49 |
| 81 | `KuppaDemo02.c` | own | 0 | 0 | BGM table index 52 |
| 82 | `KuppaBattle.c` | own | 04000000 | 0 | BGM table index 51 |
| 83 | `KuppaDemo03.c` | own | 02000000 | 0 | BGM table index 50 |
| 84 | `Ochi01.com` | own | 0 | 0 | code: SceneEnding_Init |
| 85 | `Ochi02.com` | own | 0 | 0 | code: SceneEnding_Init |
| 86 | `Ochi03.com` | own | 0 | 0 | code: SceneEnding_Init |
| 87 | `HeyHoo.com` | own | 0 | 0 | code: Sound_OnPlayerAreaCodeChanged |
| 88 | `Demo_Star.com` | own | 0 | 0 | BGM table index 53 |
