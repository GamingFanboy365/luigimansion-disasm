# Unused and leftover content (GLME01)

Findings from our own analysis of the USA disc and `main.dol`. Each entry
gives the evidence and the tool or check that produced it. "Not referenced"
means no path, name or format string in `main.dol` (and no other disc file)
leads to the file. It does not prove the data can never be reached, so entries
say how strong the evidence is.

Status key: **confirmed** (checked against the code or data) or **candidate**
(found by a scan, not yet checked in the code).

**Rechecked.** The entries about code, variables, tables, file names, script commands and paths were checked a second time with a different method,
which follows addresses through the registers instead of searching for them. Four entries were wrong and are gone:

- `NoiseBytes_Buffer` is read. `EvtModelTex_DrawWarpedWorldQuad` (`8005FDD4`) uses it as a 64 by 64 texture that makes the painting in the Secret Altar waver.
  Its address is formed as `EvtModelTex_TexObj` + 0x20, so a search for the buffer itself does not find it.
- The eight instrument records at `80300F64` (`Furniture_InstrumentSoundParams`) are read by `Furniture_UpdateInstrumentToggle`, for the Conservatory.
- `kabe14_1.anm` in `room_14` is loaded by name in `Furniture_CreateWithMoveHandlers`. It moves the wall in the Storage Room.
- The tune `Mario02.com` belongs to the instruments in the Conservatory.

Two tunes were missing from the list and have been added: `TelesaDemo02.com` and `Demo_Lion1_2.com`. The list of unused animations was rebuilt from the tables as well: every entry held, and nine movements of Mario's playable
model were added.

The instrument programs and the settings files were checked last. All those entries held too. New: the older set of the Professor's phrases has no
recordings on the USA disc, `Mario.com` has its instruments in Japan, 57 recordings are never started, and the settings that code reaches through a
pointer are all read.

## Disc layout leftovers

### CVS metadata (confirmed)

30 `CVS/` folders (`Entries`, `Repository`, `Root`) were mastered onto the disc
alongside the game data.

- `CVS/Repository` in the root says `Project/res`.
- `CVS/Root` names a `:pserver:` repository at `/home/cvsproject/project1`.
- The `Entries` timestamps run from 8 Feb 2001 (`Effect/effect.bmd`,
  `Effect/effect.btk`, revision 1.1) to 27 Sep 2001 (`Event/event33.szp`
  r1.38, `Event/event94.szp` r1.17).
- Every file the `Entries` lists is on the disc, so CVS records no removed
  files.
- Two folders have no CVS entry at all: `AudioRes/` and `Movie/`. They were
  probably added outside the repository.

### Files no code or data refers to

Found by `unref` scans: every disc file, including the contents of every
Yay0/RARC archive, was checked against `main.dol`'s strings and path-format
strings (`/Event/event%02d.szp`, `/Nakamura/up%s`, ...).

| Path | Status | Notes |
|---|---|---|
| `Ending/end_ms.bti`, `mes_b.bti`, `mes_g.bti`, `mes_V.bti`, `me_kan.bti`, `ra_A.bti`…`ra_H.bti` | confirmed unreferenced in USA | Japanese-language versions of the ending text. The USA build's table at the ending code names only `Ending/ENGLISH/*E.bti` (`end_msE`, `mes_bE`, `ra_AE`…) plus the language-neutral `h_P00`…`h_P07(G)` and `house_00`. |
| `Ending/mes_b1.bti` | confirmed unreferenced in USA | Japanese caption, roughly "Hmm... reality was harsh." No English version exists on the disc. |
| `Ending/sosite.bti` | confirmed unreferenced in USA | Japanese caption, roughly "And then... a present from the Professor!" No English version on the disc. |
| `Ending/luigi_V.bti`, `luigi_b.bti`, `luigi_g.bti` | confirmed unreferenced in USA | CMPR portraits of Luigi: a two-handed V-sign, a dejected pose holding a flower, and a smiling one-handed V-sign. No path in `main.dol` names them. |
| `Effect/` (whole folder) | confirmed unreferenced | No string contains `Effect/`. It holds early copies of assets that ship elsewhere in other forms: `door.mdl` (100,468 bytes; the shipped `model/door.szp:door/model/door.mdl` is 16,852), `door.key` (642 vs 226 bytes), `door.bmd`/`door.bck`, `effect.bmd`/`effect.btk` (CVS r1.1, Feb 2001), and `hakko.bti`. The loose `hakko.bti` is a smooth radial glow; the shipped `Game/game*.szp:data/hakko.bti` is the same size but noise-textured. |
| `Iwamoto/map1/h_01.bin` | confirmed unreferenced | The Professor's lab, matching the `room.bin` loaded from `map1/hakase.arc` (all 26 textures, 44 batches and node transforms byte-identical) except that the archive copy has one extra node: a small floor prop with its own 32x32 texture. Looks like an export from before that prop was added. Rendered with `room.py`. |
| `Iwamoto/map1/h_02.bin` | confirmed unreferenced | An alternate version of the `h_02.bin` that map4 and map12 load (those two are identical): same 6-node layout, but 59 parts / 63 batches against 65 / 69, the outer shell reaching 48 units further along +z, about a dozen props and wall pieces different, and textures unique to each side (8 vs 12). See `docs/format_room.md`. |
| `system/system.arc` | candidate | RARC with one file, `tmp/font_12.bfn`. Nothing names `system.arc` or `font_12`. The font the game does use is `SystemFontData` inside `main.dol`. See [format_bfn.md](format_bfn.md). |
| `Game/game_usa.szp`: `kawano/roomname/e_kyukei.bti`, `e_roof.bti` | confirmed unreferenced in USA | Room-name pictures "Butler's Room" and "Roof". No string in `main.dol` names them; the names shown come from `e_wait` and `e_r1`. |
| `Event/event26.szp` | confirmed unreferenced in USA | A debug script for the Professor's lab: it opens with `デバグ用` ("for debugging"), and `message26.csv` is the disc's only Japanese message file, a full draft of the lab dialogue. Event archives are opened only by `EventMgr_Update` (`8002B7BC`) (`/Event/event%02d.szp`), using the `EventNo` field of a map's `eventinfo` table; the event-entry array is filled only from those tables (`EventMgr_AddEvent`). No map's `eventinfo` has `EventNo` 26. Text and translation: `docs/japanese_text_disc.md`. |
| `Kawano/res_slct.szp`, `Kawano/res_save.szp` | confirmed unreferenced in USA | Japanese file-select and save layouts. `main.dol` names only the `Kawano/ENGLISH/` copies. |

Not unused, despite no path in `main.dol`:
- `AudioRes/Banks/*.aw`, `AudioRes/Seqs/JaiArcS.arc` and `AudioRes/Stream/*.afc`
  are named inside `AudioRes/JaiInit.aaf`, which the audio system loads.
- `opening.bnr` is the disc banner read by the console menu.

### Files the code names but the disc lacks

Every `/param/...prm` path string in `main.dol` was checked against the disc,
including archive members (most parameter files live in `Game/game.szp` and
`Game/game_usa.szp` under `data/param/`). Eleven have no file anywhere:

`/param/AEnDog.prm`, `/param/AEnFamily.prm`, `/param/AEnTwins.prm`,
`/param/AEnPoltergeist.prm`, `/param/Enemy.prm`, `/param/th/EnAttackBase.prm`,
`/param/th/EnBasicTsuri.prm`, `/param/th/EnFrighten.prm`,
`/param/th/EnFiniteItem.prm`, `/param/th/EnHeartItem.prm`, `/param/th/EnItem.prm`.

How the game copes, from the code:

- Each parameter set is a static object whose static initialiser (e.g.
  `StaticInit_AEnDogParams` (`80109044`) for `AEnDog`) stores the path at offset 0, fills in built-in
  default values and registers each named parameter.
- `Param_Load(object, path, archive)` loads it: it asks the archive for the
  path (archive vtable slot `0x14`). If the archive returns nothing, it returns
  0 and the object keeps its defaults. Otherwise it reads a count, then for
  each entry a 16-bit hash, a name of up to 0x50 bytes and the value, matching
  each entry to a registered parameter by hash and name (`Param_ParseEntries` (`800BA5F0`)).

So a missing file silently leaves the defaults compiled into `main.dol`.
Several of the missing sets are base classes (`...Base`, `Enemy`), so their
paths may never have had a file behind them. Not checked in Dolphin yet: our
play sessions did not reach the load calls for these sets (for example
`AEnDog_Ctor`, which loads `AEnDog`, never ran).

### Four maps the game never loads (confirmed loadable)

`Map/map0.szp`, `map5.szp`, `map7.szp` and `map8.szp` are complete maps: each has
collision, room models, a descriptor in `MapData_DescTable` (`802FF218`) with
four rooms, and its tables. Nothing asks for them. The map number is only ever
set by code to 1, 2, 3 or 12 or by the script command `<WARP>(n)`, and all 99
scripts of both versions warp only to 1, 2, 3, 4, 6, 9, 10, 11, 12 and 13.

| Map | Contents | Size | Model dates (CVS) |
|---|---|---|---|
| 0 | small test house (`test_00` to `test_03`). `characterinfo` lists `luige`, `dancer`, `situji`, `candle`, `dltelesa` (two), `marioe` and `mphand` | 746 triangles | February 21, 2001 |
| 5 | stone hall like the Gallery (map 6), shorter | 743 triangles, 3,810 units long | April 18, 2001 |
| 7 | the same hall, longer | 871 triangles, 5,810 units | April 18, 2001 |
| 8 | the longest hall, in wood with lamps, with the Professor (`lohakase`) in it | 792 triangles, 7,810 units | April 2, 2001 |

The Gallery the game uses is 4,810 units long. `map8.szp` was last changed on
June 26, 2001, before all other map archives, and its collision file still has a
search tree that no code reads (see `docs/format_mp.md`).

**Tested:** with the map number changed in an emulator, a new game started in each
of the four. All of them loaded and drew, and Luigi could walk around. In map 0 a
fire hurt him. In maps 7 and 8 the emulator also logged 165 reads from invalid
addresses in `J3DModel_Setup`; their cause was not traced.

### Older copies of 14 character archives (confirmed never loaded)

`CharArc_LoadAsync` (`800620F4`) changes the ending of a character's path from
`.szp` to `.arc` and first looks for that name inside the game archive
(`Game/game_usa.szp`, `Game/game.szp` in Japan). When it is there, the function
returns without touching the disc. That is so for 18 characters, and 14 of them
also have a file in `model/` that is therefore never read:

- **Same contents:** `dummy`, `gameboy`, `heymask`, `key01`, `takara1`.
- **Different:** `bone`, `heart`, `heylance`, `luige`, `mkinoko`, `tomato`,
  `vbody`, `vhead`, `wplight`. The copies in `model/` have fewer files, and some
  of their models and animations differ from the final ones.

`tomato` is the Bowling Ghost's ball (object row 61, spawned by `AEnAtThrow_ExecCreate`). The copy in `model/` is a red ball of
48 x 40 x 48 units with an 8 x 8 texture; the final one is purple, 73 units across, with three holes and the words "10 Round2".

`model/luige.szp` is Luigi as of 16 June 2001 (its CVS date): 121 animations
instead of 141. 34 of them have no counterpart of that name in the final archive:

| Animations | Show | Elsewhere on the disc |
|---|---|---|
| `squ_*` (7), `k_squ_*` (4) | Luigi crouching: getting down, waiting, turning, walking, getting up; the `k_` set holds the hands in front of him | `model/bmario.szp` |
| `turi09_1` to `_3`, `turi11`, `turi12` | falling back and sitting; standing with the hands together | `model/bmario.szp` |
| `b_kam_wt`, `bibi_kam`, `bibi_set`, `wait2`, `walk1`, `walk2`, `ldr_wt_e` | other standing and walking poses | `model/bmario.szp` |
| `l_tdm01` to `l_tdm07` | cutscene movements | `model/dluige01.szp`, the same data |
| `l_sdm01` to `l_sdm04` | cutscene movements | `model/dluige03.szp`, newer versions |

