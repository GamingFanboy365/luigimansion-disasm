# Data-section ranges for the applied translation units

Scope: the units applied in `config/GLME01/splits.txt` (GLME01, USA; 215 of
them in the first pass). For each unit the tool proposes ranges in `.rodata`, `.data`, `.bss`,
`.sdata` and `.sbss`. Inputs were only `orig/GLME01/sys/main.dol`, the dtk
assembly in `build/GLME01/asm`, `config/GLME01/symbols.txt`, `splits.txt`
and the project's own tools and docs.

## Update: file headers and alignment

This is the current state of `splits.txt`: 449 units, 396 of them with at least one of these ranges. This evidence took Splits from 83.45%
to 91.18%. The borders in `.text` that followed from it ([tu_boundaries.md](tu_boundaries.md), "Data shows borders in the code") took it to 93.16%, and unit starts that are proven
exactly (below) to 93.59%.

| Section | Units with a range | Bytes | Share of section |
|---|---|---|---|
| `.rodata` | 116 | 42,452 | 85.1% |
| `.data` | 325 | 1,461,036 | 93.4% |
| `.bss` | 135 | 1,226,960 | 95.6% |
| `.sdata` | 289 | 27,944 | 85.6% |
| `.sbss` | 134 | 3,412 | 54.9% |

New evidence. The scores are from `tu_data_ranges.py --selftest`, for USA / Japan:

| Kind | Idea | Right | Wrong |
|---|---|---|---|
| H | Nearly every file of the game starts its `.data` with the same constants (6 or 14 floats), used or not. A copy marks the start of a file. | 168 / 161 | 0 |
| A | A file's part of a section starts on 8 bytes. An object that does not is in the same file as the object before it. Not used in `.sbss`, where one file breaks the rule. | every known change of unit lies on 8 | 0 |
| R | A table that only its own stretch points to is in the same file. | 473 / 473 | 0 |
| C | A class table belongs to the only unit, among those link order allows, that has code of the class. | 219 / 219 | 0 |
| D | After the same bytes, the next object of one file has the same distance in both builds. Another distance is a file boundary. | 4,336 / 4,262 | 0 |

Two ideas were tried and dropped. One failed 7 of its 49 tests. The other had only one known case to test it on.

**Eight units hold only data** (ten before the last borders in the code were placed) (`auto/data_<start>.cpp`). Links, tables and alignment show that the content of each is one file. Whether that file
also has code is not known. `SystemFontData` is one of them, and there both ends are certain.

**Seven older ranges became shorter or went away** (eight in the Japanese build), mostly because they ran over the start of another file.

**Two ranges grew later.** `NoiseBytes_Buffer` (`.bss`) now belongs to the file of `EvtModelTex_DrawWarpedWorldQuad`, which reaches it from the address of its own `EvtModelTex_TexObj` (+0x20).
The four texture names behind the tables of `Cloth_CreateAll` (`.data`, 0x50 bytes) belong to that function's file for the same reason. Both hold in both versions.

**What is still missing**, counted before that, is 2.9 points of `.text`, 2.0 of `.data`, 1.1 of `.bss` and 0.3 of everything else.

| Object | Why it is not assigned |
|---|---|
| `AudioDsp_ChannelBlocks` (`.bss`, 0.5) | Used by functions in an undecided stretch of the sound engine. |
| `ObjType_CallbackTable` (`.data`) | 128 functions of `auto/core_800EA820.cpp` occur only in it. "A table is in the file of the functions only it holds" is right for 159 tables but wrong for 4, so it is not used. |
| `SinTableS16`, `CosTableS16` (`.data`) | Used from many files, and its stretch falls into seven pieces that nothing joins. |
| Map, demo and collision tables (`.data`) | Several pieces that nothing joins, or one file with no provable place in the order. |

**Unit starts that are proven exactly.** The first functions of a unit are normally not trusted, because copies of inline functions can follow the `__sinit` of the file before it. That doubt is
pointless where a split of `tools/tu_walls.py` leaves only one possible place for the border. `tu_walls.py --starts FILE` lists these starts (190, each of them a unit start) and `tu_data_ranges.py --starts FILE`
reads the list. It proves 486 more functions and places 237 more objects, among them 14 KB of the sound thread's memory. No object is claimed twice, none breaks the order, and the self-tests stay at 0 misses.

