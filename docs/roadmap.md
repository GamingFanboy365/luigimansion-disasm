# Roadmap

Scope: **GLME01 (USA)** is the main version. **GLMJ01 (Japan)** builds too;
its names, objects and splits are ported from the USA version
(`tools/port_symbols.py`, `docs/version_differences.md`). PAL and demos come
later, each only once its disc is supplied. Wiki articles come after the
disassembly is complete.

## Done

- Matching build of `main.dol` from split objects, plus a rebuild from the
  disassembly alone (`tools/asm_roundtrip.py`). Both match the retail
  SHA-1.
- Progress tracker (`tools/progress.py`, README badges).
- Clean-room naming passes: vtables/RTTI (430 classes), destructors,
  argument-less constructors, operator new/delete, JKRHeap globals, DVD
  read functions.
- Format decoders: Yay0, RARC, BTI/GX textures, H4M (container, AFC audio
  and HVQM4 video), AFC, JMP. See `docs/formats.md`. The HVQM4 decoder is
  checked frame-for-frame against the game's own code run under
  emulation (`tools/hvqm4_verify.py`).

- Dynamic analysis in Dolphin (run as a separate program): headless boot,
  scripted input (`tools/dolphin_play.py`), executed-function coverage from
  JIT perf maps (`tools/coverage.py`). Boot to the foyer plus 7 minutes of
  scripted wandering: 3,477 of 10,988 functions executed (game 2,236/8,420,
  JAudio/JSystem 815/1,628, SDK 367/659, runtime 53/117, TRK 0/152).
- Unused content log (`docs/unused.md`) and Japanese text with our own
  English translations (`docs/japanese_text.md`).

## Next

### Japanese version
- Work out what the 163 changed functions do differently.
- Name the functions and data that exist only in `GLMJ01`.
- Use the second build as evidence for source-file boundaries: code or data
  that was added or removed as a block shows where a file starts or ends.

### Dynamic analysis
- Scripted routes deeper into the game (each new area adds coverage).
- Use the debug-only function set and coverage diffs per action (vacuum,
  flashlight, Game Boy Horror) to name the code behind each feature.

### Naming (main progress metric)
- **USA names are finished.** Every function and every data object that is not a
  plain constant has a name. Text strings and the number constants in `.sdata2`
  count as done because they have no name to find.
- **Japanese names are finished too**, by the same rules. Most come from the USA
  build; the names only Japan has are at the end of `docs/naming_log.md`.
- **More splits.** 217 `.text` TUs are applied with both ends: the high/medium ones
  from `tools/tu_boundaries.py` and a few that `tools/tu_pins.py` pinned with
  further evidence (order of literals, pool bases, function alignment,
  class membership; see "More evidence" in `docs/tu_boundaries.md`). Each
  kind was self-tested on the sure boundaries first; data-reference and
  call evidence failed that test (`tools/tu_confirm.py --validate`, and
  the "named directly" and "callers on one side" kinds of `tu_pins.py`).
  Of the undecided files, `tools/tu_cores.py` adds the certain middle part
  as "cores" ("Cores" in `docs/tu_boundaries.md`); `tools/tu_more.py` and
  `tools/tu_walls.py` brought them to 211. Eight more
  units hold only data. That leaves 7% of the
  code, in stretches that hold a boundary nobody can place yet. Data ranges:
  396 of the 449 units have `.rodata`/`.data`/`.bss`/`.sdata`/`.sbss` ranges
  (`tools/tu_data_ranges.py`, `docs/tu_data_ranges.md`). The large objects
  that remain are listed there with the reason.
- **100% Splits may not be reachable** from the binary alone. Where two files
  meet and the functions there share nothing with either side, the binary
  does not show the border. Of the functions still open, over half (as counted
  before the last round) use no constant and no variable at all.
- **Unit starts that were early (fixed where provable).** At ten boundaries
  the first functions of a unit were the previous unit's destructors and
  other compiler-emitted members. Those boundaries were moved and the units
  renamed to their new start (table in `docs/tu_data_ranges.md`,
  "Surprises"). `tools/tu_pins.py` has a rule for this (class members after
  a `__sinit`) and moved nine more (table in `docs/tu_boundaries.md`). A
  moved start is a lower bound, and ten more unit ends look early to rules
  that did not pass the self-test, so the tier-medium data ranges are still
  not applied.
- **Per-TU RTTI copies → splits.** CodeWarrior emits a local copy of a
  class's RTTI record and base-class list in every translation unit that
  needs it (e.g. `EnemyStrategy`, `EnemyStrategyDecorator`,
  `EnemyTypicalStrategy` repeat in `.sdata` at `804D1CFC`, `804D1D3C`,
  `804D1D84`, ...). Each cluster bounds one TU's `.sdata`; together with
  the vtables in `.data` and the code that references them, that gives TU
  boundaries for `splits.txt`.
- **Templated classes** whose RTTI exists only as these local copies
  (e.g. `Koga::Observer<Koga::CharacterEvent, bool>`) still need
  `__RTTI__` names, which needs a policy for duplicate local symbols.
- **SDK by behaviour:** 49 GX functions are now named this way (see
  `docs/naming_log.md`); more cache/OS/GX/DVD functions next to the ones dtk
  already named can be identified by their instructions (e.g.
  `fn_801DB254` sits between `DCFlushRange` and `DCFlushRangeNoSync`, so
  it is probably `DCStoreRange`; confirm by checking for `dcbst`).
- **Source-file hints** in `docs/naming_log.md` (`__FILE__` strings).
- **Virtual methods:** functions found only in one class's vtable belong
  to that class; their names need behavioural evidence.

### Formats
- Done: AW wave banks, the AAF init file (`docs/format_audio_bank.md`) and
  the music and sound-effect sequences (`docs/format_audio_seq.md`). Still
  open there: two small tables in the init file, and playing a sequence with
  the game's own instruments (the MIDI export has no instruments).
- Collision `.mp` is done (`docs/format_mp.md`).
- Animation sounds `.bas` (`docs/format_bas.md`), cutscene files
  (`docs/format_scene.md`), particle effects `.pcr` (`docs/format_pcr.md`),
  screen layouts `.blo` (`docs/format_blo.md`), fonts `.bfn`
  (`docs/format_bfn.md`) and the small formats `.geb`, `.clr`, `.pos` and `.col`
  (`docs/format_misc.md`) are done.
- Remaining J3D chunks.
- More JMP field names (evidence only; see docs/formats.md).

### Asset extractor (first version done)
- `tools/extract_assets.py` (usage and output layout:
  `docs/asset_extractor.md`) walks the user's own extracted disc (`files/`),
  unpacks every Yay0/RARC archive and writes the assets out in open formats:
  models with mapped textures (OBJ/MTL + PNG), textures as PNG, AFC audio as
  WAV, the movie as WAV + optional video, text as UTF-8, JMP tables as
  JSON/TSV, animations as JSON dumps, and a manifest of every file. Files
  with no decoder are copied raw. Wave banks are converted too (one WAV per wave).
  Next: a disc-image reader and posed OBJ exports.