The final Luigi has no crouching animation. The copies in `bmario.szp`
have motion numbers, so the character they belong to (type 179) could play them. But nothing creates that character
([The ringleader](../wiki/The-Ringleader.md)), so they are never seen. Four of the old sound lists here (`.bas`) are in
a format the final game cannot read; see [format_bas.md](format_bas.md).

### Scene files of the staff roll (confirmed never loaded)

`Kawano/res_stf1.szp` to `res_stf4.szp` hold the four staff-roll scenes
(`srcut1` to `srcut4`). The program names only `res_aaa1` to `res_aaa4`, in
`Kawano/ENGLISH/` in the USA version and in `Kawano/` in the Japanese one.

### Leftovers of the screens and small formats

- **Seven backdrops that are not on the disc (confirmed).** Screen layouts name
  the full-screen pictures `test_sgb_back`, `bg_gbframe`, `bg_luigi_1`,
  `bg_ad_light`, `bg_house_picture_1`, `bg_gallery` and `bg_profile`. The game
  draws nothing for a missing picture. The artists probably used them to place
  the other parts. See [format_blo.md](format_blo.md).
- **A missing font (confirmed).** Every text box asks for `newfont.bfn`, which is
  on neither disc. The code sets the system font instead.
- **An old collision file (confirmed).** `model/kibako01.szp` holds
  `kibako01.col`, the mesh of a crate in an earlier form of the collision format.
  No code reads it. See [format_misc.md](format_misc.md).
- **A crash report (confirmed).** `Map/map2.szp:path/jmpconvert.exe.core` is the
  text report of a crash of the developers' own table tool, left in the folder that was packed.
- **`cgbk_v.tim` (candidate).** A dark green grid of 120 x 96 pixels among the Game
  Boy Horror pictures. Nothing names it.
- **`bone.arc` (candidate).** It holds the glow file `bone.geb`, but the game uses
  `model/bone.szp`.

### Particle effects nothing names (candidate)

No code string, event script or data file names these `.pcr` files, on either
disc: `element_test1a` to `c`, `elh_fire_a` and `b`, `elh_ice_a` and `b`, `odo`,
`smlp` and `mhead`. `orasui.pcr` is named only in a table row that no call asks
for. Two effects are named in the code but have no file on either disc:
`obk_s_c1.pcr` and `note_horn.pcr`. Details: [format_pcr.md](format_pcr.md).

## Leftovers inside animation data

Found while decoding the animation formats (`docs/format_lm_anim.md`).

- **Unused morph data.** Every `.sls` vertex-morph file carries per-vector
  normals that no code reads, and each group has an extra shape at offset
  `+0x04` that the blend routine (`Morph_Blend` (`8005C464`)) never uses. Applied to
  Luigi's face, the extra shape gives a shifted, distorted face, so it does not
  match the shipped model.
- **Texture patterns that point past their model** (confirmed never selected):
  `model/bat.szp` holds `bat3.txp` and `bat4.txp`, which select samplers the
  bat model does not have (it has 7). `model/situji.szp` (the butler) holds
  `rousoku.txp` ("candle"), a 21-frame pattern in the cutscene layout that
  names material 15 of a 14-material model. `ObjArc_LoadTxps` loads all three with their
  archives, but nothing picks them.
