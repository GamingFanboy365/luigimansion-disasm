# Roadmap

Scope: finish **GLME01 (USA)** first. Other releases (JP, PAL, demos) come
afterwards and only once their discs are supplied. Wiki articles come after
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

## Next

### Naming (main progress metric)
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
- **SDK by behaviour:** cache/OS/GX/DVD functions next to the ones dtk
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
