# Translation-unit boundaries in `.text`

Proposed source-file (translation unit, TU) boundaries for `main.dol`, found
by `tools/tu_boundaries.py` from the binary alone: `main.dol`, the dtk
assembly in `build/GLME01/asm` and `config/GLME01/symbols.txt`. No other
decompilation, symbol map or signature database was used.

The 180 high- and 35 medium-confidence `.text` TUs are applied in
`config/GLME01/splits.txt`, each with its `.sdata2` range. Units are named
`auto/tu_<start>.cpp`, or `auto/<file>` where a `__FILE__` string names the
file. Both the normal build and `tools/asm_roundtrip.py` still produce
the retail `main.dol`. Low TUs remain proposals, but the certain middle part of
159 of them is applied as `auto/core_<start>.cpp` (see "Cores" at the end).

Data-section ranges for these units (`.rodata`, `.data`, `.bss`, `.sdata`,
`.sbss`) are worked out separately by `tools/tu_data_ranges.py`; see
[tu_data_ranges.md](tu_data_ranges.md).

```sh
python3 tools/tu_boundaries.py --validate                 # self-checks
python3 tools/tu_boundaries.py                            # text listing
python3 tools/tu_boundaries.py --markdown                 # the table below
python3 tools/tu_boundaries.py --json -o build/GLME01/tu_boundaries.json
python3 tools/tu_boundaries.py --splits build/GLME01/tu_splits.txt \
    --min-confidence high [--splits-sdata2]               # draft splits.txt fragment
```

## Method

CodeWarrior compiles and links each source file in a fixed way. The tool
uses these rules:

1. **`__sinit` and `.ctors`.** A TU with global constructors has one
   `__sinit` function. A pointer to it goes in `.ctors`, which is laid out
   in link order. After `__sinit` the compiler still emits this-adjusting
   thunks (`subi r3, r3, N; b target`) and out-of-line copies of inline
   functions. So the TU ends after `__sinit`, plus any thunks whose target
   is in the TU and any functions that share a literal with it.