`MemCard_State` (50 KB of `.bss`) is placed now: the save functions that use it are a run that the file before them has no use for (kind U of `tools/tu_walls.py`).

For the USA version, run the tool **without** `--extend`. That option keeps the older ranges that were too long.

## Earlier update: cores, the window rule and the second build

The numbers in this section are from the second pass, and those in the sections
below it from the first.

The list now has 378 units: 219 with both ends placed, and 159
**cores**, the certain middle part of a file whose exact ends are not known
([tu_boundaries.md](tu_boundaries.md), "Cores").

| Section | Units with a range | Bytes | Share of section |
|---|---|---|---|
| `.text` | 378 | 1,909,552 | 90.2% |
| `.rodata` | 99 | 8,340 | 16.7% |
| `.data` | 225 | 1,092,772 | 69.8% |
| `.bss` | 108 | 1,129,148 | 88.0% |
| `.sdata` | 200 | 16,112 | 49.0% |
| `.sbss` | 87 | 2,420 | 38.5% |

299 of the 378 units have at least one data range. Most of the gain is a few
very large objects: `StaticDataArc` alone is 18% of the Splits score.

What changed in the tool:

- **Addresses are followed along the control flow.** A register counts as known
  at a label only when every way to reach the label agrees on it. Before, a
  value set in one `case` of a `switch` leaked into the next one, and
  `JAAMain_SeqCallback` seemed to use `StereoStream_Work`. That buffer now goes
  to `auto/tu_80193A38.cpp`, the only unit that uses it.
- **Offsets over 32 KB** (`addis`) and **loop indexes that start at 0** are
  followed too. The first ties `StaticDataArc` to the boot scene, whose code
  reaches a table behind it from the file's own pool base (`8021DFC0` +
  `0xE1074`). The second gives `AudioSeq_TrackRecords` its owner.
- **Switch tables are recognised by content**: words that all point inside one
  function. They used to be recognised by their placeholder name, so naming
  them hid them from the tool.
- **Functions after the last possible start of a unit count as proven**, also in
  units whose exact start is open.
- **The near rule (kind N).** An object used only by one core and the undecided
  stretches next to it goes to that core, when link order allows it. So does
  everything between a pool base and what the pool reaches, when one of them is
  such an object. Scored on objects whose owner is known: 17 right, 0 wrong.

Nineteen older ranges became smaller. In `auto/tu_80020920.cpp`, `.data` and
`.sdata` had taken in objects that belong to files before it. In
`auto/tu_80161618.cpp`, `.sbss` lost one pointer so that the single byte behind it
is not left in a piece too small to build. The other sixteen end in objects that
nothing ties to one file, mostly unused header constants and class names. Many
of those used to be hidden inside an oversized symbol, which has since been cut
to its true size.

**The window rule (kind W).** Being the only unit whose code uses a variable
does not prove that the unit defines it (control U in the self-test misses
often). It does much better together with link order: the unit must also lie
strictly between the owners of the nearest anchors on both sides, not
counting its own anchors.

| Test on objects whose unit is known from a static initialiser or a link | Count |
|---|---|
| Rule claims the object, and is right | 214 |
| Rule claims the object, and is wrong | 0 |
| Sole user is the wrong unit, and the rule refuses it | 6 |

This is strong evidence, not proof. The rule makes 1,895 claims after
every claim that is out of order with another one is dropped (121), because
nothing says which side is wrong. A small number of wrong claims with
no contradiction may remain. They would show up as `W` in the `kinds` column
of the `--tsv` table.

**The second build.** `tools/version_gaps.py` compares the distance between
neighbouring objects in the USA and Japanese builds. Inside one file that
distance is fixed, so a change means that a file boundary lies between them.
It proves four boundaries, and no range crosses any of them:

