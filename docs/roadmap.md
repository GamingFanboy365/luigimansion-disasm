# Roadmap

Scope: finish **GLME01 (USA)** first. The Japanese release comes next (it is
expected to hold more leftover content), then PAL and demos, each only once
its disc is supplied. Wiki articles come after
the disassembly is complete.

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

### Dynamic analysis
- Scripted routes deeper into the game (each new area adds coverage).
- Use the debug-only function set and coverage diffs per action (vacuum,
  flashlight, Game Boy Horror) to name the code behind each feature.

### Naming (main progress metric)
- **More splits.** 215 high/medium `.text` TUs from `tools/tu_boundaries.py`
  are applied. Data-reference and call evidence failed a self-test
  (`tools/tu_confirm.py --validate`), so the 151 low TUs wait for better
  evidence. Also still to do: `.data`/`.bss` ranges per TU.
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
- **SDK by behaviour:** 45 GX functions are now named this way (see
  `docs/naming_log.md`); more cache/OS/GX/DVD functions next to the ones dtk
  already named can be identified by their instructions (e.g.
  `fn_801DB254` sits between `DCFlushRange` and `DCFlushRangeNoSync`, so
  it is probably `DCStoreRange`; confirm by checking for `dcbst`).
- **Source-file hints** in `docs/naming_log.md` (`__FILE__` strings).
- **Virtual methods:** functions found only in one class's vtable belong
  to that class; their names need behavioural evidence.

### Formats
- AW/AAF wave banks, `.mdl`/room `.bin` models, `.key`/`.bas`/`.anm`
  animations, `.prm`, collision `.mp`, J3D (`.bmd`, `.bck`, ...).
- More JMP field names (evidence only; see docs/formats.md).

### Asset extractor (planned)
- One Python script that walks a user's own disc image and writes every
  asset out in open formats: models with properly mapped textures (OBJ/MTL +
  PNG), textures as PNG, audio as WAV, the movie as video, text as UTF-8.
  It builds on the per-format decoders in `tools/formats/`. To be designed
  once the model decoders are done.