2. **Literal pools are per TU.** Float and double constants (`.sdata2`,
   `.rodata`), string literals and switch jump tables belong to one TU. Two
   functions that use the same literal are in the same TU, and so is every
   function between them (a TU's `.text` is contiguous). That rules out a
   boundary in most gaps. The gaps left over are the only places a boundary
   can go.
3. **Duplicate literals force a boundary.** Within one TU the compiler
   merges identical float, double and `.data`/`.rodata` string literals.
   So one value stored at two addresses means two TUs. All sections are
   linked in the same TU order, so a boundary must lie between the last user
   of the lower copy and the first user of the higher copy. The tool narrows
   that interval using the pool order in every literal section. Two
   different `__FILE__` names also force a boundary.
   - Floats and doubles only count when every access is an FP load of the
     right width. This leaves out const structs that happen to contain the
     same bytes.
   - Short `.sdata`/`.sdata2` strings are not merged by the compiler (one
     function uses two copies of `".key"`), so they only show which
     functions share a TU.
   - Strings followed by more zero padding than 4-byte alignment explains
     are fixed-size `char` arrays (variables). They are not treated as
     literals. Leaving them in once merged nine JAudio TUs through the
     shared `"Seqs/JaiSeInf.bst"` buffers.
4. **Placement.** Some boundaries are fixed:
   - objects dtk already splits out (`__init_cpp_exceptions.cpp`)
   - the end of each `__sinit` TU
   - each duplicate interval that leaves only one possible gap

   A thunk run outside a `__sinit` tail also ends a TU (medium confidence).
   Each remaining interval gets one boundary somewhere in it. The tool
   prefers the gap after a thunk run, then the gap that cuts the fewest
   nearby call edges. In that case the boundary is certain to exist inside
   the reported range, but its exact position is a guess.

**Confidence** (per boundary; a TU takes the lower of its two):

- **High:** an existing dtk split, the end of a `__sinit` TU, or a
  duplicate interval with a single possible gap.
- **Medium:** the end of a thunk run, or a duplicate interval with 2–3
  possible gaps.
- **Low:** a boundary that exists somewhere in a wider range.

Confidence is about where the boundaries are, not about how many files lie
between them. A "high" TU may still hold several source files when nothing
inside it forces a split. `open_gaps` in the JSON gives the number of gaps
inside the TU where a further boundary is possible. Only 17 TUs have
`open_gaps` 0, meaning they are certainly a single file.

## Results

**367 TUs** cover `.text` from 0x80005760 to 0x8020BAB4. Of these, 181 are
high confidence, 35 medium and 151 low.

| Region (rough) | High | Medium | Low |
|---|---|---|---|
| Game code, below 0x8019C000 | 173 | 34 | 115 |
| JAudio/JSystem, below 0x801D9F7C | 6 | 1 | 26 |
| Dolphin SDK, below 0x80200094 | 0 | 0 | 7 |
| MSL/runtime and MetroTRK | 2 | 0 | 3 |

- The high-confidence TUs hold 5,478 of the 11,351 functions.
- 196 TUs contain a `.ctors` target: 195 `__sinit` functions plus
  `__init_cpp_exceptions`.
- 92 `__sinit` functions are followed by thunks, and 7 by literal-linked
  inline functions. For example, 23 functions after `StaticInit_PlayerCamSpecialMode` share
  float constants with the code before it.
- 17 TUs carry a `__FILE__` hint. The hints include four files not yet in
  the naming log: `dataselect.cpp` (DataSelect_LoadSceneEnv), `keyframe.cpp`
  (Key_AimJointZKeepY, Key_AimJointZKeepX), `spark_hmachine.cpp` (SparkEffect_Alloc) and
  `JUTPalette.cpp` (JUTPalette_StoreTLUT).

Most game-code TUs are bounded with high confidence. The libraries are much
weaker:

- **JAudio** (about 0x8019BE00–0x801B0000) aligns every function to 32
  bytes, so padding says nothing about boundaries. It also has few
  duplicated constants.
- **The SDK** has almost no float constants. Its 7 proposed TUs are far
  fewer than the real number of SDK files. One "high" TU, 0x801D82FC–0x801E2400
  (228 functions), is certainly many SDK files.

## Validation

Output of `--validate`, with the per-file `__FILE__` lines left out:

```
.ctors: 196 non-zero entries of 200; 196 point at .text functions
.ctors entries after the first (__init_cpp_exceptions) ascending in .text: True
TUs with more than one __sinit: 0
.ctors targets in range: 196 (195 __sinit + 1 __init_cpp_exceptions); TUs holding one: 196
TUs holding more than one __FILE__ name: 0
__sinit followed by thunks: 92; by literal-linked or inline functions: 7; boundary directly after __sinit: 99
thunk-run ends used as boundaries outside __sinit tails: 7
__FILE__ groups split across TUs: 0
duplicate-literal intervals: 2586; unsatisfiable (order/must-link conflicts, ignored): 0
duplicate intervals left without a boundary: 0
.rodata: TUs whose literal span starts below an earlier TU's span end: 0
.data: TUs whose literal span starts below an earlier TU's span end: 0
.sdata: TUs whose literal span starts below an earlier TU's span end: 0
.sdata2: TUs whose literal span starts below an earlier TU's span end: 0
hold-out without .ctors: 195 __sinit TU ends (after tails) as ground truth
  placed at exactly that gap: 0 high, 88 medium, 18 low
  inside the candidate range of a boundary placed elsewhere: 0 high, 2 medium, 71 low
  not inside any candidate range: 16
  boundaries the blind run placed: 28 high, 122 medium, 186 low
```

What these checks show:

- **`.ctors`.** It is in ascending `.text` order after the special first
  entry, and no proposed TU holds two `.ctors` targets.
- **`__FILE__` hints.** Every group of functions that shares a file name
  lands in one TU, and no TU holds two names.
- **Literal order.** In every literal section, the TUs' literal spans
  follow `.text` order without overlap. That is what per-TU pooling
  predicts.
- **Model check.** Separately, all 196 `.ctors` ends pass a stricter test:
  in every section, all literals used before the gap lie below all literals
  used after it.
- **Hold-out.** Without `.ctors`, the other evidence still finds most
  `__sinit` ends:
  - Thunk runs place 88 at exactly the right gap.
  - For 71 more, the true gap lies inside the range of a low-confidence
    boundary that was placed elsewhere. Low boundaries landed on the exact
    gap only 18 times out of about 90, so their *ranges* are reliable but
    their exact positions are not.
  - No blind boundary falls inside a `__sinit` TU's tail.
- **Build.** In a scratch copy of the repo, `configure.py && ninja` gave a
  `main.dol` with SHA-1 77d49225e7d28b9777916cdbe5809345c570ecbc (OK):
  - with the 180 high-confidence `.text` splits
  - with all 365 proposed `.text` splits plus each TU's `.sdata2` range
    (`--splits-sdata2`)

  A TU containing a `.dtors` target (0x801F8DF8–0x80202664, which holds
  `__destroy_global_chain`) broke the `.dtors` order when split by `.text`
  alone. The splits writer skips it and leaves a comment.

## Limitations

- **Boundaries can be missing.** A boundary is only found when something
  forces it. Neighbouring TUs that have no `__sinit` and no duplicated
  literal between them stay merged. 367 is a lower bound on the number of
  TUs.
- **Low boundaries are ranges.** The exact position of a low (and some
  medium) boundary is a guess. Use the reported range, shown as
  `(first..last)` in the table. Functions that use no literals at a TU's
  edge cannot be assigned from this evidence.
- **Tails may be longer.** Inline functions emitted after `__sinit` are
  only caught if they use a TU literal or come before a thunk that does. A
  `__sinit` TU may end a few functions later than proposed.
- **Assumptions.** Two duplicate rules come from observation, not from
  compiler documentation: per-TU merging of floats and `.data` strings, and
  no merging of short `.sdata` strings. They are consistent with every
  check above.
- **Data sections.** `literal_spans` list only the literals each TU
  references. `.sdata2` holds only constants, so the tool proposes a
  `.sdata2` range per TU: from the TU's first constant to the next TU's
  first. Unreferenced constants in between go to the earlier TU. Other
  sections also hold variables whose owner is unknown, so no ranges are
  proposed for them.

Ten boundaries in the table below have since been moved forward by one to
nine functions, where a destructor showed that a unit's first functions
belonged to the unit before it. `config/GLME01/splits.txt` has the current
boundaries and `docs/tu_data_ranges.md` ("Surprises") lists the moves; the
table below still shows what this tool proposed.

## Table

Start or end addresses with a range in brackets are low- or
medium-confidence boundaries. The boundary lies before one of the
functions from the first to the last address shown.

| # | Start | End | Funcs | Conf | `__sinit` | File hint | Literal spans | End evidence |
|---|---|---|---|---|---|---|---|---|
| 0 | 80005760 | 80008418 | 84 | high | 800083C4 |  | `.data` 80218180-802181B4<br>`.sdata` 804CFF60-804CFF66<br>`.sdata2` 804D9880-804D98A8 | sinit 800083C4; dup double .sdata2 4330000000000000 @804D9880/804D9900 (19 gap(s)) |
| 1 | 80008418 | 80009540 | 14 | high | 800094F4 |  | `.sdata2` 804D98A8-804D9928 | sinit 800094F4; dup float .sdata2 00000000 @804D98A8/804D9928 (6 gap(s)) |
| 2 | 80009540 | 8000965C (8000962C..8000965C) | 5 | medium |  |  | `.sdata2` 804D9928-804D9940 | dup float .sdata2 00000000 @804D9928/804D9940 (3 gap(s)); dup double .sdata2 3fe0000000000000 @804D9930/804D9950 (3 gap(s)) |
| 3 | 8000965C (8000962C..8000965C) | 80009B80 | 3 | medium |  |  | `.sdata2` 804D9940-804D9968 | dup float .sdata2 00000000 @804D9940/804D9968 (1 gap(s)) |
| 4 | 80009B80 | 8000A0D0 | 1 | high |  |  | `.sdata2` 804D9968-804D9978 | dup float .sdata2 00000000 @804D9968/804D9978 (1 gap(s)); dup float .sdata2 3f800000 @804D9974/804D9980 (1 gap(s)) |
| 5 | 8000A0D0 | 8000AE0C (8000AC48..8000AE0C) | 12 | low |  |  | `.sdata2` 804D9978-804D9998 | dup float .sdata2 00000000 @804D9978/804D9998 (7 gap(s)); dup float .sdata2 3f800000 @804D9980/804D999C (7 gap(s)) |
| 6 | 8000AE0C (8000AC48..8000AE0C) | 8000B014 | 4 | low | 8000AFA8 |  | `.sdata2` 804D9998-804D99A8 | sinit 8000AFA8; dup double .sdata2 4330000000000000 @804D99A0/804D99B8 (4 gap(s)) |
| 7 | 8000B014 | 8000B8D8 | 9 | high | 8000B880 |  | `.sdata2` 804D99A8-804D99C8 | sinit 8000B880; dup float .sdata2 00000000 @804D99A8/804D99C8 (28 gap(s)) |
| 8 | 8000B8D8 | 8000C784 | 22 | high | 8000C75C |  | `.data` 8021DB8C-8021DBD4<br>`.sdata2` 804D99C8-804D99D8 | sinit 8000C75C; dup float .sdata2 00000000 @804D99C8/804D99D8 (10 gap(s)) |
| 9 | 8000C784 | 8000D624 (8000CB78..8000D624) | 27 | low |  |  | `.sdata2` 804D99D8-804D99E8 | dup float .sdata2 00000000 @804D99D8/804D99F0 (20 gap(s)); dup float .sdata2 3f800000 @804D99E4/804D99E8 (20 gap(s)) |
| 10 | 8000D624 (8000CB78..8000D624) | 8000E824 (8000E050..8000E824) | 6 | low |  |  | `.sdata2` 804D99E8-804D9A08 | dup float .sdata2 00000000 @804D99F0/804D9A08 (6 gap(s)); dup float .sdata2 3f800000 @804D99E8/804D9A18 (6 gap(s)) |
| 11 | 8000E824 (8000E050..8000E824) | 8000F3F4 (8000EC30..8000F3F4) | 19 | low |  |  | `.data` 802FF098-802FF107<br>`.sdata2` 804D9A08-804D9A20 | dup float .sdata2 00000000 @804D9A08/804D9A20 (16 gap(s)); dup float .sdata2 43f00000 @804D9A14/804D9A3C (16 gap(s)) |
| 12 | 8000F3F4 (8000EC30..8000F3F4) | 8000FCA0 (8000FC38..8000FCA0) | 8 | low |  |  | `.sdata` 804CFFB8-804CFFE5<br>`.sdata2` 804D9A20-804D9A58 | dup float .sdata2 00000000 @804D9A20/804D9A58 (4 gap(s)) |
| 13 | 8000FCA0 (8000FC38..8000FCA0) | 80010688 (8000FEB8..80010688) | 9 | low |  |  | `.sdata2` 804D9A58-804D9A78 | dup float .sdata2 00000000 @804D9A58/804D9A88 (7 gap(s)); dup double .sdata2 3fe0000000000000 @804D9A60/804D9A90 (7 gap(s)) |
| 14 | 80010688 (8000FEB8..80010688) | 80010E0C (80010C68..80010E0C) | 13 | low |  |  | `.sdata2` 804D9A78-804D9AA0 | dup float .sdata2 00000000 @804D9A88/804D9AA0 (5 gap(s)) |
| 15 | 80010E0C (80010C68..80010E0C) | 800130BC (80010E9C..8001333C) | 35 | low |  |  | `.data` 802FF250-802FF25A<br>`.sdata` 804D0018-804D0025<br>`.sdata2` 804D9AA0-804D9AC0 | dup float .sdata2 00000000 @804D9AA0/804D9AC0 (38 gap(s)) |
| 16 | 800130BC (80010E9C..8001333C) | 8001461C | 16 | low | 80014600 |  | `.sdata2` 804D9AC0-804D9AD8 | sinit 80014600; dup float .sdata2 bf800000 @804D9ACC/804D9ADC (28 gap(s)) |
| 17 | 8001461C | 80015F6C (80015EEC..80015F6C) | 32 | medium |  |  | `.sdata2` 804D9AD8-804D9AF8 | dup float .sdata2 00000000 @804D9AE0/804D9AF8 (2 gap(s)); dup float .sdata2 bf800000 @804D9ADC/804D9B08 (2 gap(s)) |
| 18 | 80015F6C (80015EEC..80015F6C) | 80017BD4 (8001783C..80018684) | 35 | low |  |  | `.sdata2` 804D9AF8-804D9B64 | dup float .sdata2 00000000 @804D9AF8/804D9BAC (13 gap(s)); dup float .sdata2 43960000 @804D9B28/804D9B8C (13 gap(s)) |
| 19 | 80017BD4 (8001783C..80018684) | 8001A09C (80018794..8001A29C) | 36 | low |  |  | `.sdata2` 804D9B68-804D9BC8 | dup float .sdata2 00000000 @804D9BAC/804D9BC8 (24 gap(s)); dup float .sdata2 3f000000 @804D9BB8/804D9BCC (23 gap(s)) |
| 20 | 8001A09C (80018794..8001A29C) | 8001CFB4 (8001C748..8001D6E0) | 46 | low |  |  | `.sdata2` 804D9BC8-804D9C00 | dup float .sdata2 00000000 @804D9BC8/804D9C00 (27 gap(s)); dup double .sdata2 3fe0000000000000 @804D9BE8/804D9C10 (27 gap(s)) |
| 21 | 8001CFB4 (8001C748..8001D6E0) | 8001DF3C (8001DE1C..8001E04C) | 22 | low |  |  | `.sdata` 804D0078-804D0085<br>`.sdata2` 804D9C00-804D9C28 | dup double .sdata2 3fe0000000000000 @804D9C10/804D9C40 (5 gap(s)) |
| 22 | 8001DF3C (8001DE1C..8001E04C) | 8001E04C (8001E04C..8001EC34) | 1 | low |  |  | `.sdata2` 804D9C28-804D9C3C | dup float .sdata2 3f800000 @804D9C2C/804D9C64 (9 gap(s)) |
| 23 | 8001E04C (8001E04C..8001EC34) | 8001FDC8 (8001F098..8001FDC8) | 35 | low |  |  | `.sdata` 804D0088-804D0095<br>`.sdata2` 804D9C40-804D9C68 | dup float .sdata2 00000000 @804D9C60/804D9C68 (25 gap(s)); dup float .sdata2 3f800000 @804D9C64/804D9C74 (25 gap(s)) |
| 24 | 8001FDC8 (8001F098..8001FDC8) | 80020920 (80020790..80020920) | 16 | low |  |  | `.sdata2` 804D9C68-804D9CD0 | dup float .sdata2 00000000 @804D9C68/804D9CD0 (3 gap(s)); dup double .sdata2 4330000000000000 @804D9CC8/804D9E10 (3 gap(s)) |
| 25 | 80020920 (80020790..80020920) | 80024774 | 54 | medium | 80022F34 |  | `.data` 802FFD48-802FFD80<br>`.sdata2` 804D9CD0-804D9E18 | sinit 80022F34 + 23 literal-linked/inline function(s); dup double .sdata2 4330000000000000 @804D9E10/804D9F28 (4 gap(s)) |
| 26 | 80024774 | 800264E8 | 18 | high |  |  | `.sdata2` 804D9E18-804D9F48 | dup float .sdata2 00000000 @804D9EFC/804D9F4C (1 gap(s)); dup float .sdata2 3f800000 @804D9F38/804D9F48 (1 gap(s)) |
| 27 | 800264E8 | 80026F0C (80026B30..80026F0C) | 14 | low |  |  | `.sdata2` 804D9F48-804D9F50 | dup float .sdata2 00000000 @804D9F4C/804D9F50 (5 gap(s)); dup float .sdata2 3f800000 @804D9F48/804D9F94 (5 gap(s)) |
| 28 | 80026F0C (80026B30..80026F0C) | 80028B74 (80028974..80028B74) | 17 | low |  |  | `.sdata2` 804D9F50-804DA040 | dup float .sdata2 3f000000 @804D9FEC/804DA040 (4 gap(s)); dup double .sdata2 4330000080000000 @804D9F58/804DA050 (4 gap(s)) |
| 29 | 80028B74 (80028974..80028B74) | 8002967C (800295D8..8002967C) | 14 | low |  |  | `.sdata2` 804DA040-804DA068 | dup float .sdata2 3f000000 @804DA040/804DA070 (3 gap(s)); dup double .sdata2 4330000080000000 @804DA050/804DA078 (3 gap(s)) |
| 30 | 8002967C (800295D8..8002967C) | 8002ECE0 | 397 | medium | 8002ECCC |  | `.data` 803007E0-80300814<br>`.sdata` 804D00E8-804D019A<br>`.sdata2` 804DA068-804DA100 | sinit 8002ECCC; dup float .sdata2 00000000 @804DA068/804DA100 (356 gap(s)) |
| 31 | 8002ECE0 | 8002F924 (8002F4DC..8002F924) | 10 | low |  |  | `.sdata2` 804DA100-804DA110 | dup float .sdata2 00000000 @804DA100/804DA110 (5 gap(s)) |
| 32 | 8002F924 (8002F4DC..8002F924) | 8002FE80 (8002FDC0..80030138) | 5 | low |  |  | `.sdata2` 804DA110-804DA120 | dup float .sdata2 00000000 @804DA110/804DA130 (6 gap(s)) |
| 33 | 8002FE80 (8002FDC0..80030138) | 80030138 (80030120..80030138) | 2 | low |  |  | `.sdata2` 804DA120-804DA130 | dup float .sdata2 41f00000 @804DA120/804DA24C (2 gap(s)) |
| 34 | 80030138 (80030120..80030138) | 80037F74 | 93 | medium | 80037F4C |  | `.data` 80300DF4-80300F64<br>`.sdata` 804D01BC-804D01E0<br>`.sdata2` 804DA130-804DA268 | sinit 80037F4C |
| 35 | 80037F74 | 8003A430 | 33 | high | 8003A394 |  | `.data` 80304440-803044C0 | sinit 8003A394 |
| 36 | 8003A430 | 8003AF2C | 9 | high | 8003AEE0 |  | `.data` 80304528-80304558<br>`.sdata2` 804DA268-804DA278 | sinit 8003AEE0; dup double .sdata2 4330000080000000 @804DA270/804DA278 (32 gap(s)) |
| 37 | 8003AF2C | 8003C820 (8003C5E4..8003C9F0) | 37 | low |  |  | `.sdata2` 804DA278-804DA280 | dup double .sdata2 4330000080000000 @804DA278/804DA298 (7 gap(s)) |
| 38 | 8003C820 (8003C5E4..8003C9F0) | 8003EB44 | 24 | low | 8003EAB4 |  | `.sdata2` 804DA280-804DA2B0 | sinit 8003EAB4 |
| 39 | 8003EB44 | 8003F638 | 17 | high | 8003F5FC |  | `.sdata2` 804DA2B0-804DA2BC | sinit 8003F5FC; dup float .sdata2 42000000 @804DA2B4/804DA2EC (11 gap(s)) |
| 40 | 8003F638 | 800405F0 | 8 | high | 80040560 |  | `.sdata2` 804DA2C0-804DA318 | sinit 80040560; dup float .sdata2 3f000000 @804DA2D8/804DA368 (3 gap(s)) |
| 41 | 800405F0 | 80041DB8 | 10 | high | 80041D38 |  | `.sdata2` 804DA318-804DA378 | sinit 80041D38; dup double .sdata2 4330000080000000 @804DA330/804DA380 (6 gap(s)) |
| 42 | 80041DB8 | 80044244 | 27 | high | 800441CC |  | `.sdata2` 804DA378-804DA388 | sinit 800441CC |
| 43 | 80044244 | 80044420 | 5 | high | 800443F8 |  | `.data` 80305598-803055B5 | sinit 800443F8 |
| 44 | 80044420 | 80044E80 | 7 | high | 80044E20 |  | `.sdata2` 804DA388-804DA3A8 | sinit 80044E20; dup float .sdata2 00000000 @804DA388/804DA3AC (7 gap(s)) |
| 45 | 80044E80 | 80045DBC | 9 | high | 80045D48 |  | `.sdata2` 804DA3A8-804DA3C0 | sinit 80045D48; dup float .sdata2 00000000 @804DA3AC/804DA3C0 (8 gap(s)) |
| 46 | 80045DBC | 80046614 | 7 | high | 800465A0 |  | `.sdata2` 804DA3C0-804DA3D8 | sinit 800465A0; dup float .sdata2 00000000 @804DA3C0/804DA3D8 (9 gap(s)) |
| 47 | 80046614 | 800468B0 | 12 | high | 800468AC |  | `.sdata2` 804DA3D8-804DA3F0 | sinit 800468AC |
| 48 | 800468B0 | 800474B8 | 9 | high | 80047470 |  | `.sdata2` 804DA3F0-804DA410 | sinit 80047470; dup double .sdata2 4330000080000000 @804DA408/804DA458 (9 gap(s)) |
| 49 | 800474B8 | 8004D0A0 | 20 | high | 8004D078 | dataselect.cpp | `.data` 803346EC-803348C0<br>`.sdata` 804D05EC-804D05EF<br>`.sdata2` 804DA410-804DA468 | sinit 8004D078; dup float .sdata2 3f800000 @804DA418/804DA468 (29 gap(s)) |
| 50 | 8004D0A0 | 8004D7FC | 25 | high | 8004D7C0 |  | `.sdata2` 804DA468-804DA478 | sinit 8004D7C0; dup double .sdata2 4330000080000000 @804DA470/804DA498 (6 gap(s)) |
| 51 | 8004D7FC | 800510C8 | 20 | high | 800510A0 |  | `.data` 80335C0C-80335C2C<br>`.sdata2` 804DA478-804DA4B0 | sinit 800510A0 |
| 52 | 800510C8 | 80055B30 | 57 | high | 80055ACC |  | `.data` 80335D00-80338564<br>`.sdata2` 804DA4B0-804DA4B8 | sinit 80055ACC |
| 53 | 80055B30 | 80057CFC | 26 | high |  |  | `.data` 803385E0-80338607<br>`.sdata2` 804DA4B8-804DA4C8 | dup float .sdata2 00000000 @804DA4C0/804DA4D0 (1 gap(s)); dup float .sdata2 3f800000 @804DA4C4/804DA4DC (1 gap(s)) |
| 54 | 80057CFC | 80058354 | 8 | high | 8005833C |  | `.sdata2` 804DA4C8-804DA510 | sinit 8005833C |
| 55 | 80058354 | 80058368 | 3 | high | 80058364 |  |  | sinit 80058364 |
| 56 | 80058368 | 8005AB04 (8005A944..8005AB04) | 32 | low |  | s3dmodel.cpp | `.sdata2` 804DA510-804DA530 | dup float .sdata2 00000000 @804DA510/804DA548 (5 gap(s)); different __FILE__ s3dmodel.cpp/keyframe.cpp (5 gap(s)) |
| 57 | 8005AB04 (8005A944..8005AB04) | 8005BB74 (8005B660..8005BFA0) | 8 | low |  | keyframe.cpp | `.sdata2` 804DA530-804DA550 | dup float .sdata2 00000000 @804DA548/804DA550 (6 gap(s)) |
| 58 | 8005BB74 (8005B660..8005BFA0) | 8005C2D4 | 8 | low | 8005C2C8 |  | `.sdata2` 804DA550-804DA560 | sinit 8005C2C8 |
| 59 | 8005C2D4 | 8005C7AC (8005C760..8005C7AC) | 4 | medium |  |  | `.sdata2` 804DA560-804DA578 | dup float .sdata2 3f800000 @804DA564/804DA578 (2 gap(s)) |
| 60 | 8005C7AC (8005C760..8005C7AC) | 8005CD84 | 9 | medium |  |  | `.sdata2` 804DA578-804DA598 | dup double .sdata2 4330000000000000 @804DA580/804DA5A0 (1 gap(s)); dup float .sdata2 00000000 @804DA588/804DA598 (1 gap(s)) |
| 61 | 8005CD84 | 8005CEBC | 5 | high |  |  | `.sdata2` 804DA598-804DA5A8 | dup float .sdata2 00000000 @804DA598/804DA5A8 (1 gap(s)); dup float .sdata2 3f800000 @804DA59C/804DA5B8 (1 gap(s)) |
| 62 | 8005CEBC | 8005D3A4 | 4 | high | 8005D370 |  | `.sdata2` 804DA5A8-804DA5C8 | sinit 8005D370; dup float .sdata2 00000000 @804DA5A8/804DA5CC (4 gap(s)) |
| 63 | 8005D3A4 | 8005E0C0 | 22 | high | 8005E080 |  | `.sdata2` 804DA5C8-804DA5E8 | sinit 8005E080; dup float .sdata2 00000000 @804DA5CC/804DA5E8 (19 gap(s)) |
| 64 | 8005E0C0 | 8005E6FC (8005E550..8005E6FC) | 4 | medium |  |  | `.sdata2` 804DA5E8-804DA5F0 | dup float .sdata2 00000000 @804DA5E8/804DA5F0 (2 gap(s)) |
| 65 | 8005E6FC (8005E550..8005E6FC) | 8005E9EC (8005E7FC..8005E9EC) | 5 | low |  |  | `.sdata2` 804DA5F0-804DA608 | dup float .sdata2 00000000 @804DA5F0/804DA60C (5 gap(s)) |
| 66 | 8005E9EC (8005E7FC..8005E9EC) | 8005EF84 | 1 | low |  |  | `.sdata2` 804DA608-804DA610 | dup float .sdata2 00000000 @804DA60C/804DA610 (1 gap(s)) |
| 67 | 8005EF84 | 8005F280 (8005F098..8005F280) | 2 | medium |  |  | `.sdata2` 804DA610-804DA628 | dup float .sdata2 00000000 @804DA610/804DA628 (2 gap(s)); dup float .sdata2 44200000 @804DA618/804DA62C (2 gap(s)) |
| 68 | 8005F280 (8005F098..8005F280) | 8005FDD4 (8005FD80..8005FDD4) | 8 | medium |  |  | `.sdata2` 804DA628-804DA638 | dup float .sdata2 00000000 @804DA628/804DA640 (2 gap(s)) |
| 69 | 8005FDD4 (8005FD80..8005FDD4) | 80060254 (80060200..800602B0) | 2 | medium |  |  | `.sdata2` 804DA638-804DA650 | dup float .sdata2 00000000 @804DA640/804DA650 (3 gap(s)); dup float .sdata2 3f800000 @804DA64C/804DA65C (3 gap(s)) |
| 70 | 80060254 (80060200..800602B0) | 800605BC (800604EC..800605BC) | 6 | low |  |  | `.sdata2` 804DA650-804DA670 | dup float .sdata2 00000000 @804DA650/804DA670 (4 gap(s)) |
| 71 | 800605BC (800604EC..800605BC) | 80060C10 (80060A9C..80060E70) | 5 | low |  |  | `.sdata2` 804DA670-804DA680 | dup float .sdata2 00000000 @804DA670/804DA684 (9 gap(s)) |
| 72 | 80060C10 (80060A9C..80060E70) | 80061814 (80061814..80062EE8) | 10 | low |  |  | `.sdata2` 804DA680-804DA698 | dup float .sdata2 00000000 @804DA684/804DA6A0 (26 gap(s)) |
| 73 | 80061814 (80061814..80062EE8) | 80066DB8 | 46 | low | 80066D84 | readfile.cpp | `.data` 8033ACE4-8033B0E8<br>`.sdata` 804D0814-804D0859<br>`.sdata2` 804DA698-804DA6C0 | sinit 80066D84; dup float .sdata2 00000000 @804DA6A0/804DA6C0 (29 gap(s)) |
| 74 | 80066DB8 | 800677D0 (8006775C..800677D0) | 14 | medium |  |  | `.sdata2` 804DA6C0-804DA6C8 | dup float .sdata2 00000000 @804DA6C0/804DA6C8 (2 gap(s)); dup float .sdata2 3f800000 @804DA6C4/804DA6CC (2 gap(s)) |
| 75 | 800677D0 (8006775C..800677D0) | 80068F04 (80068CD8..80069148) | 32 | low |  |  | `.sdata2` 804DA6C8-804DA6E8 | dup float .sdata2 3f800000 @804DA6CC/804DA6E8 (10 gap(s)); dup float .sdata2 00000000 @804DA6C8/804DA6F0 (10 gap(s)) |
| 76 | 80068F04 (80068CD8..80069148) | 8006AD00 | 59 | low | 8006AC14 | character.cpp | `.data` 8033B1B0-8034B3E3<br>`.sdata2` 804DA6E8-804DA728 | sinit 8006AC14 + 4 thunk(s); dup float .sdata2 3f800000 @804DA6E8/804DA73C (47 gap(s)) |
| 77 | 8006AD00 | 8006BD40 | 36 | high | 8006BB94 |  | `.data` 8034B738-8034B741<br>`.sdata2` 804DA728-804DA740 | sinit 8006BB94 + 4 thunk(s) |
| 78 | 8006BD40 | 8006C0D8 | 13 | high | 8006C054 |  | `.data` 8034B998-8034B9A1<br>`.sdata2` 804DA740-804DA748 | sinit 8006C054 + 2 thunk(s), 1 literal-linked/inline function(s) |
| 79 | 8006C0D8 | 8006DDC8 | 43 | high | 8006DBE4 |  | `.data` 8034BD54-8034BD7F<br>`.sdata` 804D1DC0-804D1DD7<br>`.sdata2` 804DA748-804DA798 | sinit 8006DBE4 + 5 thunk(s); dup float .sdata2 00000000 @804DA77C/804DA798 (12 gap(s)) |
| 80 | 8006DDC8 | 8006F298 | 28 | high | 8006F0A4 |  | `.data` 8034C150-8034C159<br>`.sdata2` 804DA798-804DA7E8 | sinit 8006F0A4 + 1 thunk(s); dup float .sdata2 00000000 @804DA798/804DA7E8 (10 gap(s)) |
| 81 | 8006F298 | 8006F9D4 | 15 | high | 8006F958 |  | `.data` 8034C3B4-8034C3BD<br>`.sdata` 804D1E64-804D1E7B<br>`.sdata2` 804DA7E8-804DA7F8 | sinit 8006F958 + 2 thunk(s); dup float .sdata2 3f800000 @804DA7F4/804DA7FC (9 gap(s)) |
| 82 | 8006F9D4 | 80070398 | 18 | high | 800702E4 |  | `.data` 8034C644-8034C66F<br>`.sdata2` 804DA7F8-804DA818 | sinit 800702E4 + 3 thunk(s); dup float .sdata2 00000000 @804DA800/804DA844 (7 gap(s)) |
| 83 | 80070398 | 80071920 | 40 | high | 800716D4 |  | `.data` 8034CA6C-8034CA76<br>`.sdata2` 804DA818-804DA860 | sinit 800716D4 + 6 thunk(s) |
| 84 | 80071920 | 80071DC8 | 11 | high | 80071D84 |  | `.data` 8034CCA4-8034CCCF<br>`.sdata2` 804DA860-804DA868 | sinit 80071D84 + 1 thunk(s); dup s .data 'Koga::Observer<Koga::...' @8034CCA4/8034CEBC (8 gap(s)) |
| 85 | 80071DC8 | 80072094 | 11 | high | 80072048 |  | `.data` 8034CEBC-8034CEE7 | sinit 80072048 + 2 thunk(s) |
| 86 | 80072094 | 80073A18 | 23 | high | 800739DC |  | `.sdata2` 804DA868-804DA880 | sinit 800739DC; dup float .sdata2 00000000 @804DA868/804DA880 (16 gap(s)) |
| 87 | 80073A18 | 80076D98 (80076C2C..80076D98) | 35 | low |  |  | `.data` 80351AA8-80351EA8<br>`.sdata2` 804DA880-804DA8B8 | dup double .sdata2 4330000000000000 @804DA890/804DA8E8 (5 gap(s)); dup float .sdata2 00000000 @804DA880/804DA8B8 (5 gap(s)) |
| 88 | 80076D98 (80076C2C..80076D98) | 800776CC | 15 | low | 800776A4 |  | `.sdata2` 804DA8B8-804DA8F8 | sinit 800776A4; dup float .sdata2 bf800000 @804DA8F0/804DA8F8 (8 gap(s)) |
| 89 | 800776CC | 800782C0 (8007827C..800785C4) | 14 | low |  |  | `.sdata2` 804DA8F8-804DA908 | dup float .sdata2 00000000 @804DA900/804DA914 (4 gap(s)); dup float .sdata2 3f800000 @804DA904/804DA918 (4 gap(s)) |
| 90 | 800782C0 (8007827C..800785C4) | 80078D14 (80078CB0..80078D14) | 15 | low |  |  | `.sdata` 804D2000-804D2008<br>`.sdata2` 804DA908-804DA938 | dup float .sdata2 00000000 @804DA914/804DA93C (3 gap(s)); dup float .sdata2 3f800000 @804DA918/804DA938 (3 gap(s)) |
| 91 | 80078D14 (80078CB0..80078D14) | 8007939C | 2 | medium |  |  | `.data` 80351EA8-80351EC8<br>`.sdata2` 804DA938-804DA960 | dup float .sdata2 00000000 @804DA93C/804DA960 (1 gap(s)); dup float .sdata2 3f800000 @804DA938/804DA964 (1 gap(s)) |
| 92 | 8007939C | 8007A368 | 16 | high |  |  | `.data` 80351EC8-80351EF8<br>`.sdata` 804D2010-804D2015<br>`.sdata2` 804DA960-804DA988 | dup float .sdata2 00000000 @804DA960/804DA988 (1 gap(s)); dup float .sdata2 3f800000 @804DA964/804DA98C (1 gap(s)) |
| 93 | 8007A368 | 8007B19C (8007B05C..8007B19C) | 12 | low |  |  | `.sdata2` 804DA988-804DA9C8 | dup float .sdata2 00000000 @804DA988/804DA9C8 (5 gap(s)); dup float .sdata2 3f800000 @804DA98C/804DA9D0 (5 gap(s)) |
| 94 | 8007B19C (8007B05C..8007B19C) | 8007BA58 (8007B810..8007BDA4) | 8 | low |  |  | `.sdata2` 804DA9C8-804DA9F0 | dup float .sdata2 40000000 @804DA9D4/804DA9F8 (14 gap(s)); dup float .sdata2 00000000 @804DA9C8/804DAA04 (15 gap(s)) |
| 95 | 8007BA58 (8007B810..8007BDA4) | 8007CCA4 (8007CCA4..8007CD6C) | 14 | low |  |  | `.sdata2` 804DA9F0-804DAA20 | dup float .sdata2 00000000 @804DAA04/804DAA20 (4 gap(s)); dup float .sdata2 40000000 @804DA9F8/804DAA24 (5 gap(s)) |
| 96 | 8007CCA4 (8007CCA4..8007CD6C) | 8007D438 (8007D310..8007D5F0) | 13 | low |  |  | `.sdata2` 804DAA20-804DAA30 | dup double .sdata2 4330000080000000 @804DAA28/804DAA30 (6 gap(s)); dup float .sdata2 00000000 @804DAA20/804DAA38 (6 gap(s)) |
| 97 | 8007D438 (8007D310..8007D5F0) | 8007EE68 (8007ED8C..8007F010) | 21 | low |  |  | `.data` 80351F48-80351F85<br>`.sdata2` 804DAA30-804DAA70 | dup float .sdata2 00000000 @804DAA38/804DAA70 (9 gap(s)); dup float .sdata2 3f800000 @804DAA3C/804DAA74 (9 gap(s)) |
| 98 | 8007EE68 (8007ED8C..8007F010) | 8007F5DC (8007F53C..8007F74C) | 12 | low |  |  | `.sdata2` 804DAA70-804DAA80 | dup float .sdata2 00000000 @804DAA70/804DAA80 (6 gap(s)); dup float .sdata2 3f800000 @804DAA74/804DAA8C (6 gap(s)) |
| 99 | 8007F5DC (8007F53C..8007F74C) | 80081308 (80081064..80081308) | 25 | low |  |  | `.data` 80351F88-80351FD8<br>`.sdata2` 804DAA80-804DAAB8 | dup float .sdata2 00000000 @804DAA80/804DAAB8 (6 gap(s)); dup double .sdata2 4330000000000000 @804DAA98/804DAAD0 (6 gap(s)) |
| 100 | 80081308 (80081064..80081308) | 8008279C | 20 | low | 80082790 |  | `.sdata2` 804DAAB8-804DAB08 | sinit 80082790; dup double .sdata2 4330000000000000 @804DAAD0/804DAB10 (5 gap(s)) |
| 101 | 8008279C | 80083F30 (800839C0..80083F60) | 19 | low |  |  | `.sdata2` 804DAB08-804DAB18 | dup float .sdata2 00000000 @804DAB08/804DAB18 (9 gap(s)) |
| 102 | 80083F30 (800839C0..80083F60) | 80084070 | 4 | low |  |  | `.sdata2` 804DAB18-804DAB20 | dup float .sdata2 00000000 @804DAB18/804DAB20 (1 gap(s)); dup float .sdata2 42200000 @804DAB1C/804DAB54 (1 gap(s)) |
| 103 | 80084070 | 80084DA4 | 15 | high | 80084D70 |  | `.sdata2` 804DAB20-804DAB88 | sinit 80084D70; dup double .sdata2 4330000000000000 @804DAB70/804DABA0 (5 gap(s)) |
| 104 | 80084DA4 | 80085B8C (800859EC..80085B8C) | 6 | medium |  |  | `.sdata` 804D2090-804D2097<br>`.sdata2` 804DAB88-804DABD0 | dup float .sdata2 00000000 @804DAB88/804DABD0 (2 gap(s)); dup double .sdata2 4330000000000000 @804DABA0/804DABE8 (2 gap(s)) |
| 105 | 80085B8C (800859EC..80085B8C) | 800865F4 (800865F4..80086678) | 8 | medium |  |  | `.sdata` 804D20B0-804D20B7<br>`.sdata2` 804DABD0-804DABF8 | dup float .sdata2 00000000 @804DABD0/804DABF8 (3 gap(s)); dup double .sdata2 4330000000000000 @804DABE8/804DAC00 (3 gap(s)) |
| 106 | 800865F4 (800865F4..80086678) | 8008738C (80086F9C..8008738C) | 18 | low |  |  | `.sdata2` 804DABF8-804DAC10 | dup float .sdata2 00000000 @804DABF8/804DAC10 (8 gap(s)); dup double .sdata2 4330000000000000 @804DAC00/804DAC58 (8 gap(s)) |
| 107 | 8008738C (80086F9C..8008738C) | 80088294 (800881D0..800883E0) | 10 | low |  |  | `.sdata2` 804DAC10-804DAC68 | dup float .sdata2 00000000 @804DAC10/804DAC68 (6 gap(s)); dup float .sdata2 3f800000 @804DAC14/804DAC70 (6 gap(s)) |
| 108 | 80088294 (800881D0..800883E0) | 800889F4 (80088930..80088ABC) | 10 | low |  |  | `.sdata2` 804DAC68-804DAC80 | dup float .sdata2 00000000 @804DAC68/804DAC80 (5 gap(s)); dup float .sdata2 3f800000 @804DAC70/804DAC88 (5 gap(s)) |
| 109 | 800889F4 (80088930..80088ABC) | 80088F8C (80088EB0..80088FF4) | 8 | low |  |  | `.sdata2` 804DAC80-804DACB8 | dup float .sdata2 3f800000 @804DAC88/804DACB8 (4 gap(s)); dup float .sdata2 00000000 @804DAC80/804DACC8 (4 gap(s)) |
| 110 | 80088F8C (80088EB0..80088FF4) | 800895A8 | 8 | low |  |  | `.sdata2` 804DACB8-804DACE8 | dup double .sdata2 4330000000000000 @804DACD8/804DACF0 (1 gap(s)); dup float .sdata2 00000000 @804DACC8/804DACE8 (1 gap(s)) |
| 111 | 800895A8 | 8008971C | 4 | high |  |  | `.sdata2` 804DACE8-804DACF8 | dup float .sdata2 3f800000 @804DACEC/804DACFC (1 gap(s)); dup float .sdata2 00000000 @804DACE8/804DAD28 (3 gap(s)) |
| 112 | 8008971C | 80089BD8 | 9 | high | 80089BA4 |  | `.sdata2` 804DACF8-804DAD30 | sinit 80089BA4; dup float .sdata2 00000000 @804DAD28/804DAD34 (4 gap(s)) |
| 113 | 80089BD8 | 8008A700 | 11 | high |  |  | `.sdata` 804D2108-804D210D<br>`.sdata2` 804DAD30-804DAD58 | dup double .sdata2 4330000000000000 @804DAD40/804DAD80 (1 gap(s)); dup float .sdata2 00000000 @804DAD34/804DAD58 (1 gap(s)) |
| 114 | 8008A700 | 8008B8F0 | 13 | high |  |  | `.sdata` 804D2130-804D2136<br>`.sdata2` 804DAD58-804DADB0 | dup double .sdata2 4330000000000000 @804DAD80/804DADB8 (1 gap(s)); dup float .sdata2 00000000 @804DAD58/804DADC0 (1 gap(s)) |
| 115 | 8008B8F0 | 8008C85C | 15 | high |  |  | `.sdata2` 804DADB0-804DADD0 | dup float .sdata2 00000000 @804DADC0/804DADD0 (1 gap(s)); dup double .sdata2 4330000000000000 @804DADB8/804DADE8 (4 gap(s)) |
| 116 | 8008C85C | 8008CD1C | 4 | high |  |  | `.sdata2` 804DADD0-804DADF0 | dup double .sdata2 4330000000000000 @804DADE8/804DAE28 (1 gap(s)); dup float .sdata2 3f800000 @804DADD8/804DADF4 (1 gap(s)) |
| 117 | 8008CD1C | 80092568 | 32 | high |  |  | `.data` 803522E0-80352344<br>`.sdata2` 804DADF0-804DAEA8 | dup float .sdata2 00000000 @804DADF0/804DAEAC (1 gap(s)); dup float .sdata2 3f800000 @804DADF4/804DAEB4 (1 gap(s)) |
| 118 | 80092568 | 80093674 (8009359C..80093674) | 18 | low |  |  | `.sdata` 804D2180-804D219B<br>`.sdata2` 804DAEA8-804DAED0 | dup float .sdata2 00000000 @804DAEAC/804DAEDC (4 gap(s)); dup float .sdata2 3f800000 @804DAEB4/804DAED8 (4 gap(s)) |
| 119 | 80093674 (8009359C..80093674) | 80093C5C (80093A14..80094044) | 3 | low |  |  | `.sdata2` 804DAED0-804DAEE0 | dup float .sdata2 00000000 @804DAEDC/804DAEE0 (7 gap(s)); dup float .sdata2 3f800000 @804DAED8/804DAEE4 (7 gap(s)) |
| 120 | 80093C5C (80093A14..80094044) | 80094F94 (80094F94..80094FD0) | 8 | low |  |  | `.sdata2` 804DAEE0-804DAF28 | dup double .sdata2 4330000000000000 @804DAF20/804DAF80 (2 gap(s)); dup float .sdata2 00000000 @804DAEE0/804DAF2C (2 gap(s)) |
| 121 | 80094F94 (80094F94..80094FD0) | 80097244 | 39 | medium |  |  | `.sdata2` 804DAF28-804DAF88 | dup double .sdata2 4330000000000000 @804DAF80/804DAF90 (1 gap(s)); dup float .sdata2 00000000 @804DAF2C/804DAF88 (1 gap(s)) |
| 122 | 80097244 | 800987FC (800985A0..800987FC) | 32 | low |  |  | `.sdata2` 804DAF88-804DAFC0 | dup float .sdata2 00000000 @804DAF88/804DAFCC (10 gap(s)) |
| 123 | 800987FC (800985A0..800987FC) | 80098EDC | 11 | low | 80098EA0 |  | `.data` 8035520C-80355215<br>`.sdata2` 804DAFC0-804DAFE0 | sinit 80098EA0; dup float .sdata2 00000000 @804DAFCC/804DAFEC (4 gap(s)) |
| 124 | 80098EDC | 800999CC (800998F4..800999CC) | 14 | low |  |  | `.sdata2` 804DAFE0-804DB038 | dup float .sdata2 00000000 @804DAFEC/804DB050 (6 gap(s)); dup float .sdata2 3f800000 @804DAFF0/804DB04C (6 gap(s)) |
| 125 | 800999CC (800998F4..800999CC) | 80099C64 (80099BC4..80099C64) | 5 | low |  |  | `.sdata2` 804DB038-804DB070 | dup double .sdata2 4330000000000000 @804DB068/804DB088 (3 gap(s)); dup float .sdata2 3f000000 @804DB058/804DB084 (3 gap(s)) |
| 126 | 80099C64 (80099BC4..80099C64) | 8009A05C (80099F88..8009A05C) | 5 | low |  |  | `.sdata2` 804DB070-804DB0A4 | dup float .sdata2 00000000 @804DB07C/804DB0A8 (4 gap(s)); dup float .sdata2 3f800000 @804DB098/804DB0A4 (4 gap(s)) |
| 127 | 8009A05C (80099F88..8009A05C) | 8009A444 (8009A370..8009A444) | 5 | low |  |  | `.sdata2` 804DB0A4-804DB0CC | dup float .sdata2 00000000 @804DB0A8/804DB0D4 (4 gap(s)); dup float .sdata2 3f800000 @804DB0A4/804DB0D8 (4 gap(s)) |
| 128 | 8009A444 (8009A370..8009A444) | 8009AB50 (8009A874..8009AB50) | 10 | low |  |  | `.data` 80355A28-80355A32<br>`.sdata2` 804DB0CC-804DB100 | dup float .sdata2 3f800000 @804DB0D8/804DB100 (7 gap(s)); dup float .sdata2 00000000 @804DB0D4/804DB110 (7 gap(s)) |
| 129 | 8009AB50 (8009A874..8009AB50) | 8009B678 | 31 | low | 8009B534 |  | `.sdata` 804D2534-804D2542<br>`.sdata2` 804DB100-804DB120 | sinit 8009B534 + 3 thunk(s) |
| 130 | 8009B678 | 8009BC0C | 12 | medium |  |  | `.data` 80355C48-80355C52<br>`.sdata` 804D2580-804D259F | end of thunk run before 8009BC0C |
| 131 | 8009BC0C | 8009CAF8 (8009C968..8009CAF8) | 20 | low |  |  | `.data` 80355F20-80355F29<br>`.sdata` 804D2608-804D2626<br>`.sdata2` 804DB120-804DB188 | dup float .sdata2 41200000 @804DB15C/804DB190 (4 gap(s)); dup float .sdata2 42480000 @804DB170/804DB18C (4 gap(s)) |
| 132 | 8009CAF8 (8009C968..8009CAF8) | 8009D448 | 19 | low | 8009D304 |  | `.sdata` 804D26A0-804D26C6<br>`.sdata2` 804DB188-804DB1A0 | sinit 8009D304 + 1 thunk(s), 2 literal-linked/inline function(s) |
| 133 | 8009D448 | 8009D848 | 10 | medium |  |  | `.data` 80356654-803566A6<br>`.sdata` 804D26E8-804D2707<br>`.sdata2` 804DB1A0-804DB1A8 | end of thunk run before 8009D848; dup float .sdata2 00000000 @804DB1A4/804DB1B8 (9 gap(s)) |
| 134 | 8009D848 | 8009DD18 | 7 | medium |  |  | `.sdata` 804D274C-804D2751<br>`.sdata2` 804DB1A8-804DB1C8 | end of thunk run before 8009DD18; dup float .sdata2 00000000 @804DB1B8/804DB1D0 (10 gap(s)) |
| 135 | 8009DD18 | 8009E024 | 9 | medium |  |  | `.sdata` 804D2798-804D27A7<br>`.sdata2` 804DB1C8-804DB1E0 | end of thunk run before 8009E024; dup double .sdata2 4330000000000000 @804DB1D8/804DB228 (14 gap(s)) |
| 136 | 8009E024 | 800A0658 | 64 | medium | 800A01E4 |  | `.data` 803574BC-8035754C<br>`.sdata` 804D2828-804D2840<br>`.sdata2` 804DB1E0-804DB250 | sinit 800A01E4 + 3 thunk(s); dup float .sdata2 00000000 @804DB1E8/804DB270 (12 gap(s)) |
| 137 | 800A0658 | 800A1F28 | 32 | high | 800A1D04 |  | `.data` 8035797C-80357985<br>`.sdata` 804D2880-804D2886<br>`.sdata2` 804DB250-804DB2B8 | sinit 800A1D04 + 1 thunk(s) |
| 138 | 800A1F28 | 800A2218 | 9 | high | 800A21AC |  | `.data` 80357BD8-80357BE2 | sinit 800A21AC |
| 139 | 800A2218 | 800A3BC0 | 34 | high | 800A39FC |  | `.data` 80357FBC-80357FC5<br>`.sdata` 804D2900-804D2916<br>`.sdata2` 804DB2B8-804DB310 | sinit 800A39FC + 1 thunk(s); dup float .sdata2 00000000 @804DB2BC/804DB318 (5 gap(s)) |
| 140 | 800A3BC0 | 800A7120 | 68 | high | 800A6BB4 |  | `.data` 80358A7C-80358B31<br>`.sdata` 804D29B0-804D2A02<br>`.sdata2` 804DB310-804DB388 | sinit 800A6BB4 + 1 thunk(s); dup float .sdata2 00000000 @804DB318/804DB38C (4 gap(s)) |
| 141 | 800A7120 | 800A8A3C | 27 | high | 800A8850 |  | `.data` 80358E38-80358FCB<br>`.sdata` 804D2A4C-804D2A50<br>`.sdata2` 804DB388-804DB3E8 | sinit 800A8850; dup float .sdata2 00000000 @804DB38C/804DB3EC (3 gap(s)) |
| 142 | 800A8A3C | 800A9C7C | 25 | high | 800A9B18 |  | `.data` 80359234-803593C2<br>`.sdata` 804D2A98-804D2AA7<br>`.sdata2` 804DB3E8-804DB430 | sinit 800A9B18 + 1 thunk(s) |
| 143 | 800A9C7C | 800AA128 | 11 | high | 800AA0B4 |  | `.data` 80359530-8035953B<br>`.sdata2` 804DB430-804DB448 | sinit 800AA0B4 + 1 thunk(s) |
| 144 | 800AA128 | 800AB0C0 | 19 | high |  |  | `.data` 8035993C-8035995C<br>`.sdata` 804D2AF0-804D2AF8<br>`.sdata2` 804DB448-804DB460 | dup float .sdata2 00000000 @804DB448/804DB460 (1 gap(s)) |
| 145 | 800AB0C0 | 800AB71C (800AB6C4..800AB71C) | 8 | medium |  |  | `.sdata2` 804DB460-804DB478 | dup float .sdata2 00000000 @804DB460/804DB47C (2 gap(s)); dup float .sdata2 3f800000 @804DB46C/804DB478 (2 gap(s)) |
| 146 | 800AB71C (800AB6C4..800AB71C) | 800AC194 (800AC0F0..800AC374) | 11 | low |  |  | `.data` 803599A8-803599C8<br>`.sdata2` 804DB478-804DB4C8 | dup float .sdata2 00000000 @804DB47C/804DB4C8 (8 gap(s)); dup float .sdata2 3f800000 @804DB478/804DB4E4 (8 gap(s)) |
| 147 | 800AC194 (800AC0F0..800AC374) | 800ACFC4 (800ACB38..800ACFC4) | 14 | low |  |  | `.sdata2` 804DB4C8-804DB4F0 | dup float .sdata2 00000000 @804DB4C8/804DB4F0 (9 gap(s)) |
| 148 | 800ACFC4 (800ACB38..800ACFC4) | 800AD028 (800ACFE8..800AD3C0) | 2 | low |  |  | `.sdata2` 804DB4F0-804DB4F4 | dup float .sdata2 00000000 @804DB4F0/804DB4FC (7 gap(s)) |
| 149 | 800AD028 (800ACFE8..800AD3C0) | 800AD5AC (800AD504..800AD5AC) | 8 | low |  |  | `.sdata2` 804DB4F4-804DB508 | dup float .sdata2 00000000 @804DB4FC/804DB50C (3 gap(s)); dup float .sdata2 3f800000 @804DB4F8/804DB518 (3 gap(s)) |
| 150 | 800AD5AC (800AD504..800AD5AC) | 800B9D1C | 73 | medium | 800B9D04 |  | `.data` 80359ACC-80359CE3<br>`.sdata` 804D2C7C-804D2C82<br>`.sdata2` 804DB508-804DB5F8 | sinit 800B9D04; dup double .sdata2 4330000080000000 @804DB520/804DB620 (34 gap(s)) |
| 151 | 800B9D1C | 800BCF38 (800BC9FC..800BCF38) | 110 | low |  |  | `.data` 8035A040-8035A04C<br>`.sdata` 804D2CE0-804D2CF8<br>`.sdata2` 804DB5F8-804DB658 | dup float .sdata2 00000000 @804DB640/804DB658 (14 gap(s)) |
| 152 | 800BCF38 (800BC9FC..800BCF38) | 800BE4B8 | 13 | low |  |  | `.sdata2` 804DB658-804DB680 | dup float .sdata2 00000000 @804DB658/804DB680 (1 gap(s)); dup float .sdata2 3f800000 @804DB664/804DB684 (1 gap(s)) |
| 153 | 800BE4B8 | 800BEA6C (800BE59C..800BEA6C) | 11 | low |  |  | `.sdata2` 804DB680-804DB688 | dup float .sdata2 00000000 @804DB680/804DB688 (11 gap(s)) |
| 154 | 800BEA6C (800BE59C..800BEA6C) | 800BED48 (800BEB88..800BED48) | 7 | low |  |  | `.sdata2` 804DB688-804DB68C | dup float .sdata2 00000000 @804DB688/804DB698 (7 gap(s)) |
| 155 | 800BED48 (800BEB88..800BED48) | 800C1EBC (800C1B84..800C1F08) | 83 | low |  |  | `.data` 8035A1BC-8035A310<br>`.sdata` 804D2D74-804D2DBF<br>`.sdata2` 804DB690-804DB6B8 | dup float .sdata2 00000000 @804DB698/804DB6B8 (17 gap(s)) |
| 156 | 800C1EBC (800C1B84..800C1F08) | 800C2260 (800C211C..800C2798) | 12 | low |  |  | `.data` 8035A3C8-8035A3D2<br>`.sdata2` 804DB6B8-804DB6C8 | dup s .data 'path_name' @8035A3C8/8035A66C (27 gap(s)) |
| 157 | 800C2260 (800C211C..800C2798) | 800C35F8 | 51 | low | 800C3524 |  | `.data` 8035A66C-8035A846<br>`.sdata` 804D2EB4-804D2EED | sinit 800C3524 + 1 thunk(s) |
| 158 | 800C35F8 | 800C503C | 49 | high | 800C4F04 |  | `.data` 8035A9F0-8035A9FA<br>`.sdata` 804D2F38-804D2F4F<br>`.sdata2` 804DB6C8-804DB6D0 | sinit 800C4F04 + 1 thunk(s) |
| 159 | 800C503C | 800C5A8C | 16 | high | 800C59F0 |  | `.data` 8035AC0C-8035AC1A<br>`.sdata2` 804DB6D0-804DB718 | sinit 800C59F0; dup float .sdata2 3f800000 @804DB6D4/804DB724 (4 gap(s)) |
| 160 | 800C5A8C | 800C6980 | 39 | high | 800C67DC |  | `.data` 8035AEE4-8035AEFB<br>`.sdata` 804D2FA4-804D2FC9<br>`.sdata2` 804DB718-804DB738 | sinit 800C67DC + 3 thunk(s); dup float .sdata2 00000000 @804DB72C/804DB754 (21 gap(s)) |
| 161 | 800C6980 | 800C9B38 | 101 | high | 800C989C |  | `.data` 8035B618-8035B634<br>`.sdata` 804D3084-804D30AB<br>`.sdata2` 804DB738-804DB770 | sinit 800C989C + 10 thunk(s) |
| 162 | 800C9B38 | 800CACE8 | 32 | high | 800CAC3C |  | `.data` 8035BD8C-8035BDB7 | sinit 800CAC3C + 2 thunk(s) |
| 163 | 800CACE8 | 800CB928 | 21 | high | 800CB7F4 |  | `.data` 8035C13C-8035C151<br>`.sdata2` 804DB770-804DB7A8 | sinit 800CB7F4; dup float .sdata2 00000000 @804DB794/804DB7AC (32 gap(s)) |
| 164 | 800CB928 | 800CCDC8 | 47 | high | 800CCA3C |  | `.data` 8035C5F0-8035C5FB<br>`.sdata` 804D3214-804D32AA<br>`.sdata2` 804DB7A8-804DB7C8 | sinit 800CCA3C + 4 thunk(s); dup float .sdata2 00000000 @804DB7AC/804DB7C8 (18 gap(s)) |
| 165 | 800CCDC8 | 800CD9EC | 23 | high | 800CD8F0 |  | `.data` 8035CA84-8035CA8F<br>`.sdata2` 804DB7C8-804DB7E8 | sinit 800CD8F0; dup float .sdata2 00000000 @804DB7C8/804DB7EC (4 gap(s)) |
| 166 | 800CD9EC | 800CE97C | 23 | high | 800CE76C |  | `.data` 8035CC74-8035CDC5<br>`.sdata` 804D3310-804D3344<br>`.sdata2` 804DB7E8-804DB838 | sinit 800CE76C + 1 thunk(s); dup float .sdata2 3f800000 @804DB7F4/804DB840 (12 gap(s)) |
| 167 | 800CE97C | 800CF854 | 41 | high | 800CF6A8 |  | `.data` 8035D128-8035D133<br>`.sdata` 804D3350-804D3365<br>`.sdata2` 804DB838-804DB844 | sinit 800CF6A8 + 4 thunk(s); dup float .sdata2 3f800000 @804DB840/804DB868 (51 gap(s)) |
| 168 | 800CF854 | 800D317C | 122 | high | 800D2D74 |  | `.data` 8035D490-8035D670<br>`.sdata` 804D33DC-804D33EE<br>`.sdata2` 804DB848-804DB890 | sinit 800D2D74 + 15 thunk(s), 2 literal-linked/inline function(s); dup float .sdata2 00000000 @804DB858/804DB890 (13 gap(s)) |
| 169 | 800D317C | 800D3844 | 17 | high | 800D3778 |  | `.data` 8035E4C8-8035E4D5<br>`.sdata2` 804DB890-804DB898 | sinit 800D3778 |
| 170 | 800D3844 | 800D446C | 33 | high | 800D4338 |  | `.data` 8035E6B0-8035E6B9 | sinit 800D4338 + 1 thunk(s) |
| 171 | 800D446C | 800D4E04 | 25 | high | 800D4CA0 |  | `.data` 8035ED54-8035ED5D<br>`.sdata` 804D3554-804D3574<br>`.sdata2` 804DB898-804DB8B8 | sinit 800D4CA0 + 1 thunk(s) |
| 172 | 800D4E04 | 800D50AC | 11 | high | 800D5010 |  | `.data` 8035F024-8035F02E | sinit 800D5010 |
| 173 | 800D50AC | 800D52D0 | 6 | medium |  |  |  | end of thunk run before 800D52D0 |
| 174 | 800D52D0 | 800D59B4 | 13 | medium | 800D5970 |  | `.data` 8035F274-8035F290<br>`.sdata` 804D3600-804D360D | sinit 800D5970 + 1 thunk(s) |
| 175 | 800D59B4 | 800D6544 | 20 | high | 800D6320 |  | `.data` 8035F674-8035F69E<br>`.sdata` 804D3664-804D36C7<br>`.sdata2` 804DB8B8-804DB8D8 | sinit 800D6320 + 1 thunk(s); dup float .sdata2 00000000 @804DB8B8/804DB8D8 (6 gap(s)) |
| 176 | 800D6544 | 800D7B80 | 38 | high | 800D72D8 |  | `.sdata` 804D36CC-804D37C4<br>`.sdata2` 804DB8D8-804DB8F0 | sinit 800D72D8 + 2 thunk(s), 2 literal-linked/inline function(s); dup float .sdata2 3f800000 @804DB8E4/804DB8FC (6 gap(s)) |
| 177 | 800D7B80 | 800D8A08 | 14 | high | 800D893C |  | `.data` 80360218-80360221<br>`.sdata2` 804DB8F0-804DB920 | sinit 800D893C |
| 178 | 800D8A08 | 800D8D18 | 7 | high | 800D8CDC |  | `.data` 80360304-8036030D | sinit 800D8CDC |
| 179 | 800D8D18 | 800D98D8 | 31 | high | 800D97A4 |  | `.data` 80360830-8036083F<br>`.sdata` 804D384C-804D3890<br>`.sdata2` 804DB920-804DB948 | sinit 800D97A4 + 1 thunk(s); dup float .sdata2 00000000 @804DB920/804DB960 (48 gap(s)) |
| 180 | 800D98D8 | 800DB238 (800DA914..800DB238) | 66 | low |  |  | `.data` 80360F58-80360F6A<br>`.sdata` 804D3938-804D394D<br>`.sdata2` 804DB948-804DB968 | dup float .sdata2 00000000 @804DB960/804DB974 (46 gap(s)); dup float .sdata2 bf800000 @804DB964/804DB970 (46 gap(s)) |
| 181 | 800DB238 (800DA914..800DB238) | 800DBA3C | 13 | low | 800DB970 |  | `.data` 80361188-80361196<br>`.sdata2` 804DB968-804DB998 | sinit 800DB970; dup s .data 'JORReflexible' @80361188/80361340 (8 gap(s)) |
| 182 | 800DBA3C | 800DC148 | 15 | high | 800DC07C |  | `.data` 80361340-8036134E<br>`.sdata2` 804DB998-804DB9B8 | sinit 800DC07C; dup float .sdata2 00000000 @804DB9A0/804DB9B8 (7 gap(s)) |
| 183 | 800DC148 | 800DCC00 | 28 | high | 800DC97C |  | `.data` 8036147C-80361485<br>`.sdata` 804D3A10-804D3A20<br>`.sdata2` 804DB9B8-804DB9C8 | sinit 800DC97C |
| 184 | 800DCC00 | 800DDD54 | 44 | high | 800DDCB8 |  | `.data` 80361738-80361D1E<br>`.sdata` 804D3AC0-804D3AC8<br>`.sdata2` 804DB9C8-804DB9D0 | sinit 800DDCB8 |
| 185 | 800DDD54 | 800DEB2C | 27 | high | 800DEA28 |  | `.data` 8036210C-80362131<br>`.sdata` 804D3B38-804D3B53<br>`.sdata2` 804DB9D0-804DBA00 | sinit 800DEA28 + 1 thunk(s); dup float .sdata2 00000000 @804DB9D8/804DBA00 (4 gap(s)) |
| 186 | 800DEB2C | 800DF040 | 11 | high | 800DEFA4 |  | `.data` 803623DC-803623ED<br>`.sdata` 804D3B9C-804D3BA8<br>`.sdata2` 804DBA00-804DBA20 | sinit 800DEFA4; dup float .sdata2 00000000 @804DBA00/804DBA24 (3 gap(s)) |
| 187 | 800DF040 | 800E0B54 | 42 | high | 800E0684 |  | `.data` 8036260C-8036264D<br>`.sdata` 804D3BC0-804D3C4B<br>`.sdata2` 804DBA20-804DBA60 | sinit 800E0684 + 3 thunk(s); dup float .sdata2 00000000 @804DBA24/804DBA68 (14 gap(s)) |
| 188 | 800E0B54 | 800E4008 | 91 | high | 800E34F8 |  | `.data` 80362B88-80363368<br>`.sdata` 804D3C58-804D3D97<br>`.sdata2` 804DBA60-804DBA90 | sinit 800E34F8 + 1 thunk(s); dup float .sdata2 00000000 @804DBA68/804DBA90 (20 gap(s)) |
| 189 | 800E4008 | 800E61FC | 53 | high | 800E61C0 |  | `.data` 803639D0-80363BB1<br>`.sdata` 804D3DD0-804D3DFD<br>`.sdata2` 804DBA90-804DBA98 | sinit 800E61C0; dup float .sdata2 00000000 @804DBA90/804DBA98 (12 gap(s)) |
| 190 | 800E61FC | 800E82D8 | 45 | high | 800E8180 |  | `.sdata` 804D3E94-804D3EB2<br>`.sdata2` 804DBA98-804DBAF0 | sinit 800E8180 + 1 literal-linked/inline function(s); dup float .sdata2 00000000 @804DBA98/804DBAF4 (6 gap(s)) |
| 191 | 800E82D8 | 800ECFD4 (800E9548..800ECFD4) | 251 | low |  |  | `.data` 80363E70-80364030<br>`.sdata` 804D3EC0-804D3FB5<br>`.sdata2` 804DBAF0-804DBB20 | dup float .sdata2 00000000 @804DBAF4/804DBB30 (220 gap(s)); dup float .sdata2 3f800000 @804DBAF8/804DBB20 (220 gap(s)) |
| 192 | 800ECFD4 (800E9548..800ECFD4) | 800F1C58 (800F1BB0..800F1C58) | 261 | low |  |  | `.sdata` 804D3FD0-804D3FF0<br>`.sdata2` 804DBB20-804DBB68 | dup float .sdata2 3f800000 @804DBB20/804DBB6C (2 gap(s)); dup float .sdata2 40400000 @804DBB50/804DBB74 (2 gap(s)) |
| 193 | 800F1C58 (800F1BB0..800F1C58) | 800F3168 (800F30FC..800F3168) | 28 | low |  |  | `.sdata` 804D4060-804D408D<br>`.sdata2` 804DBB68-804DBBA0 | dup double .sdata2 4330000000000000 @804DBB98/804DBBA8 (4 gap(s)); dup float .sdata2 00000000 @804DBB90/804DBBA0 (8 gap(s)) |
| 194 | 800F3168 (800F30FC..800F3168) | 800F3628 (800F3590..800F3628) | 7 | low |  |  | `.sdata` 804D4090-804D40A5<br>`.sdata2` 804DBBA0-804DBBB0 | dup double .sdata2 4330000000000000 @804DBBA8/804DBBC8 (2 gap(s)); dup float .sdata2 00000000 @804DBBA0/804DBBB0 (2 gap(s)) |
| 195 | 800F3628 (800F3590..800F3628) | 800F44CC (800F4058..800F44CC) | 13 | low |  |  | `.sdata` 804D40A8-804D40AD<br>`.sdata2` 804DBBB0-804DBBE8 | dup double .sdata2 4330000000000000 @804DBBC8/804DBC28 (7 gap(s)); dup float .sdata2 00000000 @804DBBB0/804DBBEC (7 gap(s)) |
| 196 | 800F44CC (800F4058..800F44CC) | 800F59B8 (800F55B0..800F59B8) | 13 | low |  |  | `.data` 803662F4-80366354<br>`.sdata2` 804DBBE8-804DBC40 | dup float .sdata2 00000000 @804DBBEC/804DBC40 (5 gap(s)) |
| 197 | 800F59B8 (800F55B0..800F59B8) | 800F61AC | 31 | low | 800F60F0 |  | `.data` 803663F8-80366404<br>`.sdata2` 804DBC40-804DBC48 | sinit 800F60F0 + 10 thunk(s) |
| 198 | 800F61AC | 800F6884 | 29 | high | 800F6790 |  | `.data` 80366698-803666A4<br>`.sdata` 804D411C-804D4132<br>`.sdata2` 804DBC48-804DBC50 | sinit 800F6790 + 5 thunk(s) |
| 199 | 800F6884 | 800F71B0 | 21 | high | 800F7124 |  | `.data` 80366880-8036688C<br>`.sdata` 804D4160-804D4164<br>`.sdata2` 804DBC50-804DBC58 | sinit 800F7124 + 4 thunk(s) |
| 200 | 800F71B0 | 800F7A8C | 17 | high | 800F7990 |  | `.sdata` 804D41A0-804D41A7<br>`.sdata2` 804DBC58-804DBC68 | sinit 800F7990 |
| 201 | 800F7A8C | 800F8100 | 17 | high | 800F802C |  | `.sdata` 804D41C0-804D41C7<br>`.sdata2` 804DBC68-804DBC70 | sinit 800F802C + 1 thunk(s) |
| 202 | 800F8100 | 800F94F4 | 34 | high | 800F9388 |  | `.sdata` 804D426C-804D427B<br>`.sdata2` 804DBC70-804DBCA0 | sinit 800F9388 + 4 thunk(s) |
| 203 | 800F94F4 | 800FA614 | 31 | high | 800FA4F8 |  | `.sdata` 804D42AC-804D42B7<br>`.sdata2` 804DBCA0-804DBCA8 | sinit 800FA4F8 + 4 thunk(s) |
| 204 | 800FA614 | 800FA80C | 6 | high | 800FA7D0 |  | `.data` 8036798C-80367997<br>`.sdata2` 804DBCA8-804DBCB0 | sinit 800FA7D0 |
| 205 | 800FA80C | 800FAC18 | 17 | high | 800FAB94 |  | `.data` 80367BA0-80367BAB<br>`.sdata2` 804DBCB0-804DBCB8 | sinit 800FAB94 + 3 thunk(s) |
| 206 | 800FAC18 | 800FBE7C | 20 | high | 800FBD90 |  | `.sdata` 804D4364-804D4383<br>`.sdata2` 804DBCB8-804DBD00 | sinit 800FBD90 + 4 thunk(s); dup double .sdata2 4330000000000000 @804DBCD0/804DBD10 (13 gap(s)) |
| 207 | 800FBE7C | 800FCDA4 | 22 | high | 800FCCD8 |  | `.sdata` 804D43EC-804D4405<br>`.sdata2` 804DBD00-804DBD40 | sinit 800FCCD8 + 6 thunk(s); dup double .sdata2 4330000000000000 @804DBD10/804DBD60 (15 gap(s)) |
| 208 | 800FCDA4 | 800FDCAC | 28 | high | 800FDAE8 |  | `.data` 80368578-80368581<br>`.sdata` 804D4488-804D449A<br>`.sdata2` 804DBD40-804DBD70 | sinit 800FDAE8 + 1 thunk(s); dup float .sdata2 00000000 @804DBD40/804DBD8C (9 gap(s)) |
| 209 | 800FDCAC | 800FEBE0 | 35 | high | 800FEA4C |  | `.sdata` 804D44F4-804D4524<br>`.sdata2` 804DBD70-804DBDA8 | sinit 800FEA4C + 7 thunk(s); dup float .sdata2 00000000 @804DBD8C/804DBDA8 (17 gap(s)) |
| 210 | 800FEBE0 | 800FF79C | 33 | high | 800FF638 |  | `.sdata` 804D4574-804D45B4<br>`.sdata2` 804DBDA8-804DBDC8 | sinit 800FF638 + 7 thunk(s) |
| 211 | 800FF79C | 80100084 | 19 | high | 800FFF58 |  | `.data` 80369028-8036904D<br>`.sdata` 804D4610-804D4623 | sinit 800FFF58; dup s .data '/param/th/EnAtkPunch.prm' @80369028/80369444 (13 gap(s)) |
| 212 | 80100084 | 80100FEC | 20 | high | 80100E90 |  | `.data` 80369444-80369469<br>`.sdata` 804D46B4-804D46CB<br>`.sdata2` 804DBDC8-804DBE10 | sinit 80100E90; dup double .sdata2 4330000000000000 @804DBE00/804DBE40 (18 gap(s)) |
| 213 | 80100FEC | 8010301C | 47 | high | 80102DA0 |  | `.data` 80369988-80369992<br>`.sdata` 804D4768-804D47CA<br>`.sdata2` 804DBE10-804DBE50 | sinit 80102DA0 + 6 thunk(s); dup float .sdata2 00000000 @804DBE20/804DBE5C (15 gap(s)) |
| 214 | 8010301C | 801062B4 | 70 | high | 80105C58 |  | `.data` 80369F70-8036A0D9<br>`.sdata` 804D4830-804D491F<br>`.sdata2` 804DBE50-804DBE90 | sinit 80105C58 + 6 thunk(s); dup float .sdata2 00000000 @804DBE5C/804DBE94 (13 gap(s)) |
| 215 | 801062B4 | 80106B7C | 12 | high | 80106AE0 |  | `.sdata` 804D4934-804D4943<br>`.sdata2` 804DBE90-804DBEC0 | sinit 80106AE0; dup float .sdata2 00000000 @804DBE94/804DBED0 (10 gap(s)) |
| 216 | 80106B7C | 801098C4 | 56 | high | 80109044 |  | `.data` 8036A92C-8036A941<br>`.sdata` 804D4964-804D4A27<br>`.sdata2` 804DBEC0-804DBF20 | sinit 80109044 + 3 thunk(s); dup float .sdata2 40a00000 @804DBEC8/804DBF24 (6 gap(s)) |
| 217 | 801098C4 | 80109FE8 | 9 | high | 80109FAC |  | `.data` 8036AD64-8036AD6E<br>`.sdata2` 804DBF20-804DBF28 | sinit 80109FAC |
| 218 | 80109FE8 | 8010A630 | 16 | high | 8010A5B4 |  | `.data` 8036B0F8-8036B101<br>`.sdata` 804D4A80-804D4A85 | sinit 8010A5B4 + 2 thunk(s) |
| 219 | 8010A630 | 8010AB08 | 12 | high | 8010AA64 |  | `.sdata` 804D4B04-804D4B09<br>`.sdata2` 804DBF28-804DBF48 | sinit 8010AA64 + 1 thunk(s); dup float .sdata2 3f000000 @804DBF28/804DBF68 (11 gap(s)) |
| 220 | 8010AB08 | 8010C44C | 42 | high | 8010C03C |  | `.sdata` 804D4B58-804D4BFB<br>`.sdata2` 804DBF48-804DBF88 | sinit 8010C03C + 4 thunk(s) |
| 221 | 8010C44C | 8010C908 | 11 | high | 8010C8C4 |  | `.data` 8036BD9C-8036BDB4<br>`.sdata` 804D4C28-804D4C2F | sinit 8010C8C4 + 1 thunk(s) |
| 222 | 8010C908 | 8010F15C | 54 | high | 8010EE50 |  | `.data` 8036C230-8036C245<br>`.sdata` 804D4CD0-804D4D6B<br>`.sdata2` 804DBF88-804DBFC0 | sinit 8010EE50 + 6 thunk(s) |
| 223 | 8010F15C | 8010FED8 | 25 | high | 8010FD0C |  | `.sdata` 804D4DD8-804D4DDF<br>`.sdata2` 804DBFC0-804DBFC8 | sinit 8010FD0C + 1 thunk(s) |
| 224 | 8010FED8 | 80110E54 | 24 | high | 80110C0C |  | `.data` 8036C838-8036C84D<br>`.sdata` 804D4E04-804D4E7F<br>`.sdata2` 804DBFC8-804DBFF8 | sinit 80110C0C + 6 thunk(s); dup float .sdata2 00000000 @804DBFD0/804DBFF8 (9 gap(s)) |
| 225 | 80110E54 | 801115DC | 14 | high | 80111538 |  | `.data` 8036CF1C-8036CF28<br>`.sdata` 804D4E90-804D4EBE<br>`.sdata2` 804DBFF8-804DC010 | sinit 80111538 + 1 thunk(s); dup float .sdata2 00000000 @804DBFF8/804DC010 (6 gap(s)) |
| 226 | 801115DC | 80111D10 | 17 | high | 80111C0C |  | `.data` 8036D22C-8036D238<br>`.sdata` 804D4F10-804D4F3E<br>`.sdata2` 804DC010-804DC028 | sinit 80111C0C + 1 thunk(s); dup s .data 'appear_time' @8036D22C/8036D46C (7 gap(s)) |
| 227 | 80111D10 | 801125B8 | 19 | high | 801124B4 |  | `.data` 8036D45C-8036D478<br>`.sdata` 804D4F68-804D4F8D<br>`.sdata2` 804DC028-804DC030 | sinit 801124B4 + 1 thunk(s) |
| 228 | 801125B8 | 80113680 | 22 | high | 8011351C |  | `.sdata` 804D4FE4-804D5063 | sinit 8011351C + 1 thunk(s) |
| 229 | 80113680 | 8011496C | 26 | high | 80114840 |  | `.sdata2` 804DC030-804DC048 | sinit 80114840; dup double .sdata2 4330000000000000 @804DC038/804DC050 (10 gap(s)) |
| 230 | 8011496C | 8011548C (801151DC..801156FC) | 14 | low |  |  | `.sdata2` 804DC048-804DC060 | dup float .sdata2 3f800000 @804DC048/804DC06C (12 gap(s)) |
| 231 | 8011548C (801151DC..801156FC) | 80117C50 (80117370..80117DC8) | 28 | low |  |  | `.sdata` 804D5090-804D509D<br>`.sdata2` 804DC060-804DC0C0 | dup float .sdata2 00000000 @804DC060/804DC0D8 (12 gap(s)); dup float .sdata2 3f800000 @804DC06C/804DC0DC (12 gap(s)) |
| 232 | 80117C50 (80117370..80117DC8) | 801196B4 (8011940C..801196B4) | 17 | low |  |  | `.sdata2` 804DC0C0-804DC0E0 | dup double .sdata2 4330000000000000 @804DC0D0/804DC118 (5 gap(s)); dup float .sdata2 00000000 @804DC0D8/804DC130 (5 gap(s)) |
| 233 | 801196B4 (8011940C..801196B4) | 801216D0 (80121384..801216D0) | 58 | low |  |  | `.sdata2` 804DC0E0-804DC1A0 | dup float .sdata2 00000000 @804DC130/804DC1A0 (9 gap(s)); dup double .sdata2 4330000000000000 @804DC118/804DC1A8 (12 gap(s)) |
| 234 | 801216D0 (80121384..801216D0) | 80121C38 (801219C4..801226AC) | 10 | low |  |  | `.sdata2` 804DC1A0-804DC1B0 | dup float .sdata2 00000000 @804DC1A0/804DC1B0 (13 gap(s)); dup float .sdata2 3f800000 @804DC1A4/804DC1B4 (10 gap(s)) |
| 235 | 80121C38 (801219C4..801226AC) | 80124BE4 (80123240..80124C98) | 35 | low |  | ATestData.cpp | `.data` 8036F2CC-8036F39E<br>`.sdata` 804D5180-804D518F<br>`.sdata2` 804DC1B0-804DC1D0 | dup float .sdata2 00000000 @804DC1B0/804DC1D0 (25 gap(s)); dup float .sdata2 3f800000 @804DC1B4/804DC1D4 (25 gap(s)) |
| 236 | 80124BE4 (80123240..80124C98) | 801252F4 | 9 | low |  |  | `.sdata2` 804DC1D0-804DC200 | dup float .sdata2 00000000 @804DC1D0/804DC204 (1 gap(s)); dup float .sdata2 3f800000 @804DC1D4/804DC200 (1 gap(s)) |
| 237 | 801252F4 | 801259A0 | 11 | high | 80125934 |  | `.data` 80374330-80374339<br>`.sdata` 804D57A0-804D57A5<br>`.sdata2` 804DC200-804DC210 | sinit 80125934 |
| 238 | 801259A0 | 80125DEC | 12 | high | 80125DA0 |  | `.data` 80374574-8037457F | sinit 80125DA0 + 2 thunk(s) |
| 239 | 80125DEC | 8012789C | 41 | high | 8012770C |  | `.data` 803748D8-803748E1<br>`.sdata` 804D58AC-804D58C3<br>`.sdata2` 804DC210-804DC258 | sinit 8012770C + 7 thunk(s), 1 literal-linked/inline function(s); dup double .sdata2 4330000000000000 @804DC230/804DC278 (12 gap(s)) |
| 240 | 8012789C | 8012DB68 | 88 | high | 8012DB44 |  | `.data` 80377378-803774F4<br>`.sdata2` 804DC258-804DC2E0 | sinit 8012DB44; dup float .sdata2 40000000 @804DC25C/804DC2E0 (9 gap(s)) |
| 241 | 8012DB68 | 8012E350 | 17 | high | 8012E304 |  | `.data` 803775A0-803775D0<br>`.sdata` 804D5968-804D599E<br>`.sdata2` 804DC2E0-804DC2E8 | sinit 8012E304 + 2 thunk(s); dup float .sdata2 40000000 @804DC2E0/804DC2F4 (8 gap(s)) |
| 242 | 8012E350 | 80130A88 | 31 | high | 801309D8 |  | `.sdata` 804D5A14-804D5A4A<br>`.sdata2` 804DC2E8-804DC340 | sinit 801309D8; dup double .sdata2 4330000000000000 @804DC310/804DC368 (8 gap(s)) |
| 243 | 80130A88 | 80135500 | 73 | high | 801352D4 |  | `.data` 80378484-803784AA<br>`.sdata` 804D5B5C-804D5BBB<br>`.sdata2` 804DC340-804DC3B0 | sinit 801352D4 + 8 thunk(s); dup double .sdata2 4330000000000000 @804DC368/804DC3C8 (22 gap(s)) |
| 244 | 80135500 | 8013631C | 14 | high | 801362B4 |  | `.sdata2` 804DC3B0-804DC3F0 | sinit 801362B4; dup float .sdata2 00000000 @804DC3B8/804DC3F8 (12 gap(s)) |
| 245 | 8013631C | 801370DC | 21 | high | 80136FF8 |  | `.sdata` 804D5C9C-804D5CC2<br>`.sdata2` 804DC3F0-804DC408 | sinit 80136FF8 + 3 thunk(s); dup float .sdata2 00000000 @804DC3F8/804DC40C (5 gap(s)) |
| 246 | 801370DC | 8013A6A0 | 63 | high | 8013A3AC |  | `.data` 80378EF4-80378EFD<br>`.sdata` 804D5D8C-804D5DAB<br>`.sdata2` 804DC408-804DC478 | sinit 8013A3AC + 3 thunk(s); dup double .sdata2 4330000000000000 @804DC420/804DC488 (9 gap(s)) |
| 247 | 8013A6A0 | 8013D7DC | 55 | high | 8013D508 |  | `.sdata` 804D5E98-804D5ECA<br>`.sdata2` 804DC478-804DC4E0 | sinit 8013D508 + 5 thunk(s); dup double .sdata2 4330000000000000 @804DC488/804DC518 (7 gap(s)) |
| 248 | 8013D7DC | 80141794 (80141690..80141794) | 30 | low |  |  | `.data` 80379B4C-80379B78<br>`.sdata2` 804DC4E0-804DC5F0 | dup double .sdata2 4330000000000000 @804DC518/804DC600 (6 gap(s)); dup float .sdata2 00000000 @804DC4F0/804DC5F4 (6 gap(s)) |
| 249 | 80141794 (80141690..80141794) | 80142F88 | 55 | low | 80142C7C |  | `.data` 80379EBC-80379EE9<br>`.sdata` 804D5F50-804D5F8F<br>`.sdata2` 804DC5F0-804DC620 | sinit 80142C7C + 6 thunk(s); dup double .sdata2 4330000000000000 @804DC600/804DC638 (15 gap(s)) |
| 250 | 80142F88 | 801443E8 | 22 | high |  |  | `.sdata` 804D5FF0-804D6007<br>`.sdata2` 804DC620-804DC668 | dup double .sdata2 4330000000000000 @804DC638/804DC678 (1 gap(s)); dup float .sdata2 00000000 @804DC62C/804DC66C (1 gap(s)) |
| 251 | 801443E8 | 801458B0 | 22 | high | 8014588C |  | `.sdata2` 804DC668-804DC698 | sinit 8014588C; dup float .sdata2 00000000 @804DC66C/804DC69C (8 gap(s)) |
| 252 | 801458B0 | 80147500 | 52 | high | 801472AC |  | `.data` 8037A564-8037A56E<br>`.sdata` 804D60DC-804D6113<br>`.sdata2` 804DC698-804DC6B8 | sinit 801472AC + 7 thunk(s); dup float .sdata2 00000000 @804DC69C/804DC6B8 (17 gap(s)) |
| 253 | 80147500 | 801484E0 | 23 | high | 8014848C |  | `.sdata2` 804DC6B8-804DC6D0 | sinit 8014848C; dup float .sdata2 3f800000 @804DC6BC/804DC6D4 (4 gap(s)) |
| 254 | 801484E0 | 80149C28 | 42 | high | 80149A3C |  | `.data` 8037AAE0-8037AAF5<br>`.sdata` 804D6198-804D61E1<br>`.sdata2` 804DC6D0-804DC718 | sinit 80149A3C; dup double .sdata2 4330000000000000 @804DC708/804DC728 (7 gap(s)) |
| 255 | 80149C28 | 8014B9B0 | 60 | high | 8014B70C |  | `.data` 8037AFFC-8037B005<br>`.sdata` 804D624C-804D62BC<br>`.sdata2` 804DC718-804DC758 | sinit 8014B70C + 5 thunk(s); dup float .sdata2 00000000 @804DC730/804DC75C (17 gap(s)) |
| 256 | 8014B9B0 | 8014C690 | 24 | high | 8014C58C |  | `.data` 8037B28C-8037B295<br>`.sdata` 804D6304-804D6327<br>`.sdata2` 804DC758-804DC768 | sinit 8014C58C + 1 thunk(s); dup float .sdata2 00000000 @804DC75C/804DC770 (12 gap(s)) |
| 257 | 8014C690 | 8014D0BC | 22 | high | 8014CFA8 |  | `.data` 8037B5A4-8037B5B0<br>`.sdata` 804D6374-804D6380<br>`.sdata2` 804DC768-804DC790 | sinit 8014CFA8 + 3 thunk(s); dup double .sdata2 4330000000000000 @804DC788/804DC7A0 (8 gap(s)) |
| 258 | 8014D0BC | 8014E0E0 | 23 | high | 8014DF7C |  | `.data` 8037B90C-8037B917<br>`.sdata` 804D6404-804D642B<br>`.sdata2` 804DC790-804DC7B8 | sinit 8014DF7C + 1 thunk(s); dup float .sdata2 00000000 @804DC7A8/804DC7C4 (8 gap(s)) |
| 259 | 8014E0E0 | 8014F644 | 35 | high | 8014F4A0 |  | `.data` 8037BD08-8037BD13<br>`.sdata` 804D6494-804D64E2<br>`.sdata2` 804DC7B8-804DC7D8 | sinit 8014F4A0 + 3 thunk(s) |
| 260 | 8014F644 | 8014FEFC | 17 | high | 8014FE30 |  | `.data` 8037C0B0-8037C0BE<br>`.sdata` 804D6558-804D6575<br>`.sdata2` 804DC7D8-804DC7E0 | sinit 8014FE30 |
| 261 | 8014FEFC | 80151FB4 | 30 | high | 80151EE8 |  | `.sdata` 804D6590-804D65B5<br>`.sdata2` 804DC7E0-804DC828 | sinit 80151EE8; dup double .sdata2 4330000000000000 @804DC800/804DC840 (6 gap(s)) |
| 262 | 80151FB4 | 80152820 | 13 | high | 801527FC |  | `.sdata2` 804DC828-804DC850 | sinit 801527FC; dup double .sdata2 4330000080000000 @804DC848/804DC878 (12 gap(s)) |
| 263 | 80152820 | 8015312C | 24 | high | 80153018 |  | `.data` 8037C514-8037C520<br>`.sdata` 804D6668-804D6677<br>`.sdata2` 804DC850-804DC890 | sinit 80153018 + 3 thunk(s); dup double .sdata2 4330000000000000 @804DC860/804DC898 (14 gap(s)) |
| 264 | 8015312C | 80153774 | 13 | high | 801536D0 |  | `.sdata` 804D66B0-804D66C6<br>`.sdata2` 804DC890-804DC8A8 | sinit 801536D0 + 1 thunk(s) |
| 265 | 80153774 | 80155854 | 43 | high | 801556F8 |  | `.sdata` 804D6744-804D67C1<br>`.sdata2` 804DC8A8-804DC8B0 | sinit 801556F8; dup float .sdata2 00000000 @804DC8AC/804DC8B8 (8 gap(s)) |
| 266 | 80155854 | 80156B44 | 22 | high | 80156A00 |  | `.sdata` 804D6844-804D686D<br>`.sdata2` 804DC8B0-804DC8F0 | sinit 80156A00 + 3 thunk(s); dup double .sdata2 4330000000000000 @804DC8D0/804DC930 (12 gap(s)) |
| 267 | 80156B44 | 80158BA8 | 28 | high | 80158B14 |  | `.sdata` 804D6928-804D6956<br>`.sdata2` 804DC8F0-804DC948 | sinit 80158B14; dup double .sdata2 4330000000000000 @804DC930/804DC960 (16 gap(s)) |
| 268 | 80158BA8 | 801593EC | 14 | high | 80159368 |  | `.data` 8037D1E0-8037D20B<br>`.sdata` 804D6990-804D699E<br>`.sdata2` 804DC948-804DC970 | sinit 80159368 + 3 thunk(s); dup double .sdata2 4330000000000000 @804DC960/804DC998 (5 gap(s)) |
| 269 | 801593EC | 80159CA4 | 12 | high | 80159C20 |  | `.data` 8037D488-8037D491<br>`.sdata` 804D69EC-804D69FA<br>`.sdata2` 804DC970-804DC9B8 | sinit 80159C20 + 3 thunk(s); dup double .sdata2 4330000000000000 @804DC998/804DC9D0 (7 gap(s)) |
| 270 | 80159CA4 | 8015A88C | 25 | high | 8015A7D0 |  | `.data` 8037D76C-8037D778<br>`.sdata` 804D6A78-804D6A8F<br>`.sdata2` 804DC9B8-804DC9E8 | sinit 8015A7D0 + 4 thunk(s); dup float .sdata2 00000000 @804DC9D8/804DC9EC (15 gap(s)) |
| 271 | 8015A88C | 8015AF18 | 12 | high | 8015AE94 |  | `.data` 8037D9E8-8037DA13<br>`.sdata` 804D6AB0-804D6ABC<br>`.sdata2` 804DC9E8-804DCA08 | sinit 8015AE94 + 3 thunk(s); dup float .sdata2 00000000 @804DC9EC/804DCA0C (8 gap(s)) |
| 272 | 8015AF18 | 8015B860 | 13 | high | 8015B7DC |  | `.data` 8037DC80-8037DC89<br>`.sdata` 804D6B08-804D6B14<br>`.sdata2` 804DCA08-804DCA48 | sinit 8015B7DC + 3 thunk(s); dup double .sdata2 4330000000000000 @804DCA40/804DCA48 (8 gap(s)) |
| 273 | 8015B860 | 8015BE78 | 12 | high | 8015BDDC |  | `.data` 8037DF5C-8037DF68<br>`.sdata` 804D6B58-804D6B75<br>`.sdata2` 804DCA48-804DCA68 | sinit 8015BDDC; dup double .sdata2 4330000000000000 @804DCA48/804DCA68 (5 gap(s)) |
| 274 | 8015BE78 | 8015C250 | 8 | high | 8015C214 |  | `.data` 8037E15C-8037E166<br>`.sdata` 804D6BC8-804D6BED<br>`.sdata2` 804DCA68-804DCA70 | sinit 8015C214 |
| 275 | 8015C250 | 8015C328 | 3 | high | 8015C2F0 |  |  | sinit 8015C2F0 |
| 276 | 8015C328 | 8015D0FC | 17 | high | 8015CFF8 |  | `.sdata` 804D6C80-804D6CA3<br>`.sdata2` 804DCA70-804DCA80 | sinit 8015CFF8 + 1 thunk(s); dup float .sdata2 00000000 @804DCA78/804DCA84 (5 gap(s)) |
| 277 | 8015D0FC | 8015FA80 | 9 | high | 8015FA34 |  | `.sdata2` 804DCA80-804DCAA8 | sinit 8015FA34; dup float .sdata2 00000000 @804DCA84/804DCAA8 (7 gap(s)) |
| 278 | 8015FA80 | 80160EA4 | 21 | high | 80160978 |  | `.sdata2` 804DCAA8-804DCAC0 | sinit 80160978 + 7 literal-linked/inline function(s); dup float .sdata2 00000000 @804DCAA8/804DCAC4 (19 gap(s)) |
| 279 | 80160EA4 | 8016169C (80161618..8016169C) | 20 | medium |  |  | `.sdata2` 804DCAC0-804DCAE0 | dup double .sdata2 4330000000000000 @804DCAD0/804DCAF8 (2 gap(s)); dup float .sdata2 00000000 @804DCAC4/804DCAE8 (2 gap(s)) |
| 280 | 8016169C (80161618..8016169C) | 80162FEC | 13 | medium | 80162CA0 |  | `.sdata2` 804DCAE0-804DCB10 | sinit 80162CA0; dup double .sdata2 4330000000000000 @804DCAF8/804DCB38 (29 gap(s)) |
| 281 | 80162FEC | 801650D4 (80164F50..801650D4) | 44 | low |  |  | `.data` 803819FC-80381A13<br>`.sdata` 804D6D48-804D6D9D<br>`.sdata2` 804DCB10-804DCB78 | dup double .sdata2 4330000080000000 @804DCB40/804DCB80 (5 gap(s)); dup float .sdata2 447a0000 @804DCB58/804DCBB4 (6 gap(s)) |
| 282 | 801650D4 (80164F50..801650D4) | 80169D08 | 17 | low | 80169B84 |  | `.data` 80381B80-803832EF<br>`.sdata` 804D6DE4-804D6DF4<br>`.sdata2` 804DCB78-804DCBC8 | sinit 80169B84 |
| 283 | 80169D08 | 8016D2E0 | 44 | high |  |  | `.data` 80383500-8038364C<br>`.sdata` 804D6E58-804D6F08<br>`.sdata2` 804DCBC8-804DCBD0 | dup float .sdata2 00000000 @804DCBC8/804DCBD4 (1 gap(s)) |
| 284 | 8016D2E0 | 8016EC88 | 17 | high | 8016EC2C |  | `.sdata` 804D6F44-804D6F6A<br>`.sdata2` 804DCBD0-804DCC58 | sinit 8016EC2C |
| 285 | 8016EC88 | 8016F3A8 | 15 | high | 8016F310 |  |  | sinit 8016F310 |
| 286 | 8016F3A8 | 8016F854 | 8 | medium |  |  | `.sdata2` 804DCC58-804DCC88 | end of thunk run before 8016F854; dup double .sdata2 4330000000000000 @804DCC80/804DCCA0 (2 gap(s)) |
| 287 | 8016F854 | 80170E7C | 15 | medium | 801708E0 | spark_hmachine.cpp | `.sdata2` 804DCC88-804DCCF0 | sinit 801708E0; dup float .sdata2 3f800000 @804DCC98/804DCD00 (22 gap(s)) |
| 288 | 80170E7C | 80172D84 | 63 | high | 80171C98 |  | `.sdata2` 804DCCF0-804DCD04 | sinit 80171C98 + 43 literal-linked/inline function(s); dup float .sdata2 00000000 @804DCCF8/804DCD10 (21 gap(s)) |
| 289 | 80172D84 | 80174178 (801736E4..80174178) | 23 | low |  |  | `.sdata2` 804DCD08-804DCD18 | dup double .sdata2 4330000080000000 @804DCD08/804DCD18 (15 gap(s)) |
| 290 | 80174178 (801736E4..80174178) | 801749BC (80174294..801749BC) | 13 | low |  |  | `.sdata2` 804DCD18-804DCD24 | dup double .sdata2 4330000080000000 @804DCD18/804DCD28 (13 gap(s)) |
| 291 | 801749BC (80174294..801749BC) | 80175C24 (80175A40..80175C24) | 20 | low |  |  | `.sdata` 804D710C-804D7146<br>`.sdata2` 804DCD28-804DCD50 | dup float .sdata2 00000000 @804DCD40/804DCD50 (7 gap(s)); dup float .sdata2 3f800000 @804DCD30/804DCD78 (7 gap(s)) |
| 292 | 80175C24 (80175A40..80175C24) | 80176B48 (80176828..80176B48) | 21 | low |  |  | `.sdata` 804D7188-804D71A8<br>`.sdata2` 804DCD50-804DCD9C | dup double .sdata2 4330000080000000 @804DCD60/804DCDA0 (9 gap(s)) |
| 293 | 80176B48 (80176828..80176B48) | 80177C90 (80177A0C..80177C90) | 23 | low |  |  | `.sdata2` 804DCDA0-804DCDA8 | dup double .sdata2 4330000080000000 @804DCDA0/804DCDB8 (8 gap(s)) |
| 294 | 80177C90 (80177A0C..80177C90) | 80178DC4 (80178C08..80178DC4) | 17 | low |  |  | `.data` 803859D0-80385A3E<br>`.sdata2` 804DCDA8-804DCDE0 | dup float .sdata2 00000000 @804DCDCC/804DCDE0 (5 gap(s)); dup float .sdata2 3f800000 @804DCDC8/804DCDE8 (5 gap(s)) |
| 295 | 80178DC4 (80178C08..80178DC4) | 80179A68 | 9 | low | 80179A2C |  | `.sdata2` 804DCDE0-804DCE20 | sinit 80179A2C |
| 296 | 80179A68 | 8017A638 | 16 | medium |  |  | `.sdata2` 804DCE20-804DCE30 | end of thunk run before 8017A638 |
| 297 | 8017A638 | 8017A81C | 5 | medium | 8017A6F8 |  | `.sdata2` 804DCE30-804DCE38 | sinit 8017A6F8 |
| 298 | 8017A81C | 8017D42C | 47 | high | 8017D2D0 |  | `.data` 80386358-80386364<br>`.sdata` 804D72E8-804D738D<br>`.sdata2` 804DCE38-804DCEE0 | sinit 8017D2D0; dup float .sdata2 00000000 @804DCE3C/804DCEF0 (8 gap(s)) |
| 299 | 8017D42C | 8017E6C4 | 22 | high | 8017E5F0 |  | `.data` 80386668-8038682B<br>`.sdata` 804D73D4-804D73E1<br>`.sdata2` 804DCEE0-804DCF00 | sinit 8017E5F0 + 1 thunk(s); dup float .sdata2 00000000 @804DCEF0/804DCF08 (15 gap(s)) |
| 300 | 8017E6C4 | 8017F128 | 18 | high | 8017F054 |  | `.data` 80386A68-80386A72<br>`.sdata` 804D7454-804D7481<br>`.sdata2` 804DCF00-804DCF10 | sinit 8017F054 + 1 thunk(s); dup float .sdata2 00000000 @804DCF08/804DCF18 (14 gap(s)) |
| 301 | 8017F128 | 8017FC98 | 17 | high | 8017FBC4 |  | `.data` 80386E30-80386E3A<br>`.sdata` 804D74F4-804D7529<br>`.sdata2` 804DCF10-804DCF30 | sinit 8017FBC4 + 1 thunk(s); dup float .sdata2 00000000 @804DCF18/804DCF38 (9 gap(s)) |
| 302 | 8017FC98 | 80181084 | 26 | high | 80180F50 |  | `.data` 803871B4-80387354<br>`.sdata` 804D75AC-804D75EA<br>`.sdata2` 804DCF30-804DCF70 | sinit 80180F50 + 1 thunk(s); dup float .sdata2 00000000 @804DCF38/804DCF80 (16 gap(s)) |
| 303 | 80181084 | 80182DB4 | 38 | high | 80182B50 |  | `.data` 80387638-80387A0B<br>`.sdata` 804D7688-804D769F<br>`.sdata2` 804DCF70-804DCFB0 | sinit 80182B50 + 3 thunk(s); dup double .sdata2 4330000000000000 @804DCF78/804DCFC0 (8 gap(s)) |
| 304 | 80182DB4 | 80184034 | 26 | high | 80183E60 |  | `.data` 80387BF0-80387E61<br>`.sdata` 804D76A8-804D76CA<br>`.sdata2` 804DCFB0-804DCFF8 | sinit 80183E60 + 1 thunk(s) |
| 305 | 80184034 | 8018503C | 29 | high | 80184E50 |  | `.data` 80388260-80388270<br>`.sdata` 804D7720-804D773E<br>`.sdata2` 804DCFF8-804DD008 | sinit 80184E50 |
| 306 | 8018503C | 80185864 | 15 | high | 801857E0 |  | `.data` 803884F8-80388504<br>`.sdata` 804D7790-804D779E<br>`.sdata2` 804DD008-804DD018 | sinit 801857E0 + 3 thunk(s) |
| 307 | 80185864 | 80186A34 | 40 | high | 8018693C |  | `.data` 803887B4-803887F8 | sinit 8018693C |
| 308 | 80186A34 | 80188594 | 41 | high | 80188554 |  | `.sdata` 804D7818-804D781E<br>`.sdata2` 804DD018-804DD065 | sinit 80188554; dup float .sdata2 00000000 @804DD018/804DD06C (36 gap(s)) |
| 309 | 80188594 | 8018CB28 | 87 | high |  |  | `.data` 8038ED30-8038EE4C<br>`.sdata2` 804DD068-804DD0F0 | dup float .sdata2 00000000 @804DD06C/804DD0FC (1 gap(s)); dup float .sdata2 3f800000 @804DD068/804DD108 (1 gap(s)) |
| 310 | 8018CB28 | 8018D334 (8018D2AC..8018D4AC) | 17 | low |  |  | `.sdata2` 804DD0F0-804DD158 | dup float .sdata2 3dcccccd @804DD148/804DD174 (9 gap(s)); dup double .sdata2 4330000000000000 @804DD150/804DD180 (13 gap(s)) |
| 311 | 8018D334 (8018D2AC..8018D4AC) | 8018E770 (8018D980..8018F114) | 26 | low |  |  | `.sdata2` 804DD158-804DD1A0 | dup double .sdata2 4330000000000000 @804DD180/804DD1B0 (21 gap(s)); dup float .sdata2 42fe0000 @804DD17C/804DD1AC (21 gap(s)) |
| 312 | 8018E770 (8018D980..8018F114) | 80190E68 | 76 | low | 80190E3C |  | `.data` 8038F028-8038F054<br>`.sdata2` 804DD1A0-804DD1B8 | sinit 80190E3C; dup float .sdata2 00000000 @804DD1A0/804DD1C0 (23 gap(s)) |
| 313 | 80190E68 | 80192120 | 6 | high |  |  | `.sdata2` 804DD1B8-804DD1E0 | dup float .sdata2 00000000 @804DD1C0/804DD1E4 (1 gap(s)); dup float .sdata2 3f800000 @804DD1D8/804DD1F8 (1 gap(s)) |
| 314 | 80192120 | 80193A38 (801938B8..80193A38) | 10 | medium |  |  | `.sdata2` 804DD1E0-804DD210 | dup float .sdata2 3f800000 @804DD1F8/804DD210 (3 gap(s)); dup float .sdata2 00000000 @804DD1E4/804DD214 (3 gap(s)) |
| 315 | 80193A38 (801938B8..80193A38) | 80195248 (80194A80..80195248) | 21 | medium |  |  | `.sdata2` 804DD210-804DD228 | dup float .sdata2 00000000 @804DD214/804DD22C (2 gap(s)); dup float .sdata2 3f800000 @804DD210/804DD228 (2 gap(s)) |
| 316 | 80195248 (80194A80..80195248) | 80196DC4 (801968E4..80196F18) | 24 | low |  |  | `.sdata2` 804DD228-804DD240 | dup float .sdata2 00000000 @804DD22C/804DD244 (9 gap(s)); dup float .sdata2 3f800000 @804DD228/804DD240 (9 gap(s)) |
| 317 | 80196DC4 (801968E4..80196F18) | 8019747C | 9 | low | 80197460 |  | `.sdata2` 804DD240-804DD248 | sinit 80197460; dup float .sdata2 00000000 @804DD244/804DD248 (9 gap(s)) |
| 318 | 8019747C | 80197C30 (80197810..80197C30) | 6 | low |  |  | `.sdata2` 804DD248-804DD24C | dup float .sdata2 00000000 @804DD248/804DD258 (4 gap(s)) |
| 319 | 80197C30 (80197810..80197C30) | 8019B480 (8019ADD4..8019B480) | 68 | low |  |  | `.sdata2` 804DD250-804DD2C0 | dup float .sdata2 00000000 @804DD258/804DD2C0 (10 gap(s)); dup double .sdata2 4330000000000000 @804DD250/804DD2D0 (11 gap(s)) |
| 320 | 8019B480 (8019ADD4..8019B480) | 8019BE00 (8019BD78..8019CEC0) | 10 | low |  |  | `.sdata2` 804DD2C0-804DD2E8 | dup double .sdata2 4330000080000000 @804DD2D8/804DD300 (65 gap(s)) |
| 321 | 8019BE00 (8019BD78..8019CEC0) | 8019EE20 (8019EAF8..8019EF40) | 156 | low |  | mxic.c | `.data` 8038F2FC-8038F31C<br>`.rodata` 802174C0-8021751D<br>`.sdata2` 804DD2E8-804DD320 | different __FILE__ mxic.c/dsp_cardunlock.c (28 gap(s)) |
| 322 | 8019EE20 (8019EAF8..8019EF40) | 801A0A80 (801A07D4..801A1460) | 68 | low |  | dsp_cardunlock.c | `.data` 80390B74-80390BB4<br>`.rodata` 80217520-80217531<br>`.sdata2` 804DD320-804DD340 | dup double .sdata2 4330000000000000 @804DD338/804DD348 (35 gap(s)) |
| 323 | 801A0A80 (801A07D4..801A1460) | 801A3080 (801A16B4..801A3080) | 128 | low |  |  | `.sdata2` 804DD340-804DD350 | dup double .sdata2 4330000000000000 @804DD348/804DD358 (103 gap(s)) |
| 324 | 801A3080 (801A16B4..801A3080) | 801A35E0 (801A35D4..801A37E0) | 6 | low |  |  | `.sdata2` 804DD350-804DD378 | dup double .sdata2 4330000080000000 @804DD360/804DD380 (5 gap(s)); dup double .sdata2 4330000000000000 @804DD358/804DD390 (20 gap(s)) |
| 325 | 801A35E0 (801A35D4..801A37E0) | 801A4D40 (801A3BE8..801A4F60) | 81 | low |  |  | `.sdata2` 804DD378-804DD3A0 | dup double .sdata2 4330000000000000 @804DD390/804DD3B8 (71 gap(s)); dup double .sdata2 4330000080000000 @804DD380/804DD3B0 (86 gap(s)) |
| 326 | 801A4D40 (801A3BE8..801A4F60) | 801A8CA0 (801A8880..801A8CA0) | 186 | low |  |  | `.data` 80391288-80391344<br>`.sdata2` 804DD3A8-804DD3EF | dup double .sdata2 4330000000000000 @804DD3B8/804DD3F0 (8 gap(s)); dup float .sdata2 00000000 @804DD3C4/804DD3F8 (26 gap(s)) |
| 327 | 801A8CA0 (801A8880..801A8CA0) | 801A9E20 (801A9E08..801A9E20) | 35 | low |  |  | `.sdata2` 804DD3F0-804DD408 | dup float .sdata2 00000000 @804DD3F8/804DD410 (2 gap(s)); dup float .sdata2 3f800000 @804DD3FC/804DD414 (2 gap(s)) |
| 328 | 801A9E20 (801A9E08..801A9E20) | 801AA4E0 (801A9EF4..801AA4E0) | 27 | low |  |  | `.sdata2` 804DD408-804DD430 | dup float .sdata2 00000000 @804DD410/804DD430 (27 gap(s)); dup float .sdata2 3f800000 @804DD414/804DD434 (27 gap(s)) |
| 329 | 801AA4E0 (801A9EF4..801AA4E0) | 801ABA80 (801AB6E8..801ABCA0) | 54 | low |  |  | `.sdata2` 804DD430-804DD460 | dup float .sdata2 3f800000 @804DD434/804DD460 (21 gap(s)); dup double .sdata2 4330000000000000 @804DD440/804DD468 (23 gap(s)) |
| 330 | 801ABA80 (801AB6E8..801ABCA0) | 801ADEE4 (801ABF90..801ADFB8) | 55 | low |  |  | `.sdata2` 804DD460-804DD480 | dup float .sdata2 3f800000 @804DD460/804DD484 (33 gap(s)) |
| 331 | 801ADEE4 (801ABF90..801ADFB8) | 801AE638 (801AE084..801AE638) | 13 | low |  |  | `.sdata2` 804DD480-804DD490 | dup double .sdata2 4330000080000000 @804DD488/804DD498 (12 gap(s)) |
| 332 | 801AE638 (801AE084..801AE638) | 801AEB28 (801AE9E4..801AEB28) | 6 | low |  |  | `.sdata2` 804DD490-804DD4A8 | dup double .sdata2 4330000080000000 @804DD498/804DD4B0 (3 gap(s)); dup float .sdata2 3f000000 @804DD490/804DD4B8 (3 gap(s)) |
| 333 | 801AEB28 (801AE9E4..801AEB28) | 801B058C (801B0440..801B058C) | 18 | medium |  |  | `.data` 80391C58-80391CB8<br>`.sdata2` 804DD4A8-804DD4D0 | dup float .sdata2 00000000 @804DD4A8/804DD4D0 (3 gap(s)); dup double .sdata2 4330000000000000 @804DD4C0/804DD4D8 (3 gap(s)) |
| 334 | 801B058C (801B0440..801B058C) | 801B26F0 (801B12F0..801B3218) | 23 | low |  | J2DScreen.cpp | `.data` 80391D2C-80391DA6<br>`.sdata2` 804DD4D0-804DD4F0 | dup double .sdata2 4330000080000000 @804DD4E8/804DD4F8 (21 gap(s)) |
| 335 | 801B26F0 (801B12F0..801B3218) | 801B37BC (801B3400..801B3850) | 10 | low |  |  | `.sdata2` 804DD4F0-804DD508 | dup float .sdata2 3f800000 @804DD4F0/804DD508 (4 gap(s)); dup float .sdata2 3f000000 @804DD4F4/804DD510 (4 gap(s)) |
| 336 | 801B37BC (801B3400..801B3850) | 801B66C8 | 33 | low | 801B66A0 |  | `.sdata2` 804DD508-804DD528 | sinit 801B66A0; dup float .sdata2 00000000 @804DD50C/804DD528 (24 gap(s)) |
| 337 | 801B66C8 | 801B6E9C (801B6E9C..801B7C50) | 10 | low |  |  | `.sdata2` 804DD528-804DD530 | dup float .sdata2 00000000 @804DD528/804DD530 (36 gap(s)) |
| 338 | 801B6E9C (801B6E9C..801B7C50) | 801B89C0 | 45 | low | 801B8954 |  | `.sdata2` 804DD530-804DD550 | sinit 801B8954 |
| 339 | 801B89C0 | 801C0660 | 442 | high | 801C05AC |  | `.sdata2` 804DD550-804DD5B0 | sinit 801C05AC; dup float .sdata2 3f800000 @804DD5A0/804DD5D4 (156 gap(s)) |
| 340 | 801C0660 | 801C71A4 (801C6914..801C7254) | 175 | low |  |  | `.data` 80393210-8039325C<br>`.sdata2` 804DD5B0-804DD5D8 | dup float .sdata2 3f800000 @804DD5D4/804DD5D8 (24 gap(s)); dup float .sdata2 00000000 @804DD5D0/804DD5DC (35 gap(s)) |
| 341 | 801C71A4 (801C6914..801C7254) | 801C7D40 (801C7814..801C7D40) | 11 | low |  |  | `.sdata2` 804DD5D8-804DD5E0 | dup float .sdata2 00000000 @804DD5DC/804DD5E4 (7 gap(s)); dup float .sdata2 3f800000 @804DD5D8/804DD5E0 (9 gap(s)) |
| 342 | 801C7D40 (801C7814..801C7D40) | 801CAB50 (801CA398..801CADAC) | 27 | low |  |  | `.sdata2` 804DD5E0-804DD608 | dup double .sdata2 4330000000000000 @804DD5F0/804DD628 (13 gap(s)); dup float .sdata2 00000000 @804DD5E4/804DD614 (13 gap(s)) |
| 343 | 801CAB50 (801CA398..801CADAC) | 801CBCE8 (801CB668..801CC124) | 8 | low |  |  | `.sdata2` 804DD608-804DD640 | dup float .sdata2 3f800000 @804DD608/804DD640 (8 gap(s)); dup float .sdata2 00000000 @804DD614/804DD644 (8 gap(s)) |
| 344 | 801CBCE8 (801CB668..801CC124) | 801CDF34 (801CD6F4..801CDF34) | 70 | low |  |  | `.sdata2` 804DD640-804DD658 | dup float .sdata2 3f800000 @804DD640/804DD658 (19 gap(s)) |
| 345 | 801CDF34 (801CD6F4..801CDF34) | 801CECE8 (801CE704..801CFB58) | 33 | low |  | JKRHeap.cpp | `.data` 80393830-8039383C<br>`.sdata` 804D7C88-804D7C8F<br>`.sdata2` 804DD658-804DD668 | different __FILE__ JKRHeap.cpp/JKRExpHeap.cpp (32 gap(s)) |
| 346 | 801CECE8 (801CE704..801CFB58) | 801D0BD0 | 53 | low | 801D0B7C | JKRExpHeap.cpp | `.data` 80393898-803938D4 | sinit 801D0B7C; different __FILE__ JKRExpHeap.cpp/JKRAram.cpp (40 gap(s)) |
| 347 | 801D0BD0 | 801D1640 | 11 | high | 801D15EC | JKRAram.cpp | `.data` 80393A50-80393ADF | sinit 801D15EC |
| 348 | 801D1640 | 801D19FC | 7 | high | 801D19A8 |  |  | sinit 801D19A8 |
| 349 | 801D19FC | 801D2288 | 15 | high | 801D2234 |  |  | sinit 801D2234 |
| 350 | 801D2288 | 801D2AF4 | 17 | high | 801D2AA0 | JKRAramStream.cpp | `.data` 80393BA8-80393BBA<br>`.sdata` 804D7D38-804D7D5E | sinit 801D2AA0; different __FILE__ JKRAramStream.cpp/JUTPalette.cpp (103 gap(s)) |
| 351 | 801D2AF4 | 801D6680 (801D5C00..801D6680) | 120 | low |  | JUTPalette.cpp | `.data` 80394158-80394167<br>`.sdata2` 804DD668-804DD680 | dup double .sdata2 4330000000000000 @804DD670/804DD690 (30 gap(s)); dup double .sdata2 4330000080000000 @804DD678/804DD688 (30 gap(s)) |
| 352 | 801D6680 (801D5C00..801D6680) | 801D7298 (801D704C..801D79EC) | 15 | low |  |  | `.sdata2` 804DD680-804DD698 | dup float .sdata2 00000000 @804DD680/804DD698 (19 gap(s)); dup double .sdata2 4330000080000000 @804DD688/804DD6C0 (19 gap(s)) |
| 353 | 801D7298 (801D704C..801D79EC) | 801D82FC | 24 | low | 801D81DC |  | `.sdata2` 804DD698-804DD6D8 | sinit 801D81DC + 2 literal-linked/inline function(s); dup float .sdata2 00000000 @804DD698/804DD6E4 (213 gap(s)) |
| 354 | 801D82FC | 801E2400 | 228 | high |  |  | `.data` 80394464-80395228<br>`.sdata2` 804DD6D8-804DD6F8 | dup float .sdata2 00000000 @804DD6E4/804DD700 (1 gap(s)); dup float .sdata2 3f800000 @804DD6E0/804DD6F8 (1 gap(s)) |
| 355 | 801E2400 | 801E266C (801E2604..801E266C) | 6 | low |  |  | `.sdata2` 804DD6F8-804DD710 | dup float .sdata2 00000000 @804DD700/804DD710 (4 gap(s)); dup float .sdata2 3f000000 @804DD708/804DD728 (4 gap(s)) |
| 356 | 801E266C (801E2604..801E266C) | 801E6EE8 (801E4354..801EA194) | 98 | low |  | dvdfs.c | `.data` 80395228-803956F4<br>`.sdata` 804D7ED0-804D7EE8<br>`.sdata2` 804DD710-804DD738 | different __FILE__ dvdfs.c/Pad.c (78 gap(s)) |
| 357 | 801E6EE8 (801E4354..801EA194) | 801F1A8C (801EB76C..801F5654) | 155 | low |  | Pad.c | `.data` 803958E8-80395910<br>`.sdata` 804D7F0C-804D7F12<br>`.sdata2` 804DD738-804DD748 | dup double .sdata2 4330000000000000 @804DD740/804DD770 (153 gap(s)) |
| 358 | 801F1A8C (801EB76C..801F5654) | 801F68F0 (801F5710..801F68F0) | 83 | low |  |  | `.data` 803959C8-80395F38<br>`.sdata2` 804DD768-804DD7C8 | dup double .sdata2 4330000000000000 @804DD770/804DD7D0 (17 gap(s)); dup float .sdata2 00000000 @804DD778/804DD7E8 (9 gap(s)) |
| 359 | 801F68F0 (801F5710..801F68F0) | 801F84E4 (801F6D20..801F84E4) | 40 | low |  |  | `.data` 80395F38-80395F74<br>`.sdata2` 804DD7C8-804DD7F8 | dup double .sdata2 4330000000000000 @804DD7D0/804DD848 (38 gap(s)); dup float .sdata2 00000000 @804DD7E8/804DD7F8 (38 gap(s)) |
| 360 | 801F84E4 (801F6D20..801F84E4) | 801F8DF8 (801F8860..801F8DF8) | 13 | low |  |  | `.sdata2` 804DD7F8-804DD850 | dup double .sdata2 4330000000000000 @804DD848/804DD880 (12 gap(s)); dup float .sdata2 00000000 @804DD7F8/804DD850 (12 gap(s)) |
| 361 | 801F8DF8 (801F8860..801F8DF8) | 80202664 | 107 | low |  |  | `.data` 80396338-80396404<br>`.rodata` 802176F0-802176FB<br>`.sdata2` 804DD850-804DD89C | existing dtk split __init_cpp_exceptions |
| 362 | 80202664 | 802026D8 | 2 | high | 80202698 |  |  | existing dtk split __init_cpp_exceptions; ctors 80202698 |
| 363 | 802026D8 | 8020308C (80202C4C..80203E78) | 11 | low |  |  | `.sdata2` 804DD8A0-804DD8C8 | dup double .sdata2 0000000000000000 @804DD8A0/804DD8C8 (24 gap(s)); dup double .sdata2 4330000080000000 @804DD8B0/804DD8F8 (53 gap(s)) |
| 364 | 8020308C (80202C4C..80203E78) | 80206204 (802060B4..80206288) | 51 | low |  |  | `.data` 8039658C-8039676C<br>`.sdata2` 804DD8C8-804DD900 | dup float .sdata2 3f000000 @804DD8EC/804DD904 (5 gap(s)); dup double .sdata2 4330000080000000 @804DD8F8/804DD910 (4 gap(s)) |
| 365 | 80206204 (802060B4..80206288) | 802065F0 | 6 | low | 802065C0 |  | `.sdata2` 804DD900-804DD918 | sinit 802065C0; dup double .sdata2 4330000080000000 @804DD910/804DD930 (2 gap(s)) |
| 366 | 802065F0 | 8020BAB4 | 154 | high |  |  | `.data` 80396810-80396848<br>`.sdata2` 804DD918-804DD938 | range end |


## Medium-confidence review

The 35 medium TUs are applied as `tu_boundaries.py` proposes them. Their
uncertain edges are 22 windows of 1-2 functions (the literal pools allow any
gap in a window; the tool picks the gap after a thunk run, or the one cutting
fewest calls).

We tried to pin those windows with evidence the literal rules do not use, in
`tools/tu_confirm.py`: variables that only one neighbour's functions use, a
variable's address inside a neighbour's block of such variables, and calls
into only one neighbour. Before using it we self-tested it on boundaries that
are already sure: hide each one inside a window of K functions per side and
see where the evidence puts it.

| Evidence | K | Pinned right | Pinned wrong | True gap excluded (with calls) |
|---|---|---|---|---|
| variables used by one side (vtables/RTTI excluded) | 2 | 6 | 4 | 26 |
| same | 4 | 4 | 2 | 27 |
| address inside a neighbour's variable block, alone | 2 | 1 | 5 | - |

That is no better than chance. The cause is ordinary C++: a global defined in
one file is often used only by functions in the next file, and inlined
constructors reference vtables owned elsewhere. So none of this evidence is
used. A first pass did move one boundary (`8005FDD4` to `8005FD80`) on it;
that move has been reverted. Alignment gives no signal either: TU starts are
spread over 32-byte offsets like any other function, and only 1 of 181 has a
zero word before it.

What this means for the splits: each medium TU's contents are right except
possibly for 1-2 literal-free functions at up to 22 edges.

The low TUs (151, 4,863 functions) are not applied. 92 of them have
uncertain windows at both ends, and 82 windows are 5 functions or wider; with
no evidence that passes the self-test, applying them would mostly move
functions by guesswork. They stay as proposals until better evidence exists
(for example the real source-file names and orders that `__FILE__` strings,
assert messages or debug data might provide).


## More evidence: `tools/tu_pins.py`

A later pass looked for boundary evidence that `tu_boundaries.py` does not
use, tested every kind on the boundaries that are already sure, and applied
only what passed. Result in short: 4 new units and 10 moved boundaries
between existing units (17 units changed: 9 start later and were renamed,
`JKRAram.cpp` starts later and keeps its name, 7 only end later), 219 units
applied instead of 215. Nine of the ten moves
give a unit's first functions to the unit before it. Most low boundaries
stay unpinned, because the functions in their windows use nothing that
belongs to one unit.

The tool works with two forms of evidence. A *link* says two functions (and
everything between them) are in one unit. A *split* says at least one
boundary lies in a range of gaps. A split whose gaps are all but one spanned
by links is a pin. A new unit is applied only when both its edges are pins,
edges of applied units, or sure boundaries, and no split without a pin lies
inside it.

### Kinds of evidence

| Kind | What it is | Form | Used |
|---|---|---|---|
| L | literal pools and duplicated literals, as in `tu_boundaries.py` | links, splits | yes |
| O | order of the literals: a function that uses a literal lying below a literal of an earlier function is in that function's unit (units keep one order in every section) | links | yes |
| P | pool base: with pooled data addressing a unit reaches its `.data`/`.bss`/`.rodata` objects from one base address; all users of a base are linked, two bases of one section are split | links, splits | yes |
| PO | a string or jump table above (below) a pool base cannot belong to an earlier (later) unit than the base | links | yes |
| Z | `.sdata2` padding: four bytes of padding before a 4-byte constant on an 8-byte boundary start the next unit's constants | splits | yes |
| A | function alignment: one run of functions (8019BE00-801ADEE4) is aligned to 32 bytes with padding; it starts and ends at unit boundaries | splits | yes |
| C | class members: functions that appear in exactly one vtable (destructors left out) and lie within 12 functions of each other | links | yes, as "class" tier |
| CW | constructor: a function that stores a vtable at offset 0 of its first argument, linked to the nearest member of that vtable within 12 functions | links | yes, as "class" tier |
| PD | a function that names an object directly which a unit reaches through its pool base | links | no: fails |

Also tried and dropped: `extab`/`extabindex` (20 entries only, all for
functions in 802001E8-80201DFC, too few to pin anything); byte-identical
function bodies (57 groups of 32 bytes or more; of the pairs that lie in
applied units 23 are in one unit and 17 in two, so they say nothing either
way); a destructor next to its
class's members (no wrong link up to a reach of 4 but no gain; at a reach of
12 it links weak destructors into the wrong unit); "all callers on one
side" (a helper next to its only callers; 2 of 308 links span a known
boundary, one of them dtk's own `__init_cpp_exceptions` unit).