| Section | Last object before | First object after |
|---|---|---|
| `.data` | `AudioDvd_PathBuffer` (`8038F320`) | `AudioDsp_Microcode` (`8038F340`) |
| `.bss` | `lbl_803DAF88` | `MemCard_State` (`803DAFA0`) |
| `.bss` | `lbl_803F0248` | `StereoStream_Work` (`803F0260`) |
| `.bss` | `Ecb` (`804CB188`) | `lbl_804CB240` |

It finds so few because most files are the same in both builds, and the
padding between two files only changes when the sizes before it change by
something other than a multiple of the alignment.

**Large objects without a unit** are listed at the end of the update above.
Giving each of these a "file" of its own would raise the score without adding
knowledge, so they stay out.

## Files

| File | Content |
|---|---|
| `tools/tu_headers.py` | finds the header copies and the files that show only data; used by the tool below |
| `tools/version_gaps.py` | file boundaries proven by comparing two builds |
| `config/GLME01/splits.txt` | holds the data ranges of tier **high** |
| `tools/tu_data_ranges.py` | the tool; `--tsv` writes the per-unit table (unit, section, start, end, evidence, confidence, bytes, anchors, kinds, pins) |

The tier **medium** ranges (388 in all) are not applied; see "Tiers". The
existing `.text`, `.ctors` and `.sdata2` lines of `splits.txt` were not
changed and no unit was renamed.

## Result

Tier high (in `splits.txt`):

| Section | Units with a range | Bytes | Section size | Share |
|---|---|---|---|---|
| `.rodata` | 7 | 896 | 49,908 | 1.8% |
| `.data` | 137 | 109,004 | 1,566,676 | 7.0% (16.9% of the 645,076 bytes outside `StaticDataArc` and its padding) |
| `.bss` | 52 | 87,328 | 1,283,708 | 6.8% |
| `.sdata` | 123 | 8,968 | 32,881 | 27.3% |
| `.sbss` | 13 | 292 | 6,285 | 4.6% |

169 of the 215 units have at least one data range. 56 ranges carry
`align:4` (they start on a 4-byte, not 8-byte, boundary).

Tiers high + medium (not applied; `--tier medium`):

| Section | Units with a range | Bytes |
|---|---|---|
| `.rodata` | 8 | 1,096 |
| `.data` | 162 | 149,916 |
| `.bss` | 55 | 93,556 |
| `.sdata` | 146 | 10,952 |
| `.sbss` | 17 | 320 |

191 of 215 units have a range there. 24 units have no range in either tier
(listed at the end).

Build checks with the new `splits.txt`, from a removed `build/GLME01`:

```
$ python3 configure.py && ninja
...
[4/5] CHECK config/GLME01/build.sha1
build/GLME01/main.dol: OK
[5/5] PROGRESS
(progress report follows; its last line is "    Data: 0 / 0 bytes (100.00%)")
$ python3 tools/asm_roundtrip.py
Assembled 580 files
build/GLME01/asm_main.dol: OK (matches 77d49225e7d28b9777916cdbe5809345c570ecbc)
```

The tier-medium ranges gave the same two OK lines in a separate clean build.

## Method

`.text` is cut into 245 regions: the 215 applied units and the 30 runs of
unsplit code between them. Every function is in exactly one region. Anchors
are collected for all regions, because the unsplit code owns data too and
its anchors bound what the applied units can own.

An anchor is a data object that the compiler emits into the unit whose code
uses it:

| Kind | What | Why it is local to the unit |
|---|---|---|
| S | string literal used by code | literals are pooled per unit. Strings followed by more zero padding than alignment needs are char arrays and are left out (same rule as `tu_boundaries.py`) |
| J | switch jump table | owner is the function its entries point into |
| P | pooled addressing: code forms `base + constant` and lands in a different symbol from `base` | the compiler knows the distance between two objects only when it lays both out itself |
| G | guard byte of a function-local static, and the object stored to inside the guarded block | emitted with the function |
| I | object stored to by the unit's `__sinit`, passed to `__register_global_object` (object or chain node), or reached by pooled addressing inside `__sinit` | a static initialiser constructs the objects its own unit defines |
| L | object linked to an anchor by a pointer that cannot leave the unit | see below |