- **Texture patterns nothing selects (confirmed, USA).** A character's pattern is chosen in three ways: by the type (`ObjType_Table` word +0x10,
  read in `Character_SetObjType`), by the motion (`KeyLink_GetTxpIndex`), or by code (`Character_SetTxpSlot`, only for Luigi's face, the light in his hand,
  the bombs and Chauncey's ball). Besides the three above, these are left over: `heypo9`, `heypo10` (`heypo`), `ball1`, `ball3` (`ball`), `obake041` (`obake04`), `tubone1`,
  `tubone2` (`tubone`), `super`, `tel` (`bball`), `search` (`kopahead`) and `bibi_bk` (`dluige01`, `dluige03`).
- **A track that starts late.** In `room_50/trick_0.anm` the keys start at
  frame 1, so at frame 0 the game evaluates before the first key (it holds
  the first value).

## Leftovers inside the sound banks

Details and the checks behind each line are in
[format_audio_bank.md](format_audio_bank.md).

- **Samples after the loop end.** 193 of the 197 looped waves in the `.aw`
  banks hold sample data after their loop end: 2,769,598 samples in all,
  about a tenth of all the sample data. 41 waves have more than half a second
  there, and wave 91 of `LuiSec2_0.aw` has 7.3 seconds. The code gives the
  sound processor the loop end as the end position of a looped wave, so these
  tails are probably never heard. That last step is an inference, because the
  sound processor's own program was not read. `tools/formats/aw.py` writes the
  full waves, tails included.
- **Fragments between waves.** Each wave is padded to a multiple of 32 bytes,
  and 923 of the 959 padding ranges are not zero. They are pieces of earlier
  waves left in the buffer the files were written from. A model of one reused
  buffer reproduces all 959 ranges byte for byte, so nothing new is hidden
  there.
- **54 instrument programs are never selected** by any sequence (listed by
  `tools/audio_seq_tests/program_refs.py`; the byte pairs do not occur in unreached
  parts of the files either). In Japan there are 49. By bank, USA: bank 0: 1, 47, 59, 60, 61, 70, 98, 105; bank 1: 67, 84, 93, 101, 103;
  bank 4: 7, 8, 12, 71, 102, 108, 110, 121; bank 5: 0, 38, 93; bank 6: the other 30.
- **57 recordings are never started.** Each of the 1030 waves belongs to an instrument
  or a percussion key, but 34 belong only to programs from the list above, and for 23 more no
  reached note plays the key they need. In Japan it is 59 of 1073. Notes whose key comes from a register count as able
  to play everything, so the true number can be higher. Among the 57 are 14 of the
  81 pieces of the Professor's new voice (bank 4, program 122, keys 25, 33, 36, 37, 40, 43, 51, 52, 58, 59, 65, 89, 92, 98).
- **The Professor's old phrases are silent in the USA version (confirmed in an emulator).** The script sounds 10 to 78 play
  bank 0, program 229, keys 1 to 51. The Japanese bank has these keys, the USA bank does not, so
  not one piece of any phrase starts. Two of them are still asked for: 45 (`event09`, `event10`; the branch for flag 58, after Luigi ran out of HP) and 77 (`event10`, two ghosts caught).
  Played in the real scenes: 77 starts 9 of 9 pieces in Japan and none in the USA; 45 starts one piece in Japan, because `<SE>(220)` follows 5 frames later, and none in the USA.
  The sequence is the same in both versions; only the 41 recordings were taken out.
- **Format features with code but no data.** The loader handles wave formats
  other than the one 4-bit ADPCM format the disc uses, extra chunk lists
  (`C-EX`, `C-ST`), links between wave scenes, and random and sense effects
  on instruments. Nothing on the USA disc uses them.

## Leftovers inside the music and sound-effect sequences

Details are in [format_audio_seq.md](format_audio_seq.md), section 13.

- **Music that is never started.** Nothing in `main.dol`, no event script and
  no animation sound file asks for these entries of `JaiArcS.arc`:
  - `Mario.com` (listed twice): 10 tracks and 2,697 notes, which begin like the main
    theme of Super Mario Bros. It selects five programs of bank 0 (120 to 123 and 125) that only
    the Japanese bank contains. Started by hand in an emulator, it plays in the Japanese version (602 notes
    in eight seconds of testing) and stays silent in the USA version;
  - `Room_Space.com` (7 notes) and `Total_Score.com` (6 notes);
  - `TelesaDemo02.com` (14 notes, 2 s) and `Demo_Lion1_2.com` (18 notes, 3 s): the table for scripts has
    them as numbers 21 and 41, but no script of either version uses these numbers. Asked for by hand, both
    start in an emulator and end by themselves;
  - `Total.com`: empty.
- **Tracks nothing opens.** `Babyroom.com` holds three track bodies with 232
  notes, and `Mario02.com` nine with 370, that no command in the file starts.
  `LuigiSe.bms` has 28 such pieces of sound effects.
- **Sound entry `0x10D3`** is filled in the sound table, but no code or script
  use of it was found. Script sound number 222 (`Sound_SeIdTable`) is used by
  no script.
- **A sequence command that prints text** (`AudioSeq_CmdFB`): the Japanese
  version prints a text stored in the music file, the USA version reads it and
  throws it away. No sequence uses it.

## Dead debug output in the code

- **Particle statistics.** `ParticleMgr_Update` (`80160138`) prints
  "Emits %d Ptcls %d Chldn %d" only when the byte at `0x804D8E04` is set. That
  byte is in `.sbss` and no code writes it (its only reference is this read),
  so the print never runs in the retail game. **Emulator check.** Setting
  the byte with a local memory patch does not show the statistics: the game
  enters `JUTDbPrint_Print` and crashes during start-up (the exception
  handler and the crash-screen callback ran). That fits the printer object
  never being created (see the debug print entry below).
- **Rail debug overlay.** `RailInfo_DebugDraw` (`80092C98`) draws each rail's
  points, the lines between them (with `Gfx_DrawLine`, `80093DF0`) and their
  normals scaled by 100. Its only route in is `RailInfo_DebugDrawAll`
  (`8007B158`), which the draw dispatcher `MainGameMgr_Draw` calls when bit `0x02`
  of the halfword at `+0x40` of a 0x44-byte manager object is set. That
  object is created by `MainGameMgr_Create` and held only in `MainGameMgr_Instance`. Its
  `+0x40` halfword is written in one place, the initialiser at `80072394`,
  which stores 0. No code copies the pointer or returns it from a getter, so
  the bit is never set and the overlay never draws in the retail game.
  **Emulator check.** With the two bit tests in `MainGameMgr_Draw` forced
  open by a local code patch, `RailInfo_DebugDrawAll`, `RailInfo_DebugDraw`,
  `Gfx_DrawLine` and `DebugDraw_SetupColor` ran; none of them runs in a
  normal session. No lines were visible in the frames we captured in the
  foyer, so what the overlay looks like in a room with rails is still to be
  seen.
- **A second flag in the same halfword.** Bit `0x08` of that halfword gates a
  call to `ColShapeList_DebugDraw` (its only caller), which walks a list and calls
  `ColShapeCylinder_DebugDraw` or `ColShapeBox_DebugDraw` by an entry type at `+0x2C`. It is dead for
  the same reason. What it draws has not been worked out yet.
- **`TestGenerator`: a leftover name, not unused code.** A class with this
  RTTI name has a constructor (`TestGenerator_Ctor`, `800C32B8`) and a
  factory entry (`TestGenerator_Create`, `800EEEC8`, id 0x16 of the strategy
  factory table at `0x80365A60`). Its state handlers make it a minimal
  one-shot spawner: the start state spawns one enemy and the others are stubs
  or go straight to the stop state. It looked like a test class, but the
  object-type table at `0x80364258` gives generator id 0x16 to 332 of its 381
  types, and the generator builder (`EnemyGenManager_CreateGenerator`,
  reached through `EnemyGenManager`'s virtual table) creates generators from
  that id. So it is the standard generator for ordinary enemies and almost
  certainly runs in normal play; only the "Test" in its name is a leftover.
  Not yet confirmed in an emulator.
- **Room draw counter with no display.** `RoomBin_DrawBatch` and
  `RoomBin_DrawNodeTree` add a per-batch count from the room model to a
  running total at `0x804D81B0`, and `RoomRender_ResetDrawStats` clears it
  (and a byte at `0x804D81AC`) for every view. No code reads the total for
  anything else, so it looks like a draw statistic (perhaps a polygon count)
  whose on-screen display was removed.

- **Heap list walk with nothing left to report.** `JKRExpHeap_WalkBlockLists`
  (`801CFFFC`), called only from `JKRExpHeap_Alloc`, locks the heap's mutex,
  follows each of the four block lists at `+0x74`, `+0x78`, `+0x7C` and
  `+0x80` to its end, and unlocks. It stores nothing and returns nothing, so
  it looks like a consistency check whose checks or printing were compiled
  out. It still runs on every allocation from such a heap.
- **Empty functions that are still called.** These hold a single return
  instruction and each has one caller, which suggests hooks whose bodies
  were compiled out: `UpModel_OnCloseNop` and `UpModel_UpdateNop` (called once each by
  `MainGame_UpdateUpModelMode`), `Sound_ExtraUpdateNop` (called by
  `Game_RunScene` after the sound update when the word at `0x804D80B8` is
  non-zero) and `ElemObake_OnCreateManagersNop` (called while the main-game scene creates its
  managers). What they once did is not known.
- **Code with no reference at all.** A search of the whole disassembly finds
  no call, branch or data pointer to these: the empty functions
  `AudioChList_PushBack_DeadReturn`, `J3DMat2_CountUniqueEntries_DeadReturn`, `PSVECSquareMag_DeadReturn` and `SuctionWarp_CalcEasedProgress_DeadReturn`, the two
  lone branch instructions at `80141690` and `80141694`, and the five
  instructions at `801DE7C4`, which are a function ending that follows a
  reboot jump that never returns. The last three are leftovers of how the
  compiler laid out the functions before them, not removed features.

- **Debug print object that is never created.** `JUTDbPrint_Print`, the
  routine the particle statistics above would print through, takes its
  printer object from `JUTDbPrint_Instance` (`0x804D9550`). That load is the
  only reference to the variable; no code stores to it, so the pointer stays
  zero in the retail game.
- **Play-time seconds that nothing reads.** `PlayTime_Update` turns the frame
  counter into hours, minutes and seconds every frame. The hours and minutes
  are read (by `HudTimer_Update` and the play-time window checks), but the
  seconds word `PlayTime_Seconds` (`0x804D8720`) is only ever written.
- **A graphics table built at start-up and never read.** A function called
  once from `J3DSys_Ctor` fills the 0x1DC8-byte `J3D_TexGenComboTable`
  (`0x804C8A00`) with 2,541 three-byte records, one for every combination of
  11, 21 and 11 values (the counts match the texture-coordinate generation
  type, source and matrix ids of the graphics API). The fill loop holds the
  only references to the table.

## Variables and tables nothing reads

No instruction in the USA program loads these and no pointer to them exists.
An access through a computed address would not show, so read them as "no use
found".

- **Written, never read:** `MainGame_CachedPlayer` (`804D8758`, a copy of the
  player pointer) and `AEnBeam1_SavedJetPos` (`80367160`; the direction saved
  next to it is read).
- **Read, never written:** `Door_ExtraBuffer` (`804D820C`), which `Door_FreeAll`
  frees although nothing fills it, and `AudioDvd_ErrorCallback` (`804D93BC`),
  a hook for disc errors that is never set.
- **Allocated and freed, never used:** `Effect_ThirdPool` (`804D8E00`).
- **A result that is thrown away:** Bowser's walk (`KtEnKoopa_ExecWalk_S18`)
  looks up the floor's slope at `800A66C4` and never uses it.
- **Unused tables:** ten digit picture names `degi_0i.bti` to `degi_9i.bti`
  (`80304DA0`), six treasure icon paths `list_treasure_0*.bti` (`803387D0`), a
  portrait order table (`80389AD4`) and two collision shapes (`80216888`,
  `802171A0`).
- **Names for Luigi's states** (`80352CD0`-`803533C8` and `80353B00`): tables of
  {number, name} pairs that no code was found to read, probably for a debug
  display. They hold the developers' own words for the numbers the player code
  uses: base states (`Escape`, `Drag`, `Rumble`, `Death`, `Squat`, `LookAround`,
  `Cold`, `Ride`, `Burn`, `Bitten`, `Possessed`, `Freeze`, `Poisoned`), actions,
  requests, door steps and 160 or so poses. The ladder names (`LadderCatch` and
  so on) belong to code that is in normal use.
- **Crouch without a button** (tested in an emulator, USA): the input
  configuration written by `PlayerInput_FillDefaultConfig` (`80081098`) has code 0
  at +0x48, which `Player_UpdateSquatTimer` (`800B4CA8`) reads for the base state
  `Squat`. With a code written there, Luigi crouches, moves at 6 units per frame
  (`804D2BC4`), avoids ordinary hits (`Player_ApplyHitDamage`) and ignores the
  scare message 2. None of the 14 `Squat...` poses is in the pose table
  `PlayerParams_luige` (`803527D4`), so animation 0 (`DEFAULT`, standing) plays.
  The entry at +0x44, for looking around, is 0 too. The Japanese version is the
  same.
- **`SquatRoll`** (request 0x12): `VacLink_DrainEnemyHp` sets flags 0x1000 and
  0x2000 for it when Luigi crouches and starts to push the stick sideways while
  linked to a ghost. Crouching ends the link first; 75 tries gave no roll.
  Requested directly, it plays for 16 frames without moving him.
- **Voice sounds nothing starts (USA):** 0x2825 (keys 48-51 of program 228), 0x282A
  (64, 65), 0x282D (70, 71), 0x2831 (78, 79) and 0x2832 with its twin 0x286C (80, 81).
  Not in any `.bas` file, not in `Sound_SeIdTable`, and no code constant or data word
  holds them. Called with `Sound_PlayPlayerSe` in an emulator, they play.
- **Professor phrases:** entries 10-78 of `Sound_SeIdTable` (0x2855-0x285C,
  0x2890-0x28D1) are asked for only by `event26`, except 45 (events 09, 10) and 77
  (event 10). 20 of the 120 phrases 0x28F0-0x2967 are in no script.
- **Requests never made:** `Call` (6), `WeaponChange` (7), `Shot` (8) and `Dash`
  (0xB). `PlayerState_Request` handles them, but none of its callers passes them.
  The call that A starts does not use the action: `Player_UpdateKnock` plays layer
  key 7 (`ac_call`) with `PlayerOverlayAnim_RequestLayerA`/`B`.
- **`Ride`** (base state 9): needs Player +0x134C, which only the constructor
  writes. Its three animations `CART_ST`, `CART` and `CART_ED` are in Luigi's list.
- **Item tables** in map 2: `itemtable` (its name is not in `main.dol`), row 1 of
  `itemappeartable` (all `nothing`, not used by any table), and the pearl and
  `cdiamond` columns of `treasuretable`, which are 0 in every row. The Japanese
  `treasuretable` also has a chest with `key_72` for room 57 that is not placed.
- **Two more solids next to the sphere drawing code:** corner and face tables for
  a dodecahedron (`80395FC0`, `803960B0`) and an octahedron (`803961A0`,
  `803961E8`). Only the icosahedron is used, to build the sphere.
- **A table with one used entry** (`80338F98`, 0xBE8 bytes): 381 pairs of numbers,
  one per object type. The two functions that read it ignore the type and always
  take the first pair.

- `AEnBeam1_UnusedVecTable` (`803670F4`): nine vectors laid out like
  `AEnBeam1_LaunchDirs` just before it, but with z 20 and x 0, 17.5 or 35 to
  either side. They look like start positions for the beams. The code only
  indexes the first table, so these are never read.
- 61 source files carry an unread copy of the same 8 to 14 floats, and 70 class
  base lists are leftover duplicates (see `docs/naming_log.md`).

## Switches and values that never change

Found while naming the game's variables. A search of the raw code found no
instruction that writes to these by address, so they keep their start value. A
write through a computed pointer is not ruled out. What each one would do is
read from the code and was not tested.

**Switches that stay off:**

| Address | Name | If it were on |
|---|---|---|
| `804D8324` | `MapScreen_SingleMapMode` | the map screen treats the whole map as one piece |
| `804D848A` | `GameHud_RadarRaiseEnabled` | the radar on the HUD is moved up |
| `804D8468` | `GameHud_RadarLevelDisabled` | the radar level is not worked out |
| `804D837D` | `EventMgr_TriggersBlocked` | no event can start |
| `804D8C10` | `VacLinkMgr_WaitForAllDrainsDone` | a caught ghost waits until every ghost on the same vacuum is out of HP |
| `804D8C98` | `AEnSimple2_HeatTowardPlayer` | `AEnSimple2` starts its heated movement toward Luigi |
| `804D8DD8` | `SaEnAtBodyPress_BounceFacesVelocity` | the body-press enemy turns the way it is moving when it bounces |

**Values that stay 0:**

- `VacLink_EnemyPullFactor` (`804D8C00`): the vacuum adds no extra pull from the enemy to Luigi.
- `AEnBuilder_TailFxWidth` (`804D8CC4`): the three tail effects of `AEnBuilder` have no width, so they are probably invisible.
- `AEnBuilder_ChaseState0AChance` (`804D8CC0`): `AEnBuilder` has a 0 percent chance to leave its chase for state 0xA.
- `AEnAtSkull_BeamHoverHeight` (`804D8CB8`): see below.

**Switches that stay on:** `GameWorld_MirrorEnabled`, `GameWorld_ClothEnabled`,
`GameWorld_SkyBoxEnabled`, `MainGame_LightDepthPassEnabled`,
`LineSpark_CollideWithMap` and a few more are 1 from the start and only ever read.

**The rising half of a HUD pulse:** `GameHud_PanePulseRising` (`804D8430`) is only
ever set to 0, so the code in `GameHud_Update` for a pane that fades up never runs.

**Things that look like mistakes in the game** (the behaviour is read in the code;
that it was not meant is our guess):

- `AEnAtSkull_BeamHoverHeight` is 0, and `EnThought_CalcHoverVelY` divides the
  height above the floor by it. The result always picks the branch that pushes
  down, so the enemy probably sinks during its beam attack.
- Boolossus's collision cylinder has a height limit of 75, but
  `SaEnBossTelesa_UpdateCollisionShape` compares it with the radius, which is at
  most 40. The height is therefore never more than 40.

## Leftovers around doors and the blackout

- **Door 13** is in the list of doors that start locked (`GameProgress_DefaultLockBits`),
  but no door in the mansion map has that number and no key opens it.
- **An old copy of the lever scene** follows the end of `event45`, where the blackout
  ends. The developers marked it 旧 ("old"). Nothing jumps to it. In the old copy the
  power comes back before the last wait and not after it.
- **Two Ceiling Surprises (`tenjyo2`) in hallway 54** (`teidenenemyinfo`, at
  -1780, 1580, -2560 and -1780, 1580, -2060) never appear in the blackout. Their
  `create_name` is `54_1`; the other 142 named rows of that table end in `t`. No
  `teidenobserverinfo` row names `54_1` or `54_1t`, so `EnManager_CreateByCreateName`
  is never called for them and they stay in the pending table (`EnManager` +0x804).
  Calling it by hand with `54_1` in an emulator made both appear. The Japanese disc
  has the same two rows.

## Unreachable game code

- **Four screen wipes (confirmed at run time).** `ScreenWipe_Update` (`80039770`) and `ScreenWipe_Draw` (`80039C74`) implement kinds 4 (a
  curtain from the left), 5 (a fade with growing copies of the picture), 6 (a texture that fades out) and 7 (the picture shrinks to the
  middle), but `ScreenWipe_StartOut` (`800395BC`) replaces every kind above 3 with 1, and the scripts only use 1 to 3. No code loads a
  texture for kind 6. Written into the wipe object after a normal start, all four ran to the end in an emulator. See
  [the wiki page](../wiki/Fades-and-Wipes.md).

- **A computer-controlled player, `KtOyadama` (confirmed at run time).** `Character_Create` (`80068F04`) builds the class for object
  types 1 (`waluige`) and 179 (`bmario`). No `characterinfo`, generator or event names either type, no caller of
  `Mission_SpawnCharacter` or `EnManager_SpawnCharacter` passes either number as a constant, and `Player_Global` (`804D8C28`), the slot
  `Player_Get` returns for numbers from 0x100, is only ever cleared. The class is a `Player` whose slot 9 writes its own input record:
  every 100 frames `KtOyadama_UpdateBehaviorAndSuction` (`800ABA70`) picks a behaviour from 1 to 7 (`+0x13A4`), and
  `KtOyadama_ApplyBehaviorToInput` (`800ABD44`) turns it into stick and trigger values. Contact sends the followed player message 3 (a hit
  worth 10 HP); the vacuum sends message 0x2B (sucked in) within 400 units.
  Before behaviours 4 and 5 (the two triggers) he sends himself message 7, which turns him toward Luigi.

  **Emulator check.** Created with `Character_Create` and `Player_SetupFromSpawnInfo`, type 1 ran in the mansion with normal memory: it
  walked to Luigi, hit him, copied the controller and sucked him in. Type 179 did the same with memory raised to 32 MB; its archive
  (1.7 MB unpacked plus 1 MB while loading) does not fit otherwise. Attached to an enemy slot, type 1 was not caught by the vacuum
  (`EnSlot_HasKind` is 0 for both types, so `PlayerVac_HitEnemiesInView` and `HandLight_HitEnemiesInView` skip them) and lost no HP to the
  three elements (its strategy is `EnNoMove`).
  Touch attacks miss it too: its vtable slot 8 is `KtOyadama_OnCharacterCollisionNop`, where `Player` has
  `Player_SendContactToCollidedCharacter`, so no enemy gets message 0xC with its number. Held against `rat1` mice for 79 contact frames, it
  lost no HP. At 0 HP it plays `death_01` and stays down; the scene goes on. See [the wiki page](../wiki/The-Ringleader.md).

- **Two-player views (confirmed at run time).** The view setup
  in `GameWorld_UpdateViews` reads a count of extra players at `0x804D80B0`
  (in `.sbss`, so it starts at 0). When it is 0 the game calls
  `GameWorld_SetupOnePlayerViews` (`80010F20`); any other value would call
  `GameWorld_SetupTwoPlayerViews` (`80011150`), which builds the views for a
  second player. `CamCtrl_SetupInitialModes` (`800204B4`) checks the same
  count and has its own two-player branch. All 23 accesses to the variable
  are reads, and no code takes its address or the address of any variable
  near it, so the count stays 0 and the two-player paths never run in the
  retail game.

  **Emulator check.** We set the count to 1 from boot with a local memory
  patch. The game ran through the opening into the foyer without crashing.
  `GameWorld_SetupTwoPlayerViews` ran (it never runs in a normal session),
  and three things changed on screen: the picture became one full-width
  view about half the screen high, with black bars above and below; the
  health display was gone; and a second player character with the same
  model as the first stood in the foyer. `Player_SendContactToCollidedCharacter`
  also ran only in this session, which fits two player characters touching.
  Not established: whether a second controller moves the second character
  (the test drove controller 1 only), and whether a second view exists but
  was not drawn.

- **Two Boolossus states (candidate).** State 2 of `SaEnBossTelesa` (`80137CDC`,
  `80137D0C`) makes the big Boo appear and fade out after 300 frames, and state 5
  of the small Boos (`8013BADC`, `8013BCBC`) makes them spin and shrink. No
  `EnemyStrategy_SetNextState` call in their own code passes either number; calls
  from elsewhere were not ruled out.

- **Training Room leftovers.** Map 3 has three generators, `mg_gene1` to
  `mg_gene3` (1, 2 and 3 ghosts at once), on a path with 15 gates: five in the
  floor and ten in the walls. No event script names them; the training scripts
  use only `step1_1` to `step1_3`, on the five floor gates. Nine wall gates are
  still placed: number 11 is missing and number 14 is called `gate114`.
- **Two scan-view pictures.** The panes `ster` (a Boo) and `skey` (a key) of
  `gbf_1.blo` are hidden by `GameHud_Load`, and no other code refers to the two
  variables that hold them.

- **Shared furniture archive path (confirmed in the code).** `Furniture_Spawn`
  (`800267B0`) only calls `RoomArc_AddSharedBinToModel` when its first
  argument is non-zero, and both of its callers (in `GameWorld_PostLoadSetup`)
  pass 0. The shared list that function reads (`0x803A4C00`) is never
  written by any code, and its count (`0x804D8238`) is only ever set to 0 by
  `RoomArc_ClearSharedList`. So furniture can never take its model parts from
  a shared archive in the retail game.

- **Control layout 0 (confirmed in the code and in an emulator).**
  `PlayerInput_FillDefaultConfig` (`80081098`) knows the layouts 0, 1 and 2.
  Layout 0 is layout 1 with the main stick and the C-stick swapped. Player
  message `0x24` sets the layout, and its senders (`ControllerScreen_Run`,
  `PauseMenu_Run`, `GameOptions_SendSettingToPlayer`) only pass 1 or 2.
  Sent by hand, layout 0 works, also in real catches in the Training Room.
  While a ghost is linked (`Player+0x11A0`), `Player_UpdateInput`
  (`800B2084`) adds both sticks' vectors with `PSVECAdd` and caps the
  strength at 1, so either stick pulls in every layout.

- **Title screen leftovers (files, and an emulator run for the second).**
  - The Japanese `res_titl.szp` holds `timg/begin.bti` (320x32, the words
    "FROM THE BEGINNING"). The layout `testtitl.blo` does not use it and the
    program has no such name. The USA archive does not have the picture.
  - The USA layout has a pane `mpc2` with alpha 0 at (174, 14), above the
    logo. `TitleScreen_Run` still shows and hides it every 430 frames. In the
    Japanese layout it is visible and makes the "a" of "Mansion" blink.

- **Player camera set 9 (code).** `PlayerCam_StaticData+0x38` holds 16
  parameter sets. No call of `PlayerCam_SelectParamSet` asks for set 9
  (466, 410, 781, 1335).

- **Luigi's fright levels (confirmed in the code and in an emulator).**
  The object at Player+`0x7E8` (`PlayerTimedMode_*`) has four modes with a
  duration, a factor on the maximum HP and a factor on the walking speed
  (`PlayerTimedModeTable_PlayerTypeRecords`, `80354B9C`). `LifeMeter_Update`
  turns the mode into the beat of the heart on the screen, with periods of
  60, 40, 30 and 20 frames. The mode only rises through
  `PlayerTimedMode_HandleEvent` (`8007CE04`) with event 0. Its only two
  callers, `Player_ApplyHitDamage` and `Player_HandleMessage`, both pass
  event 1, which resets it, and no data points to the function. The same is
  true of the Japanese version. So the heart always beats at the slowest speed.
  Called by hand, mode 2 works for its 300 frames. Modes 3 and 4 multiply the
  maximum HP by 0.7 and 0.5 on every frame (`Player_UpdateTimedMode`,
  `800B61C8`), which brings it to 0 and kills Luigi. No event leads to mode 3.

- **Frighten effect that is never created (confirmed in the code).** When a
  ghost starts its frighten action, `EnFrighten_StartFrighten` (`800D4AD0`)
  looks up a joint matrix, passes it to `Effect_EmitFrightenStub`
  (`80174670`) and stores the result as the action's effect with
  `EnThought_SetActionEffect`. The stub is two instructions long and always
  returns 0, so no effect is ever made. That call is the only reference to
  the stub anywhere in the code or data. The effect this call once created
  was removed, and the call was left in place.

- **Depth-of-field screen pass that is never switched on (confirmed in the
  code).** `MainGame_DrawNormal` calls `ScreenFx_DrawDepthOfField`
  (`8005E9EC`) every frame, but the function returns at once unless the word
  at `0x804D86B0` is non-zero. When it runs it copies the frame's depth and
  colour to textures, draws the colour copy at half size to blur it, and
  then draws a full-screen quad that picks between the sharp and the blurred
  picture by depth. The word is in `.sbss`, so it starts at 0. The read in
  this function is the only reference to it in all the code and data, and no
  code takes its address, so the pass never runs in the retail game.

  **Emulator check.** With the word set to 1 by a local memory patch, the
  pass ran (`Gfx2D_DrawTexQuad` ran only in this session) and the whole
  picture in the foyer was visibly blurred: an edge-strength measure over
  frames at the same point of the game fell to about a quarter of the
  normal value. The nearby player character was blurred too, so with the
  values the game leaves in place the pass does not keep anything sharp; we
  could not tell whether that is how it behaved on hardware or a
  difference in how the emulator copies depth.

- **Drain without pulling (confirmed in the code).** When the player does not
  pull away from the ghost, `VacLink_DrainEnemyHp` (`80081BCC`) tests the byte at
  `0x804D8C08`. If it were set, the ghost would lose 1 HP every 30 frames
  anyway. The byte is in `.sbss`, so it starts at 0, and that test is the only
  reference to it in the program.
- **Vacuum hose bulge that can never start (confirmed in the code).** The
  hose object keeps four bulge records (active flag, position, speed, size)
  that `KtKuda_UpdateBulges` moves along the hose. `KtKuda_StartBulge`
  (`80089FAC`) is the only code that activates one, and it returns at once
  when the speed it is given is zero or negative. Its only caller is the
  wrapper `KudaRig_StartHoseBulge` (`80077438`), which `Player_HandleMessage`
  calls in three places, next to a sound effect and a rumble pulse. All three
  pass a negative speed (-0.7, -1.0 and -0.7, read from the binary), so no
  bulge ever starts. The starter even has a branch for negative speeds, but
  it sits behind the first test and cannot be reached. Not checked: a store
  to the active flags through a computed pointer from outside the hose code.

- **The pianist's third quiz question (confirmed in both scripts).** `event03`
  picks a question with `<RAMDOMJMP>"case1""case2"`. A complete `case3`
  follows (`BGM` 4 = `PianistQuiz03`, message 25, choices 9 to 11, right
  answer `TRUE3` = "Totakeke's theme"), but no jump names it, and the case
  before it ends with a jump to `step2`, so the script cannot fall into it.
  In the Japanese version messages 9 to 11 and 25 are only the word `dummy`;
  the USA version has them written out.

## Kinds of hits nothing asks for

`Player_ApplyHitDamage` (`800B9124`) reads a kind 0 to 7 at message +0x20 and turns
2 to 7 into a pose. Kinds 2 (short flinch) and 4 (`TURI06_3`) have no sender: every
caller of `Player_SendMessage` / `Player_HandleMessage` with id 3 stores 3, 5 or 6 or
keeps the default 3; `EnAttackBase_HitKindMap` holds 6, 7, 5, 0; messages 0x28 and
0x2A, the status timer and `Player_UpdateDamageTiming` use 0, 1 or 3. The last entry
of the map (`mAttackType` 3, kind 0) is not used by any `.prm` file either. Sent by
hand in an emulator, both kinds work.

## Stretchy sheets (candidate)

`furnitureinfo` marks 13 pieces with `sheet_gum` = 1.

- **11 barrels in the Breaker Room have no sheet at all** (`sheet` = 0), so
  `FurnCtrl_SetupRoomCloths` gives them no cloth and the mark does nothing (confirmed in the code).
- **The other two are real sheets**, in the Projection Room (13) and the upstairs
  Washroom (42). Pulled for 45 frames beyond 0.8 x radius + 0.85 x stretch, such a
  sheet sends Luigi a hit of 5 HP instead of coming off
  (`KtNuno_UpdatePlayerHold`, `80090E18`). In an emulator he never got that far:
  571 of 576 units in room 13, about 475 of 563 in room 42. With the stretch
  lowered by hand the hit works. Another angle may still reach it.

## A misplaced wall sheet (tested)

`furnitureinfo` rows 285 and 294 belong to the Storage Room (14) and have `sheet` = 9 but no model name.
Row 294, at (2215, 250, -3845), is in use: it is the poster over the second button. It can only be reached
once flag 41 has moved the wall, because the floor in front of it does not exist before.
Row 285 has the same y and z but x = 215, with move type 37 and no flag. In an emulator the game builds its cloth
at x 140 to 290, z -3840, behind the back wall of the Projection Room (13), where Luigi stops at z -3715.
A missing digit would explain it, but that is a guess.

## Other misplaced furniture in the mansion (tested)

All positions in the map 2 tables were compared with the box of their `room_no` (`MapData_Map2RoomRecords` `803021A0`). Rows are counted from 0.
In the Japanese table, rows 316 and 575 are 317 and 576; the values are the same.

- **Row 575, upstairs Washroom (42), a wall picture with `counter` 124.** x is 1990, in hallway 43. Its neighbour, row 574, and the pair downstairs
  (rows 331 and 332) are at x -2190 to -1995 on the same wall. In an emulator the other three show line 124 when Luigi searches them, this one nothing.
  With x set to -1990 in memory, in both the search box and the furniture object (with the room word of row 574), it shows line 124 as well.
  With only the box corrected the search finds the piece, but `Furniture_UpdateEventOnly` (`80032284`) does nothing while the piece's room is not visible.
- **Row 88, a second `papa17_2` (toilet roll) of the downstairs Washroom (17)** at (-241, 19, -436), in the Foyer. The object exists only while
  the Washroom is loaded, and then the Foyer is not visible.
- **Row 141, a fourth `a_tree_1` of the Courtyard (23)** at (-2052, 420, -7300), outside every room box. The object is made with room -1 and not marked visible.
- **Row 316, no model, room 0,** at (-956, 551, -3326) in the Anteroom (39). `move_level` 5, size 100 x 100 x 100, `counter` 1. No use found.

## Dummy models of cloth-only furniture (counted)

Four `furnitureinfo` rows of map 2 name a model but show only their cloth (`sheet`). The model is a placeholder far outside the map: `o_e1` (row 134, Conservatory) and
`ot` (row 258, Butler's Room) are one 10 x 10 square, `onuno` (rows 538 and 539, Tea Room) is a single point. They lie about 25,300, 6,000 and 31,700 units from
their pieces. 16 other cloth rows simply have no model name.

## Debug features

### Hidden crash screen (confirmed, reachable in retail)

At boot the game registers `CrashScreen_Callback` (`80005898`) as its crash callback
(`0x80005BB8`, passed to `JUTException_SetUserCallback`). After a crash the callback:

1. waits about 3 seconds;
2. loops every 50 ms, feeding the pad's newly pressed buttons to a sequence
   matcher (`CrashScreen_CheckButtonSequence` (`8000AEF8`), initialised by `CrashScreen_InitButtonSequence` (`8000AED8`));
3. once the sequence is entered, leaves the loop and draws a crash screen,
   starting with the program build date `Sep 24 2001` / `14:49:49` (strings at
   `0x80218158`/`0x80218164`, format `%s %s`) via `JUTDirectPrint_PrintfBoxed`.

The sequence is a zero-terminated table at `0x80218138`:
`0x0400 0x0400 0x0800 0x0800 0x0100 0x0200 0x0004`, which is
**X, X, Y, Y, A, B, D-pad Down** in the standard GameCube pad bit layout.
A wrong button resets the match, and completing the sequence toggles the
state, so entering it twice hides the screen again.

**Emulator check.** We forced a crash at the title screen with our own patch:
a load from `0xDEAD0000` at `SceneTitle_Update` (`8000EDEC`), with MMU emulation on. With the
sequence entered, the JIT compiled the blocks after the wait loop
(`0x80005A20`, `0x80005A44`, ...) and the matcher's match path (`0x8000AF48`).
In a control run without the sequence, none of those blocks ran.

### Three more button codes (confirmed never read)

`StaticInit_ButtonToggles` (`8000AFA8`) runs at start-up and fills three 0x18-byte records
(`ButtonToggles_Unused`, `803A3A98`). They have the layout that
`CrashScreen_CheckButtonSequence` works on: a list of buttons, how far the player
has got, and an on/off state. The lists are in `ButtonToggles_StaticData` at `0x8021DA98`:

| List | Values | Buttons |
|---|---|---|
| 1 | `0x40 0x20 0x40 0x20` | L, R, L, R |
| 2 | `0x08 0x08 0x04 0x04` | D-pad Up, Up, Down, Down |
| 3 | `0x01 0x01 0x02 0x02` | D-pad Left, Left, Right, Right |

No other code refers to the records, so entering the codes does nothing. What they
switched on is not known. The Japanese build has the same function and lists.

### Player debug overlays (confirmed never enabled)

`Player_DrawPass` (`800B172C`) (a draw routine for the object built by `Player_Ctor`) has three
debug branches. Each is gated by state that no code in the retail build ever
turns on.

| Gate | Draws | Evidence |
|---|---|---|
| bit `0x08` of the u16 at `+0x1324` (`0x800B17E4`) | text overlay, see below | `+0x1324` is set to `0x14` at creation (`0x800ADED8`); the only other writes toggle (`0x800B3158`) or clear (`0x800B76FC`) bit `0x20`. Bit `0x08` is never set. |
| bit `0x40` of the same field (`0x800B17CC`) | calls `FurnCtrl_DebugDrawBoxes` on the object at `+0x7D0` | bit `0x40` is never set either |
| `+0x1328` > 0 (`0x800B1794`) | a loop over `+0x1328` entries | `+0x1328` is written only once, as 0 (`0x800ADEE4`) |

The text overlay prints four counters with Japanese labels from the string
pool at `0x80359A68`, each formatted with `sprintf` (`sprintf`) and drawn
by `SysText_PrintAt`:

| Label (format) | Meaning | Source field |
|---|---|---|
| `ホコリ %dmg` | dust, milligrams | `+0x11D8` |
| `れいき %dcc` | "reiki", spirit energy, cubic centimetres | `+0x11DC` |
| `みず %dml` | water, millilitres | `+0x11E0` |
| `ハート %d` | heart | `+0x12F0` |

Below them it tallies the type ids stored at `+0x11F0` (count at `+0x11EC`)
and prints `%s %d` for each of the 381 types with a nonzero count, taking the
name from the object-type table (`docs/object_table.md`). With the branch
forced open in Dolphin, the four counters appear at the top left in the foyer
(all zero at the start of a new game), matching this reading of the code.

### Bowser forced fire-breath switch (confirmed never set)

Nine of Bowser's state functions (`KtEnKoopa_ExecWalk_S03`, `_S10`, `_S11`,
`KtEnKoopa_ExecJumpEd`, `KtEnKoopa_ExecireEnd`, `KtEnKoopa_ExecomThrw`,
`KtEnKoopa_ExecKubiSet_S16`, `KtEnKoopa_ExecKubiRot` and the helper at
`800A4388`) read the byte at `0x804D8C20`. When it is non-zero they call
`EnemyStrategy_SetNextState` with state `0xC`, the start of the fire-breath
attack (`KtEnKoopa_EnterireSt`), overriding whatever the state would have
chosen. The byte is in `.sbss`, all nine accesses are reads, and no code
stores to it or takes its address, so the switch is never on in the retail
game. It looks like a developer switch for testing the fire attack.

### "Show everything" switch in the lists (confirmed never set)

Byte 0 of the list screen object. When it is not 0, `ListScreen_Run` shows all
22 portrait ghosts and the three element medals, and lets every ghost card be
opened. `ListScreen_LoadArchive` clears it whenever the list opens. No other
function reaches the object: `ListScreen_Instance` is only used by
`ListScreen_Create`, `ListScreen_Update`, `ListScreen_Draw` and
`ListScreen_Destroy`. Setting the byte in an emulator with a local memory patch
showed that it still works.

### Manual shadow-light control (confirmed never enabled)

The object that aims the light for the shadow pass (`LightEyeCtrl_UpdateNormal`,
`80028CF0`) has a manual mode: when the byte at `0x804D82F0` is 1 and a pad
button is held, other pad buttons change the light's pitch and yaw by 0x100
per frame, and a helper object that marks the light target is shown
(`LightEyeTarget_Update`, `80029338`). The byte is in `.sbss`. Its only
references are one store of 0 in `LightEyeCtrl_Init` and two reads, and no
code takes its address, so the mode is never on in the retail game. Setting
the byte in the emulator while holding a pad button and moving the stick
showed no marker and no change in which functions ran, so the mode is not
confirmed at run time (the button the code tests may not be the one we
held). A second
word next to this feature, `0x804D815C`, is read once (it would make the
helper follow the camera's look-at point instead of the light target) and is
never written.

### Minigame generator "open every gate" switch (confirmed never set)

`AGeMinigame1_ExecPickSpawnPoints` (`80111FE0`), a state of the generator
class `AGeMinigame1`, reads the byte at `0x804D8CD0` twice. Normally it calls
`AGeMinigame1_OpenGate` only for the spawn points it has just picked. When
the byte is non-zero it calls it for every spawn point instead, and skips the
call for the picked ones. The byte is in `.sbss`. Those two reads are its
only references: there is no store, no code takes its address, and the
address does not appear in any data section. So the switch is never on in
the retail game. Not checked: a write through a pointer computed at run
time.

### HUD test switch (likely dead)

`MsgWindow_Render` (`800433B4`) tests the byte at `0x804D854A` (`0x8004381C`) and, if it is
nonzero, draws extra HUD elements. No instruction stores to that byte, and
the only nearby indexed store (`0x80043D10`) writes into the 8-byte array at
`0x804D8540`.

**Emulator check.** We set the byte in Dolphin with a local memory patch. The
HUD test then drew a row of character portrait icons (Luigi, Boo, Bowser,
Mario, Toad and others) across translucent coloured panels at the top of the
screen. In the same session, forcing the bit-`0x40` branch above showed
translucent orange boxes over the examinable furniture in the foyer (lamp,
curtains, door).

Functions that ran only in these debug sessions, and never in normal play
from boot to the first room: `SysText_PrintAt` (overlay text at x,y),
`SysText_Print`, `HudTex_EmitQuadVtxColors`, `HudTex_DrawQuadVtxColors`, `HudTexture_DrawAt`, `HudTexture_DrawVtxColors`,
`FurnCtrl_DebugDrawBoxes` (the scan-box drawer), `DebugDraw_SetupColor`, `DebugDraw_CubeMtx`,
`DebugDraw_MtxAxes`, `Mtx_ApplyScale`, `Mtx_ApplyUniformScale`, plus library text and GX code
(`J2DPrint_PrintImpl`, `J2DPrint_Print`, `J2DPrint_DoEscapeCode`, `JUTResFont_DrawChar`, ...,
`strncat`, `strtol`). These are mostly debug draw paths.

### Play-time windows for events (confirmed never used)

An `eventinfo` row can limit its event to a part of the play time.
`Event_ApplyInfo` (`0x8002B534`) copies the window into the event (`+0x30`
start, `+0x34` end, in minutes) and sets flag `0x80` when either is non-zero,
and `EventMgr_Update` (`0x8002B7BC`) asks `Event_CheckPlayTimeWindow`
(`0x8002BBC4`), which compares it with `PlayTime_Hours * 60 +
PlayTime_Minutes`, before it starts any event. The columns `EventTime` to
`EventTime4` are 0 in every row of every map on the USA disc, so the check
always passes.

### Event script commands no script uses

The event interpreter knows 131 tags (`docs/event_scripts.md`). These are
never used by any of the 99 scripts on the disc:

- `SAY`, the only command that would show script text directly (the rest of
  its line) instead of a line from the message file;
- `HPMAX`, `CAMERAWAIT`, `KEYUNLOCK`, `LIGHT`, `PATHLIGHT`, `PATHLIGHTEND`,
  `BODYON`, `REPLACE`, `TITLE`, `LUIGELTOFF`, and the top-level form of `HP`;
- `BEAMON` and `BEAMOFF`, which are in the name table but have no handler at
  all.

Script text that is never reached: in `event49` two `<RANDUMJMP>` tags (a
misspelling the interpreter does not know) sit after the script's first
`<END>`; `event37` and `event67` have text after their last `<END>`; 90 lines
across the scripts were disabled by deleting their `<`. `event53` asks for
message lines 140-143, past the end of its 140-line message file.

### Three search lines no furniture uses (confirmed)

`event77` shows a line of `message77.csv` for the furniture Luigi searches; the
number comes from `counter` in `furnitureinfo`. Counted over the four maps with
furniture, no piece reaches message lines 29, 51 and 112 (from 0): something that
looks recently used, something that stands motionless, and doors that are meant
to open. Line 51 cannot be shown at all, since label 51 ends the event at once.
Labels 18, 19, 29, 48, 112, 122, 125 and 126 are not used by any piece, but
all of them except 29 and 112 show a line that another label also shows.

## Unused data tables in `main.dol`

- **Two character collision definitions that no character uses.** A
  collision definition is a 0x14-byte record (shape count and sphere list,
  then two optional blocks) that the game finds through two pointer tables,
  `CharColDef_ByChar` (262 entries) and `CharColDef_ByObjType` (382
  entries). Two complete definitions, at `0x80216888` and `0x802171A0` in
  `.rodata`, are in neither table, and no 32-bit word anywhere in `main.dol`
  holds either address. Each has one sphere (radius 100 and 55) and one
  cylinder block. They sit among the per-character definitions, so they look
  like definitions for characters that were dropped from the tables. Which
  characters is not known: the records carry no name.
- **A float table copied into every unit and read by none.** The data of
  each ghost strategy unit starts with the same 14 floats (seven 1.0, then
  0.95, 0.9, 0.85, 1, 0.9, 0.75, 0.3), or a 6- or 8-float form of it. In
  the 36 strategy units and the hand-named units that were checked, every
  access through the unit's base address uses an offset past this header;
  no function reads the floats. It looks like a constant table defined in
  a shared header and never used.

### Scene list entries nothing plays (confirmed)

17 of the 78 records in `Demo_Table` (`80373AA4`) are out of reach:

- Records 1, 2 and 62 to 75 have no name. Each plays a single cut of a longer
  scene: the two cuts of `donyu`, the Game Boy Horror cuts and the seven cuts of
  the opening.
- Record 77, `gameboy`, has a name that no event script uses.

`Demo_Play` has three callers: `Demo_PlayByName` for scripts,
`Demo_PlayDoorDemoByVariant` for records 3 to 58, and `SceneOpening_PlayDemo`,
which only gets 0 or 76 from `SceneOpening_Init`.

## Unused text in `main.dol`

Translations and addresses are in `docs/japanese_text.md`.

- **Font test (confirmed dead in USA):** `FontTest_Draw` draws 12 rows of kana
  and kanji only when the u16 at `0x804D8488` is nonzero, and nothing writes
  that value. A second set of sample strings after its pointer table
  (`０１２３日本語サンプルです。`, `alphabet 123`, ...) is not referenced at all.
- **Japanese "Controller 1 is not connected" (confirmed unreferenced):**
  two strings at `0x80306454`/`0x80306468`. The USA build has no English
  version of this message.
- **`パラメータファイル(*.prm)` ("Parameter file (*.prm)") (confirmed
  unreferenced):** a PC file-dialog filter left in the data after
  `__vt__6Player`.

## Fireplaces placed by a map row (read in code)

`PEFirepMgr_CreateForTool` (`8016DDA4`) starts a fireplace fire for every map
row named `burn`. No table on the disc has such a row. All big fires come from
`elfire` rows in `generatorinfo` instead (`khGenElFire_ExecSetupFire`).

## A watcher's "fall chandelier" action (confirmed)

`EnDoActionSet_GetByType` (`800E0E88`) turns the `do_type` of an `observerinfo`
row into an action. Number 8 is `EnFallChandelier`. No row of map 2 has it, and
`EnFallChandelier_EnterState` (`800E0C28`) only calls an empty function
(`80035748`) in the furniture code. The Foyer's chandelier falls by its own code
instead (`Furniture_UpdateHangingSwingThenFall`, `800354D0`). It also has an item
(`item_table` 11, always money) that falls out when it leans far enough, but the
vacuum did not reach it from anywhere we tried.

## Pull-in kinds nothing asks for (read in code)

`SuctionWarp_Start` (`8013DCD8`) takes a kind number. Its callers pass only
0 and 1 (`EnThought_UpdateVacLink`: random, always 1 for Boos), 2 (Luigi,
`Player_HandleMessage` message 0x2B) and 120 and 123 (cue type 16 in
`AEnKi_FxCueTableKisentak` / `AEnKi_FxCueTableEdsentak`, passed on by
`EvtActors_StartGhostSpawns`). Kinds 3 to 10, 121 and 122 have code or
parameters but no caller. Kinds 5 and 9 start with length 0 and grow; kind 6
is turned into 5 at the start.

## A second search: models, paths, settings and text

"Code" evidence was read in `main.dol`, "data" in the files, and "inferred" marks our conclusions. The search covered every function,
every string of `main.dol`, every table of every map and all 99 event scripts. One item was tried in an emulator: with `kuma24` written over
`moku24` in the furniture table of map 2, the teddy bear stood in the Nursery.

### Models and pictures

#### Files no code or data refers to (add to the table)

The eight format strings that build paths are `/Event/event%02d.szp`,
`/Nakamura/up%s`, `/param/ctp/%s.prm`, `/param/th/EnItem_%s.prm`,
`/param/th/EnHeartItem_%s.prm`, `%s%d.szp`, `escape_%d` and `gate%d`. None can
make one of these names.

| Path | Status | What it is (looked at) |
|---|---|---|
| `Iwamoto/map2/gidemap.szp` (232,480 bytes, 21 June 2001) | confirmed unreferenced | An older map for the Game Boy Horror. The game uses `guidemap.szp` in the archive inside `main.dol`. The old one marks Luigi with a small armless doll of him instead of his head, has plain grey doors without keyholes, one key model instead of five, and a mansion model with 183 parts instead of 188; the block at the back of the building is missing. |
| `model/elh.szp` (19 June 2001) | confirmed unreferenced | A white, headless creature with long arms ending in points. Six animations: `taiki` (wait), `tojo` (appear), `attack`, `damage`, `idol`, `idor` (probably move left and right). No textures. |
| `Map/map5.szp:map5/j3d_effect/d49_elhcore`, `d50_ehlcorew`, `d51_elhcorei` | confirmed unreferenced | Three glowing balls with lightning inside: brown, blue and icy white. Map 5 itself is never loaded, and `core_ef` is in no string. With `elh_fire_a/b` and `elh_ice_a/b` (already listed) they suggest that the creature had a core and came in element forms (inferred). |
| `model/net01.szp` (26 April 2001) | confirmed unreferenced | A torn cobweb, one still key. |
| `model/beam.szp` (26 March 2001) | confirmed unreferenced | A flat turquoise glow, keys `deru` (appear) and `fuyuu` (float). |
| `Map/map3.szp:map3/j3d_effect/d45_doki_b` | confirmed unreferenced | A purple heart. Only `doki_a` is named in the code. |
| `Kawano/res_kwnx.szp` (5 April 2001) | confirmed unreferenced | One picture, `hand1.bti`: a white hand, 128 x 208. Another `hand1.bti` is in `Game/game.szp`; no code string or layout names it in either version. |
| `Nakamura/up/bg.bti`, `bg_kupa.bti` | confirmed unreferenced | A grey stone wall and a purple cloth pattern, textures of the close-up backgrounds. |
| `Nakamura/up/up_kabe.mdl`, `up_kupa.mdl` | confirmed unreferenced | Older close-up backgrounds. The game takes both from `gallery.bin` (`/misc/up_kabe.mdl`, `/misc/up_kupa.mdl`). The loose Bowser wall is larger (59,456 against 35,564 bytes), with a carved head above and a rail below. |
| `Kawano/ENGLISH/res_slct.szp`: `e_tx_erased_2a`, `2b`, `3a`, `3b` | confirmed unreferenced | "File 2 is corrupted. It must be erased." and the same for file 3, each with its shadow. The screen layouts name only `e_tx_erased_1a/1b` ("Your saved data was corrupted. It has been erased."). USA disc only. |
| `kawano/dmman/m_window3.bti` | confirmed unreferenced | A speech bubble with its tail on the right. The code names `m_window2`, `4` and `5`. |
| `Kawano/res_acnt.szp`, `res_cont.szp`, `res_aaa1`-`4.szp`, `Game/game.szp` | confirmed unreferenced in USA | Japanese copies next to the ones in `Kawano/ENGLISH/` and `game_usa.szp` that the USA program names. |

#### Four characters without a type number (confirmed)

`CharArc_Table` has 262 character archives. Code reaches them through
`ObjType_GetId`, which reads the id column of `ObjType_Table` (381 types). Four
ids are in no row: 54 `kibako01` (a wooden crate), 81 `bottle01` (a wine
bottle), 112 `flag` (a pole with a white flag) and 129 `shadow`.

`shadow.szp` (13 July 2001) is a complete enemy: a purple shadow with a huge
mouth, nine animations (appear, wait, attack, laugh, struggle, shock, annoyed,
sucked in, vanish), five sound lists and hit timing for the attack. The shadows
the game uses are other models (`bshadow`, `bshadow2`, `bfire`).

#### 21 ghosts for the painting machine (table confirmed; candidate as a whole)

In event 2 the Professor turns caught ghosts into paintings.
`EvtActors_PortraitEntries` (`8036E52C`, 24 records of 0x18 bytes) gives for each
ghost a floating soul (`obasoul1`), the figure for the machine, the painting in
three grades (`obaNNg1`-`g3`) and a number 0 or 1. The first 22 records all have
`oba01n` as the figure, a plain blue drop with two yellow eyes. Only King Boo
(`oba23n`) and the last record, Mario (`oba00n`), have their own.

But the disc holds `model/oba02n.szp` to `oba22n.szp` (382,624 bytes): the
matching stretched figure of each ghost. The numbers follow the order of
`PortraitGhost_ObjTypes` (`80338580`): 02 Lydia, 03 Chauncey, 04 the Whirlindas ...
21 the three soldiers, 22 Sir Weston. The pictures of all 21 agree with that.
Number 01 is Neville's place, so he is the only one without a figure of his own.
All have the same three animations `kinuno0`-`2`. Their types (100, 289, 293 and so
on in steps of 4 to 365) are in no map table, script or spawn call found. The
Japanese table and files are the same.

#### 45 pieces of furniture in room archives (confirmed)

`RoomArc_LoadAnms` is the only caller of `RoomArc_AddBin`. For each
`furnitureinfo` row of the room it asks for `/` + `dmd_name` + `.bin`; the room
shell is always `/room.bin`. So a model without a row in its own room cannot be
loaded. 45 of 555 models are like that (840,608 bytes):

| Room | Models |
|---|---|
| 0 Butler's Room | `ozou` (blank square) |
| 3 | `pic10` |
| 4 Mirror Room | `oisu` (armchair), `otuku` (round table) |
| 7, 30 hallways | `room.` (file name `room..bin`): a second copy of the hallway itself |
| 10 Ball Room | `gakub12` (flower picture) |
| 11 Boneyard | `a_kui_1` (post) |
| 12 Billiards Room | `isu12_1` (striped armchair), `desk35_2` (table), `gakub01` (picture; used in Japan) |
| 13 Projection Room | `chiku` (gramophone, with two animations) |
| 17 | `pic10` |
| 20 | `tana` (green shelf with bottles, two animations) |
| 24 Nursery | `kuma24` (teddy bear), `bat` (a stick with purple flowers) |
| 25 The Twins' Room | `tak25` (toy truck with trailer) |
| 28 Guest Room (two archives) | `lamp1` (bedside table with lamp, two animations) |
| 29, 30 | `tubo30_1`; `chest` (two animations) |
| 33 Master Bedroom | `bednul` (blank square), `pic33_1`, `pic33_2` |
| 34 Study | `hasi34_1` (ladder), `pic34_1`, `pic34_2` (empty frames) |
| 36 Sealed Room | `tubo36` (golden pot) |
| 37 | `a_plan_2`, `a_plan_4` (plants; the used ones are `a_plant_*`) |
| 42 Washroom | `bank42` (toilet), `pic42` (painting with eyes in the dark), `tana42` (cabinet) |
| 50 Telephone Room | `trick` (wooden board, two animations) |
| 55 Ceramics Studio | `oisu1` to `oisu4` (jars standing on stools), `otubo9` (red jar) |
| 59 Balcony | `o_two5` (two flower pots) |
| 61 Cold Storage | `a_ligh_2` (round lamp covered in ice) |
| 65, 66, 67 | `break` (the breaker, in the wrong room, two animations); `a_boar_1`, `a_wate_1`; `b1_c_67` |

One more leftover: the row of
the chandelier `syan45` (room 45, Bathroom) names a model its archive lacks. What
the game does with that row was not traced.

#### 67 animations with no motion number (confirmed for the tables)

An animation is reached through `MotionTbl_ByObjType` (motion number to key
number), or, for Luigi, through the key lists in `PlayerOverlayAnimParams_*`, or
directly in `Event06_UpdateModels` (keys 4-7 of `dmario`, keys 0 and 1 of `dkoppa`). Of
1,373 animations, 67 in 32 archives of characters with a type are in none of
these. Same list in Japan. The ones that look like something:

| Character | Animations |
|---|---|
| Professor E. Gadd (`lohakase`) | `run`, `walk01`, `walk02` |
| Mr. Luggs (`eater`) | `attack02`, `fly01`, `wait01b`-`d`, `wait02` |
| Sir Weston (`snowman`, file `yukiyama`) | `damage`, `frafra` (dizzy), `taore` (fall), `okiru` (get up) |
| Chauncey (`baby`) | `futtobi`, `ressei`, `sakki`, `yuusei` (sent flying, at a disadvantage, menace, at an advantage) |
| Mario's playable model (`bmario`) | `tel_st`, `tel_lp`, `tel_ed` (telephone), `lokgb_st`, `lokgb_lp`, `lokgb_ed` (look at the Game Boy), `nod_01`, `think_01`, `ldr_wt_e` |
| Slim Bankshot (`hustler`) | `chance`, `nigeru01`, `wait01` |
| Henry and Orville (`boy`) | `fuyuu`, `kuyasii`, `noru2`, `noru3` (two more ways to sit in a toy) |
| Miss Petunia (`fat`), Lydia (`mother`), Neville (`father`) | `hide`; `poze`; `ou` |
| others | `warau` (laugh) for the Purple Puncher and Flash (`obake02`), `kuyasi` (`heypo`), `wait` and `kieru` (`tenjyo`), `kamae` (`dancer2`), `biribiri` (electric shock) for the hearts, King Boo, the Boos and Bowser's body, and older copies of demo keys |

An animation that has a motion number is not proven to be played.

Eighteen archives, among them `luige`, `vhead`, `heart` and `bone`, are loaded from inside `Game/game_usa.szp` (`Game/game.szp` in Japan), not from
`/model`. The key numbers fit those copies only.

Tested in an emulator: with one entry of a character's motion table pointed at the unused key, the game plays it. Done for `eater`, `yukiyama`, `fat`, `father`,
`mother`, `hustler`, `boy`, `dancer2` and `lohakase`; what they show is in [Movements nobody sees](../wiki/Movements-Nobody-Sees.md). Creating `baby` this way made the game hang.

#### Types nothing was found to create (candidate)

No table row, script text or constant in the 98 spawn calls: `kinopio2`, `boy2`,
`ball1`, `ball2` (a round blue monster with a wide mouth), `telesa1`, `rat2`,
`ibookb`, `okeito1` (a pink wool ball), `eldoor03`-`06` and `oba02n`-`oba22n`
(above). `boy2` and `ibookb` are still tested for in `AEnTwins_EnterInit` and
`AEnBeam2_EnterInitKind`. A number read from memory would not show.

### The map tables

#### 186 of the mansion's 355 paths (confirmed)

A path is always fetched with `Mission_GetPathResource` (`800B9EE4`). The names
come from: the column `path_name`, `railinfo` rows with `use` 1 and their `next`,
the constant `eskul_01`, and `escape_%d`. 186 paths in `Map/map2.szp` match none
of these and appear in no script or table. The same 186 are on the Japanese disc.
`hustler` and `mother` are probably unused as well (their names only match other
strings).

| Paths | Where they run |
|---|---|
| `kedama0`-`25`, `kdm0` (*kedama* = ball of fluff) | from Nana's Room (46) through hallways 44, 43, 26, 64, 31, 19 into the Tea Room (47), Observatory (41) and Washroom (42); up to 51 points. Her three wool balls use only `kdm1`-`kdm3`, inside room 46 |
| `situji0`-`25` | the butler: rooms 0, 5, 6, 7, 18, 53. He uses `s0`-`s7` |
| `dance0`-`15` | Ball Room |
| `waiter_01`-`03`, `w1_5`, `w1_6`, `w2_7`, `spline6`, `spline6_2` | Dining Room |
| `heypo_60_4`-`12`, `poo_60_1`, `001`, `hasigo4`, `obake_60_2`, `_3` | Roof (60) |
| `heypo_01`-`04`, `heypo_10_4` | Ball Room |
| `everytime_hide`, `everytime_hide01`-`04` | Kitchen 8 (two), rooms 0, 11, 17 |
| `sudden_01`-`05` | rooms 53, 9, 18, 8, 9 |
| `bdemo`, `bfire0`, `skul_01`, `skul_02`, `skul_16_3` | Graveyard |
| `bshadow_1`, `fire0` | Secret Altar (70), 10 points each |
| `goldrat10`, `goldrat_1` | Safari Room (52): an eleventh gold mouse path; rooms 49/54 |
| `baby_weapon`, `ball_01`, `telesa_03` / `jemini_box`, `ball_02` | Nursery / The Twins' Room |
| `hustler_01`, `hustler_02`, `poo_02` | Hidden Room 1, Billiards Room |
| `excape_62` | an old copy of `escape_62` with a misspelt name |

That the wool balls were to roll through the hallways, or that the butler walked
more, is inferred from names and places only.

Other maps: map 3 `kakure1`, `mg_path`, `spline1`, `spline2`; map 13 `bfire1`,
`bshadow0`; map 6 all seven (`test0`-`6`).

- **Curves that nothing draws.** 43 path tables store handles for curves
  (`pnt1_*`, `pnt2_*`). `ToolData_InterpolatePnt0Path` goes in straight lines and
  no code asks for those columns. Only `spline5` of map 0 would look different.

#### Tables and columns no code asks for (confirmed)

Column names reach the code through `Jmp_HashName` and the `ToolData_Get*`
functions; every call was resolved.

- **Tables:** `groupinfo` and `soundgroupinfo` in every map (`itemtable` is
  already listed). `groupinfo` is the scene tree of the map tool.
- **`scale_y`, `scale_z`** in all tables. `scale_x` is read only from `objinfo`
  (chandeliers). One furniture row has a `scale_z` of 3.75 without effect.
- **`HealValue`** in `iteminfotable`: 10, 20 and 50 for the small, medium and
  large heart. The code does not ask for it. (The column name was found by its
  hash and fits the values.)
- **`railinfo`:** `no`, `num_pnt`, `type`, `closed`. **`observerinfo`:** the
  always empty 0x0402C96. **Path tables:** `id`, 0x061DCB2, 0x0D9B7C6, 0x0809B31.
- **`ignore_pointer`:** `MapColQuery_GetFloorHeightIgnPtr` hashes the name and
  drops the result; the column is 0 everywhere.

### Settings (`.prm`)

Checked by running the start-up code of all 52 parameter sets on paper (constant
propagation) and comparing names, types and defaults with the 189 files.

- **Spooky's settings are in the wrong folder (confirmed).** `AEnDog_Ctor` loads
  `/param/AEnDog.prm`. The file on both discs is `param/th/AEnDog.prm`, so the
  values in the program stay. 24 of 25 are the same. The other one is
  `sClinchValue`: 5 in the file, 10 in the program. `AEnDog_OnPlayerContact` sends
  it to Luigi as the hold counter, the one that is 5 for the Grabbing Ghosts. Measured in an emulator: ten flicks
  of the stick with the 10, five when it is changed to 5.
- **`param/th/SaEnAtBodyPress.prm` (confirmed):** no string has its path. It asks
  for a damage of 30.
- **Seven files for characters that do not exist (confirmed):** `heypo9`,
  `heypo10`, `iyapoo21` to `iyapoo25` in `param/ctp/`. The loader puts the names of
  the object types into `/param/ctp/%s.prm`, and no type has these names.
- **Entries the program does not know (confirmed).** They are skipped when the file
  is read: `mFrightenLevel` (28 files; 1 in 25, 0 in three), `mAttackPattern2` (6 files,
  always 4), `mHasCoin` (4 files, 0), `mFlag` (10 files), `mKiryuCount` and `mNumGround`
  in `ctp/heymask` and `ctp/heymask2`, `sCallSoundY` in `EnKey`, and `sFirstDir`,
  `sReflectWall`, `sReflectFloor` in `EnThrowUpMask`. That last file lacks `sFriction`
  and `sReflect`, which the program has in their place.
- **Registered, loaded, never read (confirmed):** Spooky's `sHowlHome`,
  `sClinchPhase`, `sClinchOmega`, `sFloorRef`, `sPower`; `sCountWin` of `AEnFamily`.
  All 26 settings of the common enemy set (`EnemyParam`) are read, and so are all settings of the sets that code
  reaches through a pointer: trees, elements, spears, the pair dance and the Clockwork Soldiers.
- **The Ghost Guys' masks have two sets of settings (confirmed).** `ctp/heymask` and `ctp/heymask2` ask for a
  `mKiryuCount` of 30 and an `mFlag` of 1, which nobody reads. The game uses `th/EnHeyMask.prm` with 20 and 2.

### Text

Message lines no script shows (USA; `<SPEAK>` and `<CHOICE>` of all scripts).
Line numbers start at 0. `event26` and the lines already in this file are left out.

| Event | Line | Text |
|---|---|---|
| 1 | 0, 1, 8 | "Aaahhhh!", "... Ugh!", "Waggawaggawagga!" ("dummy" in Japan) |
| 8 | 19, 20, 31 | "Please tell me!", "All right then! I see! I'll tell you all about it!", "Oh, and...by the way..." ("dummy" in Japan) |
| 85 | 6 | "Go, loser!!!!" (Japan: "そーれ！", "Here goes!") |
| 85 | 15-17, 20-22, 25-27 | three more versions of the short speech ("Hello there, pinhead...", "clod", "ninny"). They are shown by the cases `a1` to `a3` and `b1` to `b3`, but every `COUNTJMP` goes to `a0` or `b0`; a note at the top says the others are not used. All four versions are the same in Japan |
| 11, 42, 80 (Japan only) | 0 | "・・・イ・・ジ・・ん・・", broken pieces of Luigi's name |

`event53` also has labels for a group 35, four lines that were never written.

### Sound

- **Japan: sound 0x4985 (confirmed).** The recordings of this sound of Sir Weston's are on the Japanese disc, but the number is in no file (all 820 searched, `.szp`
  unpacked) and not in the program. Two games of his fight there never started it. The USA version plays it once, in `event89`
  ([script list](version_differences.md#event-scripts-one-by-one)).
- **Both: sound 0x4971 in `dancer`'s `kamae1` (confirmed).** `kamae1.bas` is damaged: the words are shifted, the sound number reads 0x31000000 and the pitch 0. The game asks for that number on
  every frame of the figure and gets entry 0 of the sound table at pitch 0. The intended 0x4971 is
  only in two more lists, `iyaiya` and `iyaiya_bup`, and the dancers have no such movement, so nothing plays it.
- **Both: 26 `.bas` files no movement uses (confirmed).** `KeyLink_ByChar` links a `.bas` to the key animation of the same name; these have no such key and are not in
  the cue tables of `AEnKi_GetFxCueTable` either (which cover the oddly named files of the `ki*` and `ed*` machine parts, `dluige02` and `dmario`; those do play):
  `baby/okiru2`; `dancer/iyaiya` and `biribiri_bup`, `chankama_bup`, `iyaiya_bup`, `kieru_bup`; `gaka/yorokobu`; ten `kopahead/*_bup`; `obaasan/biribir`;
  `obake04/kinko_`, `kinko_b`, `ororo`; `situji/kamaeru`, `kougeki`, `kyoro`, `tyakasu`; `yukiyama/kieru_bup`. Sounds 0x4971, 0x48D7 (`obake04`) and 0x499B (`situji/kyoro`)
  are asked for nowhere else.
- **Both: two entries of `obake04` after the end of the movement (confirmed).** `fuyu` lasts 30 frames and has 0x48D0 at 35.1; `tyakasu` lasts 12 and has a second 0x48D2 at 16.2.
- **Two of three scene presets (confirmed).** `AudioSys_ResetForScene` picks the
  number of voices and the echo settings by a scene number. Both callers of
  `Sound_ResetForScene` pass 0, so voice table entries 1 and 2 and the second echo
  preset of `JaiInit.aaf` are not used. Layout: formats.md.

## Leftovers of the clock and small values

- **Hidden mansion clock (confirmed).** `HudTimer_Create` (`80044420`), `HudTimer_LoadTextures` (`800444A4`), `HudTimer_Update` (`8004463C`)
  and `HudTimer_Draw` (`80044C4C`) load `/kawano/newtime/` (`ntime.bti` "AM", `ncolon.bti` ":", `ntime_w.bti` a frame of 16 pieces,
  `nt_w0`..`nt_w15` one lit piece each) and prepare `PlayTime_Hours`:`PlayTime_Minutes` each frame. The draw needs `GameHud_Mode` (`804D846C`) == 1.
  Every store to that word writes 3 or 4 (`GameHud_LoadGbhTextures`, `GameHud_SetModeForDemoBegin` `8003EA78`,
  `GameHud_SetModeForDemoPlayback` `8003EA84`), so it is loaded and updated but never drawn.
  Note: the existing entry "Play-time seconds" says hours and minutes are read by `HudTimer_Update`. That is right, but its result is not shown.
- **Time condition without effect (confirmed that nothing uses it).** `SaEnCheckTime` (`SaEnCheckTime_ExecState` `8014FEFC`, condition type 4 in
  `EnCondStrategies_GetStrategyId` `800E4410`) compares the play clock with arg1:arg2 to arg3:arg4. The only rows with `cond_type` 4 on the disc are the
  telephones `tel1`..`tel3` in `teidenobserverinfo` of map 2, and only `EnGhostA`, `EnItem` and `EnKansi` create condition strategies; the
  telephone class does not. That telephones were meant to ring by the clock is an inference.
- **Spooky's `sPercentHowl` (candidate).** 0 in `aendog.prm`; `AEnDog_ExecAruku2_S0F` rolls against it, so state 5 is never entered by this roll.

## Half-open doors, a tiring vacuum and a pet

- **Half-open doors (confirmed, works when given buttons).** `PlayerDoor_StartApproach` (`80079C30`) picks door action 3 ("OpenHalfway") only when input
  byte `+0x34` of the door helper is 0. That byte comes from the button code `+0x30` of the table `PlayerInput_FillDefaultConfig` (`80081098`) writes, which is A
  like the code that starts the approach, so action 1 is always taken. The codes `+0x34` ("OpenHalfwayOpen", `PlayerDoor_EnterFromHalfOpen` `8007A044`) and
  `+0x38` ("OpenHalfwayClose", `PlayerDoor_BackOutFromHalfOpen` `8007A090`) are 0 in all three layouts. With code `+0x30` cleared and buttons in the other two,
  Luigi opens a door ajar (step 4), waits (step 5) and leaves by step 6 or 7. In both cases he ends on the side he came from and the door closes.
  The pose names `PushDoorOpenHalfway*` and `PullDoorOpenHalfway*` belong to it.
- **The vacuum's own gauge (confirmed unused).** `Player+0x1004` is set to `Player_VacuumGaugeMax` (300) at the end of every `Player_UpdateVacuum`; nothing
  lowers it. The function still adds `Player_VacuumGaugeRecover` (3) a frame at rest, and a tenth of the maximum while input byte `+0x25` is held, whose code (`+0x64`) is 0.
  The delay `+0x1008` (compared with `Player_VacuumStoppedDelay`, 30) is never started, but still blocks the vacuum in `Player_UpdateVacuumMode` when written by hand.
  With no element, `Player_RefreshPlayerData` turns the gauge into a level of 0 to 10 for the element meter (10 while the delay runs), and
  `EMeter_ElementColors` has a grey entry for it, but `EMeter_Update` fades the meter out whenever the element is "none".
  The Japanese draft lines in `event09` (lines 72 and 75) explain what it was for: "How far you press R changes how hard it sucks" and "Keep sucking too long and it
  overheats". The first is still true: the reach of the airflow is 200 + 600 x the trigger's depth (measured). The drafts of lines 92 and 158 aim the light with the main stick and
  pull with the C Stick, which matches control layout 0 of `PlayerInput_FillDefaultConfig` (our reading).
- **`EnPet` (confirmed that nothing uses it).** Strategy 0x13 of `StrategyFactory_CreateTable`: goes behind the nearest player's back, follows and hovers
  (`800C525C`, `800C5618`, `800C580C`). No entry of `ObjType_CallbackTable` returns 0x13 and no code passes it to the factory. Same in the Japanese build.
  Tested in an emulator by calling `EnThought_CreateStrategy(thought, 0x13)` on a real `mapoo1`: it works. State 1 holds 150 units behind the
  player, state 0 brings it back behind him about 40 frames after a turn, and stays stuck beside him when his back is to a wall. No contact damage, and the vacuum gets no hold.
- **The second and third round of the biggest fireworks (confirmed that they never run).** `Fireworks_StepLL` (`8016AA8C`) adds 1 to `Fireworks_RepeatCount` at step 31 and
  clears `Fireworks_StepFn` when the count is 3, but nothing sets `Fireworks_StepFrame` back to 0. The count stays at 1 and the step function stays installed
  (seen after 130 steps in an emulator). So `hanabiLL` equals `hanabiL`: same 9 bursts, places and files. Same code in the Japanese build.
- **An effect marker `hanabi` in the mansion (likely unused).** `objinfo` of map 2 has a `heffect` named `hanabi` in room 40, but only events 9 and 10 (map 3) ask for it,
  and the `fireworks*` files exist only in `map3.szp`.

## Leftovers around Mr. Bones

- **Paths for more Mr. Bones (candidate).** `Map/map2.szp:path/` has ten `skul_*` paths. Only five are named by a `skul` row of `enemyinfo`
  (`skul_16_1`, `16_2`, `16_4`, `50_1`, `50_2`). The other five, `skul_01`, `skul_02`, `skul_16_3`, `skul_23_1` and `skul_23_2`, are named by no
  character table of the map (every `jmp/*.tsv` was searched) and by no string in `main.dol`.
  - `skul_01` and `skul_02` have 4 points each at height 0 and run along the west and east side of the Graveyard, from its front to its back: a circuit round the whole
    yard, unlike the three-point paths that are used.
  - `skul_16_3` (3 points, Graveyard) is the only one of the five that still has a row in `railinfo`. The path that is used instead, `skul_16_4`, has none.
  - `skul_23_1` and `skul_23_2` (3 points each) carry the number of the Courtyard (23), and their points lie there (x 1700 to 3160, z -6360 to -6240): the
    naming suggests that two Mr. Bones were planned for the Courtyard (inferred).
- **`mNumAtkOrooro` = 2 of `skul.prm` has no effect (confirmed in the code).** `EnGhostA_EnterOroro` passes it as the number of rounds, but the motion `kuyasi` (64 frames) does
  not loop, and `EnThought_UpdateActionDone` ends a non-looping motion after one pass. Mr. Bones is startled once, not twice.

## Found while writing about the bosses and two ghosts

- **Boolossus was once started by his opening scene (confirmed in the data).** `Event/event72.szp` has nine lines about the big Boo (`dm_telesa`), among them
  `GENOFF`, `SHADOWOFF`, a path `t2a_demo`, `ACTIVE`, the actions `RAKKA` (fall) and `WARAU` (laugh), and `GENON>"dm_telesa"`. All nine have lost their first
  character `<`, so the script reader skips them. `GENON` sends state 0x104 (`EnManager_SendStartStop`, `800E5098`), which leads to state 9 of `SaEnBossTelesa` (`80137C70`) and then to the
  flight. No other start of 0x104 or 9 was found.
- **A second clock in Bowser's bombs (confirmed in the code).** `KtEnKoopabomb` `+0x1D4` counts down next to the fuse and would replace the colour frame, but it is only ever set to 0.
- **Seven of King Boo's motions in the last fight.** `SaEnKoopaTelesa` plays only `NORMAL`, `NIGERU`, `IN_KOPA` and `OUT_KOPA` of the 11 entries of `MotionTbl_kptelesa` (`8034A4C4`).
- **Bowser's throw was probably longer (inferred).** `kopabody/tmb/bom_thrw.tmb` is 122 frames long, the animation 94, and its curve `bom_set_timing` was not seen to be read.
- **Chauncey's motions `KT_ARUKU` (walk), `DM_SYUTUGEN2` (950 frames) and `KT_GARAWAIT2` (candidate).** They are in `MotionTbl_baby` (`8034204C`); no event script and no constant in his code asks for them.
- **State 8 of Bogmire's shadows (candidate).** `AIShadow_EnterKill` (`8006EF94`) and `AIShadow_ExecKill` (`8006EFC4`) play `KILL`; no constant call sets this state.
- **A sixteenth hiding place for a Speedy Spirit (data confirmed, meaning inferred).** `furnitureinfo` row `a_dog_1` in the Boneyard has `access_name` `11_99t`. The other 15 names of this form each belong to
  one `iyapoo` row. No row uses this one.
- **Settings without effect.** `mNumAtkKarakai` 4 in `heypo1` to `heypo8` (their motion table has no `TYAKASU`), `mDisappearFrame` 120 in `heypo1`, `heypo2` and the `iyapoo` files (their attack classes never call
  `EnAttackBase_CheckDisappear`), and `mHitDamage` 5 in the `iyapoo` files.
- **Blue and light blue Ghost Guys.** `model/heypo.szp` has textures 12 and 13 with `heypo9.txp` and `heypo10.txp`, which match the leftover files `heypo9.prm` and `heypo10.prm`.
- **Thoughts on two stand-ins (tested).** `characterinfo` gives `dboy` and `dboy2`, the invisible twins who speak before the hide-and-seek,
  `msg_no` 15, "(I don't think this gent can even see us!)". It can never be read from them: `EnThought_UpdateSinpakuShow` attaches a heart only to
  object types of kind 3 (`ObjType_IsNamedGhostKind`), and types 51 and 52 are kind 2. `PlayerExamine_FindCharacterInFront` (`80086434`) asks
  for the same kind. In four games no heart showed on them. `dancer2` carries the same number and does say the line. Same kinds in Japan.

## Game modes (not unused; recorded for reference)

`main.dol` has a table of 8 game modes at `0x8021DB20`. Each entry is a
16-byte name, a 16-bit value and four handler pointers: `BOOT`, `TITLE`,
`MAIN GAME`, `SELECT` (the file-select screen), `OPENING`, `STUFFROLL`,
`ENDING` and `MOVIE`. The top-level loop at `0x8000B7F4` runs the current
mode's first handler, then a per-frame loop (`0x8000B610`), then its last
handler, and then switches to the mode index stored at `0x804D80A0`.

In an emulator run from boot to the first room, `BOOT`, `TITLE`, `SELECT`,
`OPENING` and `MAIN GAME` executed. `STUFFROLL`, `ENDING` and `MOVIE` did not,
which is expected that early in the game.