### Self-test

The sure boundaries are the 171 ends of applied units that directly follow
a `__sinit` (88) or a `__sinit` and its thunks (83). Each is hidden in a
window of K functions per side that holds no other known boundary, and each
kind is asked where the boundary is.

| Kind | K | Pinned right | Pinned wrong | True gap excluded | Narrowed | No answer |
|---|---|---|---|---|---|---|
| L | 2 / 4 / 8 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 21 / 80 / 130 | 150 / 91 / 41 |
| O | 2 / 4 / 8 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 11 / 41 / 98 | 160 / 130 / 73 |
| P | 2 / 4 / 8 | 2 / 2 / 2 | 0 / 0 / 0 | 0 / 0 / 0 | 20 / 35 / 56 | 149 / 134 / 113 |
| PO | 2 / 4 / 8 | 3 / 3 / 3 | 0 / 0 / 0 | 0 / 0 / 0 | 22 / 66 / 80 | 146 / 102 / 88 |
| Z | 2 / 4 / 8 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 6 / 24 | 171 / 165 / 147 |
| PD | 2 / 4 / 8 | 0 / 0 / 0 | 0 / 0 / 0 | 159 / 159 / 159 | 2 / 4 / 4 | 10 / 8 / 8 |
| C | 2 / 4 / 8 | 4 / 2 / 2 | 0 / 1 / 0 | 2 / 1 / 2 | 40 / 98 / 108 | 125 / 69 / 59 |
| CW | 2 / 4 / 8 | 0 / 0 / 0 | 0 / 0 / 0 | 1 / 1 / 1 | 55 / 63 / 68 | 115 / 107 / 102 |
| L+O+P+PO | 2 / 4 / 8 | 5 / 5 / 5 | 0 / 0 / 0 | 0 / 0 / 0 | 54 / 115 / 148 | 112 / 51 / 18 |
| L+O+P+PO+Z | 2 / 4 / 8 | 5 / 5 / 5 | 0 / 0 / 0 | 0 / 0 / 0 | 54 / 115 / 148 | 112 / 51 / 18 |
| L+O+P+PO+C+CW | 2 / 4 / 8 | 41 / 39 / 29 | 0 / 2 / 0 | 3 / 1 / 3 | 66 / 102 / 126 | 61 / 27 / 13 |
| the same after this tool's 9 tail and pool-base moves | 2 / 4 / 8 | 42 / 39 / 29 | 0 / 0 / 0 | 0 / 0 / 0 | 67 / 105 / 129 | 62 / 27 / 13 |