Kind F (float/double constants in `.rodata`) is implemented but finds
nothing: this binary keeps them in `.sdata2`.

Links (kind L). Two pointer relations stay inside one unit:

- T: a pointer stored in data to the start of a string literal. The literal
  is emitted by the unit that holds the pointer.
- K: the RTTI structure. A vtable points at the class's RTTI record; the
  record points at the class-name string and at a base-class list in
  `.data`; the list points at the unit's own copies of the base classes'
  RTTI records in `.sdata` (the copies repeat in every unit, see
  `docs/roadmap.md`), which point at their own copies of the names.

Objects connected by these pointers form a group. A group takes the region
of any member that is an anchor or lies inside a region's span, and this is
repeated until nothing changes. A group that would touch two regions is set
aside (there are none). This is how most `.sdata` ranges and the tails of
`.data` ranges (name strings, base lists, vtables) are reached.

Rules applied to the anchors:

- An object claimed for two regions is not an anchor.
- In each section the anchors, sorted by address, must be in region order.
  Anchors outside the longest ordered subsequence are dropped. None had to
  be dropped in either tier.
- A unit's range runs from its first anchor to the end of its last anchor.
  **No range is extended past its anchors.** The table's `start_pin` and
  `end_pin` columns only say where a boundary happens to be exact:
  `adjacent` means the neighbouring symbol is an anchor of another region,
  `pool-base` means the range starts at the unit's pool base (see below).
  78 of the 332 ranges are pinned at both ends.
- A range with a single anchor (54 of 332) is just that symbol.

### Tiers: proven and unproven functions

While testing, the `.text` boundaries turned out to be a few functions
early at some `__sinit` units (see "Surprises"). A unit's first functions
can be the tail of the unit before it, and an anchor claimed by such a
function would pull the previous unit's last objects into the wrong unit
without breaking the order. So each region's first functions are treated as
*unproven* until one of these holds (everything after a proven function is
proven, because a misplaced tail is a prefix of the region):

- the function uses a float, double or string literal whose value the last
  unit of the previous region also uses at a different address (one unit
  never holds two copies of a value);
- it is the region's `__sinit` or last function, shares a pooled literal
  or pool base with a proven function, or uses a pooled literal at a higher
  address than one a proven function uses.

4,423 of 11,363 functions stay unproven. That number is large because the
test is strict, not because that many functions are misplaced: an applied
unit can hold several source files, and its earlier files share nothing
with the last one.

- **high**: anchors claimed by proven functions, plus links. Does not depend
  on where the unit's first function really is.
- **medium**: also anchors claimed only by unproven functions (kinds `S?`,
  `J?`, `P?`, `G?`) and the vtable rule V. Correct if the unit's `.text`
  start is the true start of its translation unit. If instead the first
  function is the previous unit's tail, the start of the range would
  include the previous unit's last objects.

Vtable rule V (medium only): a vtable is claimed for region R when every
function that appears in this vtable and in no other is in R, every code
reference to the vtable is in R, there is at least one of each, and all of
those functions are proven. It claims 59 of 429 vtables.

### Fitting the ranges to dtk and to the round-trip

The second point below is history. `tools/asm_roundtrip.py` now tells the linker
to keep one symbol of every section (`FORCEACTIVE`), as decomp-toolkit does for
its own objects. No range is shortened for its sake any more, and class
`Liveness` is gone.

- Ranges start and end where a symbol starts. One range was trimmed by 3
  bytes because it began at an odd-addressed byte object
  (`auto/tu_8010C908.cpp` `.sdata` 804D4CCD → 804D4CD0).