A second test counts the links of each kind that span a known boundary
(edge of an applied unit or sure boundary); such a link is wrong, or the
boundary is.

| Kind | Links | Spanning a known boundary |
|---|---|---|
| L | 1737 | 0 |
| O | 1101 | 0 |
| P | 86 | 1 (pool base `.bss` 803A4CC0 across 80024774) |
| PO | 128 | 0 |
| PD | 663 | 180 |
| C | 1116 | 5 (800E0B54 twice, 80184034, 8016169C, 8017A638) |
| CW | 143 | 2 (80160EA4, 801D0BD0) |

Reading:

- L, O, P, PO, Z and A never contradict a known boundary. On their own
  they pin few hidden boundaries (5 of 171), because the functions next to
  a boundary rarely use a literal or a pooled object. Z never pins by
  itself and no applied pin depends on it.
- PD fails: pooled objects (vtables above all) are named directly from far
  away.
- C and CW links span a known boundary at six places. Four are `__sinit`
  ends (800E0B54, 80184034, 80160EA4, 801D0BD0) where the functions after
  the `__sinit` are members of a class of the same unit, which is the tail
  problem described under "Limitations"; three of these four are the
  disagreements in the window test. One (8016169C) is a medium edge with
  two candidates, and the class link picks the other one. After those
  corrections the class kinds pin 39 of 171 hidden boundaries at K=4 and
  none wrongly. The corrections come from class evidence themselves, so
  that line of the table is a consistency check, not an independent test.
  Units that depend on C or CW are marked "class" in the table below.
- The sixth is left in dispute and nothing was changed for it:
  `ElemObake_OnParticleUpdateThunk .. ElemObake_IsFree` spans the medium
  edge 8017A638 (a thunk-run end). Either that edge is not a boundary, or
  `ElemObake_Dtor`, `ElemObake_Ctor` and `ElemObake_IsFree` were emitted in
  the next unit.

### Tail rule

A unit that ends with `__sinit` can go on with out-of-line copies of inline
functions. `tail_run()` looks at the functions after such an end and takes
them into the unit when they are proven; everything before the last proven
function goes with it. Proof kinds:

| Kind | Proof | Hand-moved ends: same / short / long | Other ends: moved / contradicted / not moved |
|---|---|---|---|
| V | stores or is a member of a vtable that only this unit's code otherwise uses | 6 / 4 / 0 | 2 / 1 / 183 |
| M | member of one vtable only, whose other such members all lie in the unit (one before the `__sinit`, no thunk, no destructor); no caller outside | 7 / 3 / 0 | 7 / 0 / 179 |
| W | as M, anchored by the vtable's constructor in the unit | 2 / 8 / 0 | 1 / 0 / 185 |
| S | referred to by the unit's `__sinit` and by nothing outside the unit | 1 / 9 / 0 | 9 / 1 / 176 |
| M+W (used) | | 7 / 3 / 0 | 8 / 0 / 178 |