- `tools/asm_roundtrip.py` links objects assembled from the `.s` files, and
  in that link the linker drops a whole section of an object when nothing
  live refers to any symbol in it. The first attempt failed for this
  reason: seven symbols in six leftover pieces were dropped and everything
  behind them moved (`lbl_8035BFC4`, `lbl_8035C8FC`, `lbl_8035CF04`,
  `lbl_804D3190`, `lbl_804D3198`, `lbl_804D32AC`, `lbl_804D3344`). They are
  RTTI records, names and base lists of classes whose vtable is not in the
  binary (`EnChase` is one), so nothing refers to them. The tool now
  models this (class `Liveness`; its prediction matched the seven symbols
  exactly). Two of the six pieces went away once RTTI records without a
  vtable were walked too. For the other four, two `.data` ranges were
  shortened by one symbol each so the unreferenced objects stay in a piece
  that is kept:
  - `auto/tu_800CB928.cpp` `.data` end 8035C8FC → 8035C7F8
  - `auto/tu_800CD9EC.cpp` `.data` end 8035CF04 → 8035CE38

## Self-test

All numbers come from `python3 tools/tu_data_ranges.py --selftest --findings`. Columns: `also` = the hidden object is
also an anchor of another kind and the region agrees; `own` = inside the
span the other kinds give the same region; `edge` = next to that span, in
order; `between` = the region has no other span there, in order (proves
little); MISS-in = inside another region's span, or claimed by two;
MISS-ord = out of order.

Hide one kind, no links, tier high:

| Hidden | Section | Objects | also | own | edge | between | MISS |
|---|---|---|---|---|---|---|---|
| S | .rodata | 7 | 0 | 0 | 0 | 7 | 0 |
| S | .data | 185 | 6 | 39 | 138 | 2 | 0 |
| S | .sdata | 536 | 0 | 0 | 0 | 536 | 0 |
| J | .data | 50 | 0 | 31 | 13 | 6 | 0 |
| P | .rodata | 17 | 0 | 0 | 0 | 17 | 0 |
| P | .data | 147 | 76 | 29 | 24 | 18 | 0 |
| P | .bss | 69 | 32 | 1 | 24 | 12 | 0 |
| G | .sbss | 55 | 0 | 0 | 3 | 52 | 0 |
| I | .data | 312 | 70 | 26 | 168 | 48 | 0 |
| I | .bss | 100 | 32 | 3 | 6 | 59 | 0 |
| I | .sdata | 1 | 0 | 0 | 0 | 1 | 0 |
| I | .sbss | 16 | 0 | 0 | 1 | 15 | 0 |
| **total** | | **1,495** | **216** | **129** | **377** | **773** | **0** |

So 345 anchors are confirmed by a different kind from different functions,
377 are only shown to sit next to the right span, 773 cannot be checked
this way, and none is contradicted. Tier medium: 1,986 hidden, 278 also,
267 own, 542 edge, 899 between, 0 misses.

Control. The rule the earlier attempt used, "only one region's code refers
to the variable" (kind U, never used for ranges), run through the same
test: 3,551 objects, **8 inside another region's span and 89 out of
order**. The test does detect that rule's failures.

Hide a whole section's code anchors and predict it from the other sections
through the links, tier high:

| Section | Hidden | also | own | edge | between | MISS |
|---|---|---|---|---|---|---|
| .rodata | 24 | 0 | 1 | 0 | 23 | 0 |
| .data | 618 | 15 | 12 | 67 | 524 | 0 |
| .bss | 137 | 0 | 0 | 0 | 137 | 0 |
| .sdata | 537 | 0 | 78 | 195 | 264 | 0 |
| .sbss | 71 | 0 | 0 | 0 | 71 | 0 |

This is the independent check for `.sdata`: the RTTI links from `.data`
alone place 78 of the `.sdata` string anchors inside the right unit and
195 next to it, none wrong.

Links: of 5,931 T pairs and 5,843 K pairs, 192 and 566 have both ends
placed by code anchors alone; all 758 are in the same unit, and no pair is
forbidden by the order.

Vtable rule: of the vtables placed by the other evidence, the rule claims
43 and all 43 are right; 16 more claims are for vtables not otherwise
placed and fit the order. The test cannot see the rule's main risk (a
weak class whose functions are all in a misplaced tail), which is why V
only uses proven functions and stays in tier medium.

Kinds that were tested and not used: IA (object whose address is in r3 at
another call inside `__sinit`) had no miss in 123 objects, but that a call
argument is the unit's own object is not something the compiler guarantees.