"Hand-moved ends" are the ten boundaries of "Surprises" in
`docs/tu_data_ranges.md`; M+W gives the same end at seven and a shorter one
at three, never a longer one. V and S are not used: V runs through whole
classes whose objects the `__sinit` builds (it claims 801628E4 for the unit
that ends at 80160EA4, past the next boundary), and S is contradicted once
by the constant pools (the functions after 80162FEC that only
`StaticInit_EffectManagers` calls use a constant at 804DCB10 that has its
own padded chunk). The ten ends where only V or S see a tail are listed by
the tool and were not moved: 8001461C, 801484E0, 80162FEC, 8016F3A8,
80179A68, 8017A81C, 80186A34, 801D19FC, 801D2AF4 and 801D82FC; so is the
code after the proven functions at 80160F80.

A moved end is a lower bound. The functions after the last proven one can
still be tail (weak destructors of base classes, for example); nothing
proves them either way. This is marked in the table.

### What changed in `splits.txt`

| Unit | `.text` | Functions | Change | Was | Confidence |
|---|---|---|---|---|---|
| `tu_80020920.cpp` | 80020920-80024874 | 56 | end moved from 80024774 | | high; end is a lower bound |
| `tu_80024874.cpp` | 80024874-800264E8 | 16 | start moved from 80024774 | `tu_80024774.cpp` | high; start is a lower bound |
| `tu_8006BD40.cpp` | 8006BD40-8006C190 | 14 | end moved from 8006C0D8 | | class; end is a lower bound |
| `tu_8006C190.cpp` | 8006C190-8006DDC8 | 42 | start moved from 8006C0D8 | `tu_8006C0D8.cpp` | class; start is a lower bound |
| `tu_80071E80.cpp` | 80071E80-8007214C | 11 | end moved from 80072094 | | class; end is a lower bound |
| `tu_8007214C.cpp` | 8007214C-80073A18 | 22 | start moved from 80072094 | `tu_80072094.cpp` | class; start is a lower bound |
| `tu_80099BC4.cpp` | 80099BC4-80099F88 | 4 | new | | class |
| `tu_80099F88.cpp` | 80099F88-8009A370 | 5 | new | | class |
| `tu_800DF040.cpp` | 800DF040-800E0BB8 | 45 | end moved from 800E0B54 | | class; end is a lower bound |
| `tu_800E0BB8.cpp` | 800E0BB8-800E4008 | 88 | start moved from 800E0B54 | `tu_800E0B54.cpp` | class; start is a lower bound |
| `tu_8015FA80.cpp` | 8015FA80-801611CC | 39 | end moved from 80160EA4 | | class; destructor registered by the static initialiser before it |
| `tu_801611CC.cpp` | 801611CC-80161618 | 1 | start moved from 80160EA4, end from 8016169C | `tu_80160EA4.cpp`, `tu_80160F80.cpp` | class; own constants |
| `tu_80161618.cpp` | 80161618-80162FEC | 14 | start moved from 8016169C | `tu_8016169C.cpp` | class |
| `tu_80178DC4.cpp` | 80178DC4-80179AA8 | 10 | new | | class |
| `tu_8017FC98.cpp` | 8017FC98-801810E8 | 27 | end moved from 80181084 | | class; end is a lower bound |
| `tu_801810E8.cpp` | 801810E8-80182DB4 | 37 | start moved from 80181084 | `tu_80181084.cpp` | class; start is a lower bound |
| `tu_80182DB4.cpp` | 80182DB4-801840F4 | 29 | end moved from 80184034 | | class; end is a lower bound |
| `tu_801840F4.cpp` | 801840F4-801850F4 | 27 | start moved from 80184034, end from 8018503C | `tu_80184034.cpp` | class; both are lower bounds |
| `tu_801850F4.cpp` | 801850F4-801858E4 | 16 | start moved from 8018503C | `tu_8018503C.cpp` | class; start is a lower bound |
| `tu_801ADEE4.cpp` | 801ADEE4-801AE564 | 12 | new | | class (start: alignment, end: class) |
| `JKRAram.cpp` | 801D0C30-801D1640 | 9 | start moved from 801D0BD0 | | class; start is a lower bound |