What the self-test does not show:

- `.sbss`: the 55 guard objects have no second kind to be scored against
  (0 `also`, 0 `own`). The ranges rest on the guard pattern itself and on
  the order check. 13 units, 292 bytes.
- `.bss` has no links, so it rests on P and I only (32 objects carry both,
  from different functions, and agree).
- The `between` column: 773 anchors are the only evidence for their unit in
  that section.

### Pooled addressing (kind P)

When a unit addresses its data through a base register, the base is the
same object for all functions of the unit, and it looks like the first
object the unit puts in the section:

- all 173 `.data` bases and all 10 `.rodata` bases are 8-byte aligned (56%
  and 74% of all symbols in those sections are); 46 of 47 `.bss` bases
  (69% of all `.bss` symbols);
- sorted by address, the functions using one base never overlap the
  functions using the next base in `.text` (0 of 227 neighbouring pairs);
- of 29,810 (base, lower string or jump table) pairs in `.data`, none has
  the literal used at or after the base's first user.

This is only used as a label (`start_pin: pool-base`), not to extend any
range. Extending a unit up to the next unit's pool base was considered and
left out: it would also need the next unit's first source file to be the
one that owns the base, which can be shown for few units, and the gain
was about 26 KB of `.data`.

Three bases are addressed from two regions and are not anchors:

| Object | Regions | Reading |
|---|---|---|
| `SinTableS16` (.data 80218238) | tu_80057CFC, tu_80160EA4 | `SinTableS16+0x3800` lands in `CosTableS16`: one object that `symbols.txt` holds as two |
| `khEnGoldRat_StaticData` (.data) | tu_8018503C (`StaticInit_khEnGoldRatStateTable`), tu_80185864 (`khEnGoldRat_Dtor`) | the destructor at the start of tu_80185864 uses the previous unit's pool base, so it belongs to the previous unit |
| `PlayerCam_SpecialMode` (.bss) | tu_80020920, tu_80024774 | one object seen from both units (or the two are one unit) |

A fourth risk stays: P treats two symbols as two objects. If `symbols.txt`
cuts one object of another unit in two and a single region addresses it
through a base, P would claim it. Only the `SinTableS16` and
`PlayerCam_SpecialMode` cases were caught, by having users in two regions.

## Left out, and why

- **Variables used by one unit only** (the old rule): fails the control
  test above.
- **General pointers between data objects** (tables of pointers to other
  tables): not guaranteed to stay in one unit. An exploratory run found 20
  such pointers whose two ends cannot be in the same unit.
- **Function-pointer and member-function-pointer tables**: the table can be
  in a different file from the functions.
- **Vtables in general**: only through RTTI links from an anchored object
  (high) or the vtable rule (medium). 170 of the 429 vtables are placed in
  neither tier.
- **Anything between a unit's last anchor and the next unit's first**: not
  assigned. The largest such hole in `.data` (apart from the one holding
  `StaticDataArc`) is 80306258–8034B560, 283,400 bytes, between the ranges
  of tu_80045DBC and tu_8006AD00, which are 20 units apart in `splits.txt`;
  none of the 19 units between them has a high-tier `.data` anchor.
- **`.bss`/`.sbss` variables reached only through `@sda21` or direct
  symbol references**: no compiler-level evidence of the owner.
- 24 units with no range in either tier: tu_80008418, tu_80009540,
  tu_8000965C, tu_80009B80, tu_800405F0, tu_80046614, tu_80058354,
  tu_8005C2D4, tu_8005C7AC, tu_8005CD84, tu_8005E0C0, tu_8005EF84,
  tu_8005F280, tu_80066DB8, tu_80072094, tu_800895A8, tu_80094F94,
  tu_800AB0C0, tu_800D50AC, tu_80160EA4, tu_8016F3A8, tu_80179AA8,
  tu_80190E68, tu_80192120.
- 22 units with a range only in tier medium: tu_8000B8D8, tu_8001461C,
  tu_80030138, tu_8003A430, tu_80044244, tu_80044420, dataselect.cpp,
  tu_8004D7FC, tu_80055B30, tu_8005CEBC, tu_8005FDD4, tu_80084DA4,
  tu_80089BD8, tu_8008B8F0, tu_8008C85C, tu_8009B678, tu_8009D448,
  tu_8009D848, tu_8009DD18, tu_800AA128, tu_801D82FC, tu_802065F0.

## Surprises

1. **Some `.text` boundaries are one or two functions early.** Twelve
   vtables are referenced from exactly two neighbouring regions, and in the
   later region only by one of its first four functions, each time the
   destructor of the earlier unit's class:

   | Vtable | Earlier unit | Later unit | Function at the start of the later unit |
   |---|---|---|---|
   | `__vt__9AISnowman` | tu_80070398 | tu_80071920 | `AISnowman_Dtor` |
   | `__vt__5AIIce` | tu_80071920 | tu_80071DC8 | `AIIce_Dtor` |
   | `__vt__12DustlevelMgr` | tu_8012E350 | tu_80130A88 | `__dt__12DustlevelMgrFv` |
   | `__vt__12Bill3Manager`, `__vt__12Bill2Manager`, `__vt__11BillManager` | tu_8014FEFC | tu_80151FB4 | `Bill3Manager_Dtor`, `Bill2Manager_Dtor` |
   | `__vt__10MapCoinMgr` | tu_80156B44 | tu_80158BA8 | `__dt__10MapCoinMgrFv` |
   | `__vt__13PEBurstVacuum` | tu_8016D2E0 | tu_8016EC88 | `PEBurstVacuum_Dtor` |
   | `__vt__12MdlCobwebMgr`, `__vt__13MdlDataCobweb` | tu_80170E7C | unsplit 80172D84– | `__dt__12MdlCobwebMgrFv`, `MdlDataCobweb_Dtor` |
   | `__vt__11khEnGoldRat` | tu_8018503C | tu_80185864 | `khEnGoldRat_Dtor` (and `khEnGoldRat_DtorThunk` before it) |
   | `__vt__12J3DShapeDraw` | unsplit 801B058C– | tu_801B89C0 | `__dt__12J3DShapeDrawFv` |

   The `khEnGoldRat` case is certain (the destructor uses the previous
   unit's pool base). The others are the same pattern and are an
   inference. `tu_8006AD00` starts with `AIGirl_Dtor` in the same way.
   This fits the limitation `docs/tu_boundaries.md` already lists ("tails
   may be longer").

   **These boundaries have since been moved** (the table above uses the
   unit names from before the move). Each unit that lost its first
   functions was renamed to its new start:

   | Boundary was | Now | Functions that moved to the earlier unit | Later unit's new name |
   |---|---|---|---|
   | 80071920 | 80071A00 | `fn_80071920`, `AISnowman_Dtor` | tu_80071A00 |
   | 80071DC8 | 80071E80 | `AIIce_Dtor` | tu_80071E80 |
   | 80130A88 | 80130C14 | `DustlevelMgr_InitRecordPools`, `MaxU32`, `__dt__12DustlevelMgrFv` | tu_80130C14 |
   | 80151FB4 | 8015209C | `Bill3Manager_Dtor`, `Bill2Manager_Dtor` | tu_8015209C |
   | 80158BA8 | 80158D1C | `CoinManager_InitPools`, `__dt__10MapCoinMgrFv` | tu_80158D1C |
   | 8016EC88 | 8016ED04 | `PEBurstVacuum_Dtor` and the eight one-instruction `PEBurstVacuum` methods after it | tu_8016ED04 |
   | 80172D84 | 80172F74 | the `MdlCobwebMgr`, `MdlDataCobweb`, `MdlCobwebRec` and `MdlDataPeObakeP` destructors | (next code is unsplit) |
   | 80185864 | 801858E4 | `khEnGoldRat_DtorThunk`, `khEnGoldRat_Dtor` | tu_801858E4 |
   | 801B89C0 | 801B8B0C | the `J3DShapeDraw` and `J3DShapeMtx` family destructors and getters | tu_801B8B0C (the moved functions are now unsplit) |
   | 8006AD00 | 8006ADDC | `AIGirl_Dtor` | tu_8006ADDC (the moved function is now unsplit) |

   The evidence in each case is that the destructor writes a vtable that
   only the earlier unit otherwise uses; functions lying between the
   earlier unit's last proven function and that destructor moved with it,
   because a unit's code is contiguous. `MdlDataPeObakeP`'s destructors
   moved because the earlier unit's static initialiser
   (`StaticInit_MdlEffectData`) builds that class. At 8015209C the boundary
   stops before `MoneyManager_Ctor`: both neighbours call it, so which unit
   it belongs to is not settled. Both builds still reproduce the retail
   `main.dol` after the move, and re-running the tier-high pass changed one
   range: the gold rat unit's `.data` now starts at its pool base
   `80388458`, which was set aside before because two units appeared to
   use it. The existing `.sdata2` ranges were not re-examined.

   `tools/tu_pins.py` later turned this into a rule, tested it and moved
   nine more boundaries, which renamed nine units, some of them named in
   this document (`tu_80024774` is now `tu_80024874`, `tu_8006C0D8`
   `tu_8006C190`, `tu_80072094` `tu_8007214C`, `tu_800E0B54`
   `tu_800E0BB8`, `tu_80160EA4` `tu_801611CC`, `tu_8016169C`
   `tu_80161618`, `tu_80181084` `tu_801810E8`, `tu_80184034`
   `tu_801840F4`, `tu_8018503C` `tu_801850F4`). The table is in
   `docs/tu_boundaries.md`, "More evidence".
2. **Pool bases mark where a unit's `.data`/`.bss`/`.rodata` starts** (see
   above). They also separate source files inside one applied unit:
   `tu_80005760` uses five `.bss` bases, each from its own run of functions,
   which suggests it holds several source files. 9 regions use more than
   one `.data` base and 6 more than one `.bss` base. This could give finer
   `.text` boundaries later; it was not used here.
3. **RTTI records without a vtable** exist (`EnChase` is one) and nothing
   refers to them. A split that isolates them in their own piece used to break
   `asm_roundtrip.py`; it now keeps such pieces.
4. `symbols.txt` joins some neighbouring objects into one symbol
   (`lbl_8035BFC4`, 0xA4 bytes, holds pointer lists, a run of zeros and a
   class-name string). Ranges follow the symbols as they are; none was
   edited.
5. No anchor had to be dropped for breaking the link order, in any
   section, in either tier.

## What is verified and what is inferred

Verified by running it:

- both builds reproduce the retail `main.dol` with the tier-high ranges, and
  separately with the tier-medium ranges;
- the self-test counts above;
- the existing lines of `splits.txt` are unchanged.

Inferred, not directly checkable from the binary:

- that the anchor kinds are local to a unit (from how the compiler emits
  literals, pools and guards; supported by 0 misses and by the control
  failing);
- that everything between two anchors of a unit belongs to it (link-order
  contiguity);
- tier medium's assumption about unit starts;
- the reading of the twelve destructor cases other than `khEnGoldRat`.

## Reproduce

```sh
python3 configure.py && ninja                       # needs build/GLME01/asm
python3 tools/tu_data_ranges.py --selftest --findings
python3 tools/tu_data_ranges.py --tsv build/GLME01/tu_data_ranges.tsv
python3 tools/tu_data_ranges.py --apply             # tier high into splits.txt
python3 tools/tu_data_ranges.py --apply --tier medium
# the Japanese build: port the units, then add what its own code shows
python3 tools/port_symbols.py --from GLME01 --to GLMJ01 --splits
python3 tools/tu_data_ranges.py --splits config/GLMJ01/splits.txt --symbols config/GLMJ01/symbols.txt \
    --dol orig/GLMJ01/sys/main.dol --asm build/GLMJ01/asm --extend --apply
python3 configure.py && ninja && python3 tools/asm_roundtrip.py
```

The tool replaces data ranges written by an earlier run and gives the same
file when run again on its own output.