The moves, with the functions that changed unit:

| Boundary was | Now | Functions that went to the earlier unit | Evidence |
|---|---|---|---|
| 80024774 | 80024874 | `EvtCamera_SetTarget`, `CamCtrl_StartLookAtPoint` | P: both use the earlier unit's `.bss` pool base 803A4CC0 |
| 8006C0D8 | 8006C190 | `AITubone_Dtor` | M |
| 80072094 | 8007214C | `AILamp_Dtor` | M |
| 800E0B54 | 800E0BB8 | `TParamTs_Init`, `EnAtkKage_GetAttackParams`, `EnBanana_GetAttackParams` | M (the first lies before the proven two) |
| 80160EA4 | 80160F80 | eleven one-line `LPSDynamics` members, `LPSDynamics_Stop` to `LPSDynamics_IsEmpty` | M |
| 80181084 | 801810E8 | `__dt__15khGenElDoorBaseFv` | M |
| 80184034 | 801840F4 | `khEnDemoTelesaBig_Dtor`, `khEnDemoTelesaBig_ExecStateNop`, `khEnDemoTelesaBig_EnterStateNop` | M |
| 8018503C | 801850F4 | `khEnDemoTelesa2_Dtor` | M |
| 801D0BD0 | 801D0C30 | `JKRThread_ListDtor`, `JKRThread_Run` (now unsplit, with the code before them) | W |
| 8016169C | 80161618 | (the other way) `LPSDrawBbm_SetResource` went to the later unit | C: member of `__vt__10LPSDrawBbm` like `LPSDrawBbm_Draw`; the edge was medium with these two candidates |

Two boundaries moved again later, on a rule about static objects. A file with a
global object that has a destructor ends in a static initialiser that registers
that destructor, and the compiler puts the destructor (and other small inline
functions) right behind it. So a destructor that only such an initialiser refers
to, and that follows it directly, still belongs to the same file:

- `ParticleMgr_Dtor` (80161128) with the six inline functions before it belongs
  to `tu_8015FA80.cpp`. The next unit starts at `LPSDraw_DrawChildren` and is now
  `tu_801611CC.cpp`.
- `GlowSpriteMgr_Dtor` (80179A68) belongs to `tu_80178DC4.cpp`. The next unit is
  now `tu_80179AA8.cpp`.

The same pattern appears at 801484E0, 8016F3A8, 8017A81C, 80186A34, 801D1640,
801D19FC and 801D2AF4; those have not been moved.

The data ranges were recomputed with `tools/tu_data_ranges.py --apply`
(tier high). Its self-test has no miss with the new units. Three ranges
changed: `tu_80020920.cpp` `.bss` grew to 803A4CC0-803A4D00 (its pool base
is no longer used from two units), `tu_80178DC4.cpp` got `.bss` and `.sbss`
ranges, and `tu_801AEB28.cpp` lost `.data` 80391C58-80391CB8 (a jump table
of its first function; that function was counted as the unit's own because
of a float 0.0 in `J2DGrafContext`, which is now a unit of its own and no
longer the code directly before it).

### What stays open

- 148 of the proposed low units are still not applied. The code outside
  applied units is 42 runs. 41 of them (4,835 functions, counting the
  padding between aligned functions as functions) hold at least one
  boundary whose position is not pinned; `tu_pins.py --report` lists every
  run with the candidate gaps. One (801AE564-801AEB28, 7 functions, the
  rest of `J2DOrthoGraph`) is clean but ends at a medium edge with three
  candidates.
- New pins that did not make a unit because another unpinned boundary lies
  next to them: 80174728, 8019BE00 (start of the 32-byte-aligned run),
  801A9E20, 801AE564.
- Medium edges of applied units, 29 in all: 6 have a single candidate, 1
  moved (8016169C), 1 is disputed (8017A638), 21 keep two or three
  candidates and no kind separates them.
- Boundaries known to be missing inside applied units, none pinned
  (`tu_pins.py --report` lists them): `tu_80005760.cpp` (four pool-base
  splits, 3 to 14 candidate gaps each), `tu_8002967C.cpp` (109 gaps),
  `tu_8004D7FC.cpp` (8), `tu_800510C8.cpp` (9), `tu_80055B30.cpp` (17),
  `tu_800DDD54.cpp` (2), `tu_8017A81C.cpp` (2: before or after
  `PSVec2_RSqrtEstimate`), `tu_801D82FC.cpp` (three pool-base splits, 15
  to 27 gaps each).
- Libraries. The 32-byte-aligned run 8019BE00-801ADEE4 is one library's
  low-level code (alignment is per function, so it says nothing about the
  files inside). The MIT SDK headers place 125 `GX` functions between
  `GXInit` (801F1A8C) and `GXSetClipMode` (801FA540); that is evidence for
  the library, not for its edges or its files, and no code-derived boundary
  confirms an edge, so nothing was applied from it.

## Cores: the certain part of undecided files

`tools/tu_cores.py` adds a unit for files whose ends are not known exactly. The
evidence often proves that a boundary lies somewhere in a short stretch of
functions without saying where. The code between two such stretches is certain
all the same: it lies between the two boundaries wherever they are.

- There are 159 cores with 712,872 bytes of code. They are named
  `auto/core_<start>.cpp`; `auto/tu_<start>.cpp` still means that both ends are
  placed.
- **A core is a lower bound.** The real file also holds some of the functions
  beside it.
- **A core can hold more than one file**, because small files may leave no trace
  of their boundary. For 83 of the 159, links between the functions prove that
  they are one file. The other units have the same limit.
- `.text` is 90% assigned with them. The functions in the undecided stretches,
  210,552 bytes, stay out. Nothing in the binary found so far says which
  neighbour they belong to.

Self-test: each boundary that is known for sure was hidden, and the method run
again.

| Result | Boundaries |
|---|---|
| a stretch was found that holds the hidden boundary | 146 |
| only another boundary next to it was found, so a core ran across the hidden one | 4 |
| nothing was found, so a core ran across it | 14 |
| the hidden boundary was ruled out, which would make a core's edge wrong | 0 |

So the edges of a core can be trusted, but about one boundary in nine goes
unnoticed inside a core.

`__destroy_global_chain` is cut out of the core around it. It is listed in
`.dtors` after an entry of `__init_cpp_exceptions.cpp`, although its code comes
first, and decomp-toolkit can only order that when it is a piece of its own.

Run `tu_cores.py --apply` on a build made from a list without cores. The tool
stops if a file known to be one would be cut in two.

## More evidence: `tools/tu_more.py` and `tools/tu_walls.py`

Two more searches, one below `80100000` and one above it and in `.init`. Both keep the idea of a core and add new kinds of
evidence. Their docstrings explain each kind, and `--selftest` scores it. The numbers in the section above describe the state before.

| | Before | After |
|---|---:|---:|
| Units | 378 | 409 |
| of them cores | 159 | 192 |
| Undecided `.text` below `80100000` | 85,544 bytes | 73,912 bytes |
| Undecided `.text` from `80100000` on | 127,496 bytes | 110,352 bytes |

**Some units got smaller.** `tu_8014FEFC`, `tu_8017A81C`, `tu_801858E4`, `tu_801D82FC` (now 8 pieces) and `tu_802065F0` turned out to
hold a proven boundary. Leaving them whole would give a higher number and hide what is known.

**`.init`** has two cores now, `80003100-80003350` and `80003488-8000540C`. The way a function gives back its stack frame changes
between `memset` and `TRK_FillMem`. The 312 bytes in between hold three functions without a stack frame, so they can't be decided.
`8000540C-800054A8` are tables that the linker made.

### How far to trust it

- **Most kinds follow from how the compiler and the linker lay out a file:** holes in small data, second copies of a type record, objects that are
  out of order, pool bases, tables of functions. None of them contradicts a known boundary, apart from the disputed edge `8017A638`.
- **Some are habits of the source:** `CG`, `VB` and `VM` in `tu_more.py`, `V` and `B` in `tu_walls.py`. "Functions that share a helper or a
  variable sit together" holds up to a distance, and that limit was read from the same binary.
- **Held-out test for `CG`, `VB`, `VM`:** the limits were chosen on the code below `80100000` and tested on the code above it, and the other way round. The
  limits in use (16; 24; 8 and 16 functions) lie below what either half would have chosen, and make no mistake in either.
- **Held-out test for `tu_walls.py`:** with limits chosen on a random half of the known boundaries, a kind makes 0 to 0.8 mistakes per run. A few cores may
  therefore be too long at one end.
- **The stack frame kind rests on one run** of 93 functions, `8020675C-8020AFC8`. There is nothing else to test it on.
- **A core can still hold more than one file.** With each of 163 sure boundaries hidden in turn, 146 were found again and 17 missed.

### What stays open

- `80018A44-8001A29C` (22 functions) and `800EBB40-800EBD50`: a boundary is certain, its place is not.
- `801EDA94-801F19EC` (memory card functions, 16 KB): they share one block of `.bss`, and nothing in it separates files.
- `801B13C0-801B3218`, `801A16C0-801A3080`, `8018DAE0-8018F114`, `80200C74-802020D8`: same as the first point.
- `tu_walls.py` could decide 19,924 bytes more over the whole of `.text`. That part below `80100000` has not been applied.

## Data shows borders in the code

`tools/tu_walls.py` now uses the evidence of `tools/tu_more.py` as well, for all of `.text`, and three new kinds. This replaces the state described above.

| Kind | What it says | Uses | Wrong |
|---|---|---:|---:|
| C start of a file's data | Two functions tied to data on different sides of a file's first `.data` object are in two files. Such a start is a copy of the common header constants, or padding that differs between the USA and Japanese builds. | 225 (31 new) | 0; all in the right order |
| G data group | Functions tied to data that is proven to be one file's are in that file. | 382 | 0 |
| U unused run | What follows a `__sinit` is there because its file needs it. Three functions in a row that the file neither names nor holds in a table are not part of it. | 68 | 0 |

| | Before | After |
|---|---:|---:|
| Units with code | 409 | 441 |
| Undecided code | 182,600 bytes | 147,944 bytes |

**How far to trust it**

- **Kind U** was tested on the 376 functions after a `__sinit` that other links prove to be in its file. Only one file has functions there that it does not use, and never more than two in a row. The limit
  of three was read from this same data.
- **One border hidden at a time:** of 163 sure borders, 92 are found exactly, 62 lie in an undecided stretch and 9 go unnoticed.
- **Two neighbours hidden together:** of 127 pairs, both are found 118 times, one 7 times and neither 2 times. This test is there because the first version of this round joined the boot scene and the title
  scene: a narrow stretch explained one border and hid the other. The padding evidence of kind C separates them.
- So about one border in twenty can still go unnoticed inside a unit. A unit can hold more than one source file.

**Cut because a border inside is now proven:** `tu_80005760`, `tu_8002967C`, `tu_80037F74`, `tu_8004D7FC`, `tu_800510C8`, `tu_80055B30`, `tu_800DCC00`, `tu_801B8B0C` and some cores.

**What stays open:** 1,392 functions were open before this round. 69 of them use a constant, 441 only call other functions, and 313 do neither and use no variable. Nothing in the binary found so
far says which file those belong to. The largest stretches are `801EDDB8-801F19EC` (memory card), `801A16C0-801A3080` (sound) and `80200C74-802020D8` (C++ runtime).

### When running the tools again

- Don't run `tu_cores.py --apply` or `tu_more.py --apply` after `tu_walls.py`. It would undo the narrower rule that `tu_more.py` uses.
- `tu_data_ranges.py --extend` cuts the `.sbss` range of `core_8020B2C4` one byte too short and drops `DB_DataReceivedFlag`. The range has to end at `804D9868`.
- Two variables used to share the name `BootInfo`, which made the tools join two files. The one of the operating system is called `OS_BootInfo` now.
