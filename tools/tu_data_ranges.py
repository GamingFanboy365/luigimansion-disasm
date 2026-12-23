#!/usr/bin/env python3
"""Work out which data-section ranges belong to each applied translation unit.

Input: orig/GLME01/sys/main.dol, the dtk assembly in build/GLME01/asm,
config/GLME01/symbols.txt and config/GLME01/splits.txt. Nothing else.

The linker lays every section out in link order, so the units' parts of
.rodata/.data/.bss/.sdata/.sbss follow their order in .text and each unit's
part of a section is one contiguous range. `.text` is cut into regions: the
applied units of splits.txt and the runs of unsplit code between them (each
one or more unknown units). Every function belongs to exactly one region.
The tool collects *anchors*, data objects the compiler emits into the unit
whose code uses them, for unsplit regions too, because they bound what the
applied units can own.

Anchor kinds:

  S   string literal used by code (strings followed by more zero padding
      than alignment needs are char arrays and are left out)
  J   switch jump table; owner = the function its entries point into
  F   float/double constant in .rodata that is only ever loaded with
      lfs/lfd of the matching width (none exist in this binary)
  P   pooled addressing: code forms `base + constant` and the result lies
      in a different symbol from `base`. The compiler only knows the
      distance between two objects it lays out itself, so both objects are
      defined in the unit that holds the code. A base used from two regions
      is not an anchor (it is one object that symbols.txt cuts in two, or
      the .text boundary between the regions is wrong)
  G   guard byte of a function-local static (lbz; extsb.; bne; ...; li 1; stb)
      and the object stored to inside the guarded block (the static itself)
  I   object stored to directly by the unit's static initialiser, passed to
      __register_global_object as the object (r3) or chain node (r5), or
      reached by pooled addressing inside the static initialiser
  L   linked: an object reached from an anchored or enclosed object by a
      pointer that can only stay inside one unit:
        T  a pointer to the start of a string literal
        K  the RTTI structure: vtable -> RTTI record -> class-name string
           and base-class list -> the unit's own copies of the base
           classes' RTTI records
      A group of linked objects takes the region of any member that is an
      anchor or lies inside a region's span; repeated until nothing changes.
  W   sole user inside the link-order window: only one region's code uses
      the variable, and that region also lies strictly between the regions
      of the nearest S/J/F/P/G/I/L anchors on both sides (the region's own
      anchors are not counted). See add_window_rule()
  N   used only by one core (tools/tu_cores.py) and the undecided stretches
      of code next to it, inside the link-order window; and every object
      between a pool base and its targets when one of them is such an
      object. See add_near_rule()
  V   vtable rule (tier medium only), see add_vtable_rule()

  GA, IA (address in r3 at a call inside a guarded block or a static
  initialiser) and U (variable used by one region only) are only scored by
  the self-test; they are never used for ranges.

Proven and unproven functions. The compiler emits out-of-line copies of
inline functions after `__sinit`, and the .text boundaries were placed from
literal sharing, so the first functions of a region may really be the tail
of the unit before it (the tool lists cases where a destructor at the start
of a unit writes the vtable of the previous unit's class). Model.
_unproven_heads() marks the functions at the start of each region that
cannot be shown to belong to it. Anchors claimed by those functions get a
`?` kind (S?, J?, P?, G?).

Tiers:

  high    kinds S J F P G I W N from proven functions, plus L
  medium  also the `?` kinds and V. These are right if the unit's .text
          start is the true start of its translation unit.

Rules:

  * An object whose anchors name two regions is not an anchor (reported).
  * In each section the anchors, sorted by address, must be in region
    order. Anchors outside the longest ordered subsequence are dropped and
    reported.
  * A unit's range in a section runs from its first anchor to the end of
    its last anchor. It is never extended past them. start_pin/end_pin in
    the table say when a boundary is known to be exact: `adjacent` (the
    neighbouring symbol is an anchor of another region) or `pool-base`
    (the range starts at the unit's pool base; see pool_report()).
  * Ranges are cut to symbol boundaries on 4-byte alignment.

Self-test (`--selftest`): each anchor kind is hidden in turn, the spans are
rebuilt from the other kinds, and the hidden anchors are scored: `also`
(the object is also an anchor of another kind, same region), `own` (inside
the span predicted for the same region), `edge` (next to that span, in
order), `between` (the region has no other span; in order, proves little),
MISS-in (inside another region's span or claimed by two), MISS-ord (out of
order). The same is done per section through the links, for the links
themselves and for the vtable rule. The window rule has its own test,
window_test(), on objects placed by a static initialiser or a link.

Usage:
    python3 tools/tu_data_ranges.py                         # summary
    python3 tools/tu_data_ranges.py --selftest --findings   # tests and oddities
    python3 tools/tu_data_ranges.py --tsv ranges.tsv        # per-unit table, both tiers
    python3 tools/tu_data_ranges.py --apply [--tier medium] # rewrite splits.txt
    python3 tools/tu_data_ranges.py --write-splits FILE     # write new splits to FILE
    --splits/--symbols/--dol/--asm name another build; --extend keeps its ported ranges

Existing .text/.ctors/.sdata2 lines of splits.txt are kept as they are; data
ranges written by an earlier run are replaced.
"""

import argparse
import bisect
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from asmparse import current_asm_files, iter_functions  # noqa: E402
from dol import Dol  # noqa: E402
import tu_headers as TH  # noqa: E402
from symtab import ASM_REF_RE, SymbolTable, asm_symbol_addr, switch_tables  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DOL_PATH = ROOT / "orig/GLME01/sys/main.dol"
SYMBOLS = ROOT / "config/GLME01/symbols.txt"
SPLITS = ROOT / "config/GLME01/splits.txt"
ASM_DIR = ROOT / "build/GLME01/asm"

TEXT_START = 0x80005760
OUT_SECTIONS = (".rodata", ".data", ".bss", ".sdata", ".sbss")
DATA_SECTIONS = OUT_SECTIONS + (".sdata2",)
POOL_SECTIONS = (".rodata", ".data", ".bss")
BASE_KINDS = ("S", "J", "F", "P", "G", "I", "H")
HIGH_KINDS = BASE_KINDS + ("W", "N", "C")
MEDIUM_KINDS = HIGH_KINDS + ("S?", "J?", "F?", "P?", "G?", "H?", "V")
DEFAULT_KINDS = HIGH_KINDS
TEST_ONLY_KINDS = ("GA", "IA", "U")

SYM_RE = ASM_REF_RE  # also matches the quoted names dtk writes
LABEL_RE = re.compile(r"L_([0-9A-Fa-f]{8})$")
OFF_RE = re.compile(r"^(?P<off>-?(?:0x[0-9a-fA-F]+|\d+))\((?P<reg>r\d+)\)$")
NUM_RE = re.compile(r"^-?(0x[0-9a-fA-F]+|\d+)$")
LOADS = {"lwz", "lbz", "lhz", "lha", "lfs", "lfd", "lwzu", "lbzu", "lhzu", "lhau", "lfsu", "lfdu", "lmw"}
STORES = {"stw", "stb", "sth", "stfs", "stfd", "stwu", "stbu", "sthu", "stfsu", "stfdu", "stmw"}
FWIDTH = {"lfs": 4, "lfsu": 4, "lfd": 8, "lfdu": 8}
BIG_FUNCTION = 0x400      # no known copy of an inline function is this long
VOLATILE = ["r0"] + [f"r{i}" for i in range(3, 13)]


def hx(a: int) -> str:
    return f"{a:08X}"


class Access:
    """One data access in code. mode: addr, load, store, call."""
    __slots__ = ("pc", "mode", "mn", "addr", "base", "regs", "callee")

    def __init__(self, pc, mode, mn, addr=None, base=None, regs=None, callee=None):
        self.pc, self.mode, self.mn, self.addr, self.base = pc, mode, mn, addr, base
        self.regs, self.callee = regs, callee


def scan_function(f, sym_addr) -> List[Access]:
    """Track `lis/addi` address formation and constant offsets from it, along the
    control flow: a register is known at a label only when every way to reach
    that label agrees on it."""
    index = {ins.addr: i for i, ins in enumerate(f.insns)}
    entry: Dict[int, Optional[dict]] = {}       # instruction index -> state on entry (labels only)
    succ: Dict[int, List[int]] = {}
    tables = [i for i, ins in enumerate(f.insns) if ins.mn == "bctr"]
    targeted = set()
    for i, ins in enumerate(f.insns):
        if ins.mn.startswith("b") and ins.mn not in ("bl", "bctrl", "blrl", "blr", "bctr") and ins.ops:
            m = LABEL_RE.search(ins.ops[-1])
            t = index.get(int(m.group(1), 16)) if m else None
            if t is not None:
                succ[i] = [t]
                targeted.add(t)
    if tables:
        # the entries of a jump table are the labels after dead ends that nothing else reaches
        dead = {i + 1 for i, ins in enumerate(f.insns) if ins.mn in ("b", "blr", "bctr")}
        cases = sorted(i for i in range(len(f.insns)) if i in dead and i not in targeted)
        cases += sorted(i for i in targeted if i not in dead)
        for b in tables:
            succ[b] = cases
            targeted.update(cases)
    for t in targeted:
        entry[t] = None         # not reached yet
    while True:
        before = dict(entry)
        acc = _scan(f, sym_addr, entry, succ, targeted)
        if entry == before:
            return acc


def _meet(entry: Dict[int, Optional[dict]], i: int, val: dict):
    old = entry.get(i)
    entry[i] = dict(val) if old is None else {r: v for r, v in old.items() if val.get(r) == v}


def _scan(f, sym_addr, entry, succ, targeted) -> List[Access]:
    def res(op):
        m = SYM_RE.match(op)
        if not m:
            return None
        name, _, off = m.group("sym").partition("+0x")      # SYMBOL+0x4@sda21
        a = asm_symbol_addr(name, sym_addr)
        return None if a is None else (a + int(off or "0", 16), m.group("rel"))

    acc: List[Access] = []
    val: Dict[str, Tuple[int, int]] = {}  # reg -> (address, base address)
    live = True
    for i, ins in enumerate(f.insns):
        if i in targeted:
            if live:
                _meet(entry, i, val)
            val = dict(entry[i] or {})
            live = True
        elif not live:
            val, live = {}, True
        ops, mn = ins.ops, ins.mn
        if i in succ:
            for t in succ[i]:
                _meet(entry, t, val)
        if mn in ("b", "blr", "bctr"):
            live = False
            continue
        if mn in ("bl", "bctrl", "blrl"):
            acc.append(Access(ins.addr, "call", mn, regs={r: val[r] for r in ("r3", "r4", "r5") if r in val},
                              callee=ops[0] if ops else None))
            for r in VOLATILE:
                val.pop(r, None)
                val.pop("#" + r, None)
            continue
        if not ops:
            continue
        dst = ops[0]
        # Loop indexes: "#rN" is in the state while rN started at 0 and only grew.
        # The first pass then uses the address itself, so base + index counts as base.
        index = "#" + ops[1] in val if len(ops) == 3 else False
        if mn == "li" and len(ops) == 2 and NUM_RE.match(ops[1]) and int(ops[1], 0) == 0:
            grows = True
        else:
            grows = mn == "addi" and index and bool(NUM_RE.match(ops[2])) and int(ops[2], 0) >= 0
        if mn == "add" and len(ops) == 3:
            known = [x for x, y in ((ops[1], ops[2]), (ops[2], ops[1])) if x in val and "#" + y in val]
            if len(known) == 1:
                at = val[known[0]]
                val.pop("#" + dst, None)
                val[dst] = at
                continue
        if grows:
            val["#" + dst] = (0, 0)
        elif mn not in LOADS and mn not in STORES and not mn.startswith(("cmp", "b", "st", "mt")) \
                or mn in LOADS and not dst.startswith("f"):
            val.pop("#" + dst, None)
        if mn == "lis":
            val.pop(dst, None)
            continue
        if mn == "li" and len(ops) == 2:
            r = res(ops[1])
            if r and r[1] == "sda21":
                val[dst] = (r[0], r[0])
                acc.append(Access(ins.addr, "addr", mn, r[0], r[0]))
            else:
                val.pop(dst, None)
            continue
        if mn in ("addi", "ori", "addic", "addic.") and len(ops) == 3:
            r = res(ops[2])
            if r and r[1] in ("l", "sda21"):
                val[dst] = (r[0], r[0])
                acc.append(Access(ins.addr, "addr", mn, r[0], r[0]))
                continue
            if ops[1] in val and NUM_RE.match(ops[2]):
                a, b = val[ops[1]]
                a += int(ops[2], 0)
                val[dst] = (a, b)
                acc.append(Access(ins.addr, "addr", mn, a, b))
                continue
            val.pop(dst, None)
            continue
        if mn in ("addis", "subis") and len(ops) == 3 and ops[1] in val and NUM_RE.match(ops[2]):
            # the high half of an offset over 32 KB; the access follows with the low half
            a, b = val[ops[1]]
            step = int(ops[2], 0)
            step = (step - 0x10000 if step >= 0x8000 else step) << 16
            val[dst] = (a + (step if mn == "addis" else -step), b)
            continue
        if mn == "mr" and len(ops) == 2:
            if ops[1] in val:
                val[dst] = val[ops[1]]
            else:
                val.pop(dst, None)
            continue
        if mn in LOADS or mn in STORES:
            mode = "load" if mn in LOADS else "store"
            op = ops[1] if len(ops) > 1 else ""
            r = res(op)
            if r and r[1] in ("l", "sda21"):
                acc.append(Access(ins.addr, mode, mn, r[0], r[0]))
            else:
                m = OFF_RE.match(op)
                if m and m.group("reg") in val:
                    a, b = val[m.group("reg")]
                    acc.append(Access(ins.addr, mode, mn, a + int(m.group("off"), 0), b))
            if mode == "load" and not dst.startswith("f"):
                val.pop(dst, None)
            continue
        if dst in val and not mn.startswith(("cmp", "b", "st", "mt")):
            val.pop(dst, None)
    return acc


class Region:
    def __init__(self, idx: int, name: Optional[str], start: int, end: int):
        self.idx, self.name, self.start, self.end = idx, name, start, end

    @property
    def applied(self) -> bool:
        return self.name is not None

    def label(self) -> str:
        return self.name or f"(unsplit {hx(self.start)}-{hx(self.end)})"


class Anchor:
    __slots__ = ("obj", "region", "kinds", "why")

    def __init__(self, obj, region: int):
        self.obj, self.region = obj, region
        self.kinds: set = set()
        self.why: List[str] = []

UNUSED_RUN = 3     # see Model._unproven_heads(), d


class Model:
    def __init__(self, dol_path=DOL_PATH, symbols=SYMBOLS, splits=SPLITS, asm_dir=ASM_DIR, head_guard=True, head_cap=None,
                 starts=()):
        self.exact_starts = set(starts)
        self.dol = Dol(dol_path)
        self.st = SymbolTable(symbols)
        self.splits_path = Path(splits)
        self.sym_addr = {s.name: s.addr for s in self.st.symbols}
        self.objs = sorted((s for s in self.st.symbols if s.section in DATA_SECTIONS and s.type == "object"),
                           key=lambda s: s.addr)
        self.obj_addrs = [s.addr for s in self.objs]
        self.obj_index = {s.addr: i for i, s in enumerate(self.objs)}
        self.sec_range: Dict[str, Tuple[int, int]] = {}
        for s in self.objs:
            lo, hi = self.sec_range.get(s.section, (s.addr, s.addr))
            self.sec_range[s.section] = (min(lo, s.addr), max(hi, s.addr + max(s.size, 1)))
        by_addr = {}
        for f in iter_functions(asm_dir):
            if f.insns:
                by_addr.setdefault(f.addr, f)  # files left over from an earlier split repeat functions
        self.funcs = sorted(by_addr.values(), key=lambda f: f.addr)
        self.func_addrs = [f.addr for f in self.funcs]
        self.func_by_name = {f.name: f for f in self.funcs}
        self.func_by_addr = {f.addr: f for f in self.funcs}
        self.asm_dir = asm_dir
        self.switch_tables = switch_tables(self.st, self.dol)
        self.units = self._read_units()
        self.regions = self._regions()
        self.adopted: Dict[int, int] = {}       # see adopt()
        self.region_starts = [r.start for r in self.regions]
        self.access = {f.addr: scan_function(f, self.sym_addr) for f in self.funcs}
        self.sinits = self._sinits()
        self._function_refs()
        self.notes: List[str] = []
        self.multi: Dict[int, set] = {}
        self.head_cap = head_cap
        self.headers = TH.Headers(self)
        self.unproven: Dict[int, int] = self._unproven_heads() if head_guard else {}
        self.raw = self._collect()

    # -- layout ---------------------------------------------------------
    def _read_units(self) -> List[dict]:
        units, cur = [], None
        for line in self.splits_path.read_text().splitlines():
            if not line.strip():
                continue
            if not line[0].isspace():
                name = line.strip().split(":")[0]
                cur = dict(name=name, secs={})
                if name != "Sections":
                    units.append(cur)
                continue
            m = re.match(r"\s+(\S+)\s+start:0x([0-9A-Fa-f]+) end:0x([0-9A-Fa-f]+)", line)
            if m and cur is not None and cur["name"] != "Sections":
                cur["secs"].setdefault(m.group(1), []).append((int(m.group(2), 16), int(m.group(3), 16)))
        return sorted((u for u in units if ".text" in u["secs"]), key=lambda u: u["secs"][".text"][0][0])

    def _regions(self) -> List[Region]:
        out: List[Region] = []
        pos = TEXT_START  # functions in .init belong to no region
        text_end = self.funcs[-1].addr + self.funcs[-1].size
        for u in self.units:
            s, e = u["secs"][".text"][0]
            if s < pos:
                continue  # .init etc.
            if s > pos:
                out.append(Region(len(out), None, pos, s))
            out.append(Region(len(out), u["name"], s, e))
            pos = e
        if pos < text_end:
            out.append(Region(len(out), None, pos, text_end))
        return out

    def region_of(self, faddr: int) -> Optional[int]:
        if faddr in self.adopted:
            return self.adopted[faddr]
        i = bisect.bisect_right(self.region_starts, faddr) - 1
        if i >= 0 and self.regions[i].start <= faddr < self.regions[i].end:
            return i
        return None

    def obj_at(self, addr: int):
        """Symbol containing addr (padding after a symbol counts as part of it)."""
        i = bisect.bisect_right(self.obj_addrs, addr) - 1
        if i < 0:
            return None
        o = self.objs[i]
        lo, hi = self.sec_range[o.section]
        return o if addr < hi else None

    def next_obj(self, o):
        i = self.obj_index[o.addr] + 1
        if i < len(self.objs) and self.objs[i].section == o.section:
            return self.objs[i]
        return None

    def obj_end(self, o) -> int:
        """Address where the next symbol of the section starts (or the section ends)."""
        n = self.next_obj(o)
        return n.addr if n is not None else self.sec_range[o.section][1]

    def _sinits(self) -> set:
        out = set()
        fa = set(self.func_addrs)
        first = next(x.addr for x in self.st.symbols if x.name == "_ctors")
        for a in range(first, next(x.addr for x in self.st.symbols if x.name == "_dtors"), 4):
            v = self.dol.u32(a)
            if v and v in fa:
                f = self.funcs[bisect.bisect_left(self.func_addrs, v)]
                if f.name != "__init_cpp_exceptions":
                    out.add(v)
        return out

    def padded_array(self, o, n: int) -> bool:
        """A string followed by more zero bytes than 4-byte alignment needs is a char array."""
        nxt = self.obj_end(o)
        pad_end = (o.addr + n + 3) & ~3
        if nxt <= pad_end:
            return False
        tail = self.dol.read(o.addr + n, min(nxt, o.addr + 0x100) - o.addr - n) or b""
        k = pad_end - o.addr - n + 1
        return tail[:k] == bytes(len(tail[:k]))

    def _function_refs(self):
        """func_refs: function -> functions whose code names it (calls, addresses).
        in_tables: functions whose address lies in .data, .rodata or .sdata."""
        self.func_refs: Dict[int, set] = defaultdict(set)
        for f in self.funcs:
            for ins in f.insns:
                for op in ins.ops:
                    m = SYM_RE.match(op)
                    g = self.func_by_name.get((m.group("sym") if m else op).strip('"'))
                    if g is not None and g is not f:
                        self.func_refs[g.addr].add(f.addr)
        self.in_tables = set()
        for o in self.objs:
            if o.section in (".data", ".rodata", ".sdata") and "data:string" not in o.attrs:
                for a in range((o.addr + 3) & ~3, o.addr + o.size - 3, 4):
                    v = self.dol.u32(a)
                    if v in self.func_by_addr:
                        self.in_tables.add(v)

    # -- which functions surely belong to their region --------------------
    def is_literal(self, o) -> bool:
        """Objects the compiler pools per unit: .sdata2 constants, jump tables, string literals."""
        if o.section == ".sdata2" or o.addr in self.switch_tables:
            return True
        if "data:string" in o.attrs and o.section in OUT_SECTIONS:
            s = self.dol.cstring(o.addr)
            return s is not None and not self.padded_array(o, len(s) + 1)
        return False

    def _after_last_candidate(self) -> Dict[int, int]:
        """region -> address from which its code surely lies after the region's start."""
        out: Dict[int, int] = {}
        for i, r in enumerate(self.regions[1:], 1):
            if (r.name or "").startswith("auto/core_") and not self.regions[i - 1].applied:
                out[i] = r.start
            elif r.applied and r.start in self.exact_starts:
                out[i] = r.start
        if self.asm_dir != ASM_DIR:
            return out                      # tu_boundaries.py holds the addresses of this build only
        import tu_boundaries as TB          # here, because tu_boundaries.py does not need this module
        from xrefs import XRefs
        an = TB.Analysis(TB.Program(self.dol, self.st, XRefs(dict(zip(self.func_addrs, self.funcs)), self.sym_addr)), TB.TEXT_START, TB.TEXT_END)
        addrs = an.prog.addrs
        starts = {r.start: i for i, r in enumerate(self.regions) if r.applied}
        for k, b in an.boundaries.items():
            i = starts.get(addrs[k]) if k < len(addrs) else None
            if i is None or b["conf"] == "low" or not b["why"][0].startswith("dup ") \
                    or any("sinit" in w or "ctors" in w for w in b["why"]):
                continue
            last = b["cands"][-1]
            if last < len(addrs):
                out.setdefault(i, addrs[last])
        return out

    def _names(self, fa: int) -> set:
        """What a function calls or refers to."""
        if not hasattr(self, "_code_names"):
            self._code_names = {f.name: f.addr for f in self.funcs}
        out = {a.addr for a in self.access[fa] if a.addr is not None}
        return out | {self._code_names[n] for a in self.access[fa] if a.mode == "call"
                      for n in [(a.callee or "").strip('"')] if n in self._code_names}

    def _in_tables(self) -> set:
        """Functions that a pointer in the data sections leads to."""
        if not hasattr(self, "_tables"):
            code = {f.addr for f in self.funcs}
            self._tables = {w for sec in (".rodata", ".data", ".sdata") if sec in self.sec_range
                            for a in range(*self.sec_range[sec], 4) for w in [self.dol.u32(a)] if w in code}
        return self._tables

    def _unproven_heads(self) -> Dict[int, int]:
        """function address -> region, for functions at the start of a region that
        cannot be shown to belong to it.

        The compiler emits out-of-line copies of inline functions (typically
        destructors) after `__sinit`, and the .text boundaries were placed
        from literal sharing, so a region's first functions may really be the
        tail of the unit that ends the region before it. Such a tail is a
        prefix of the region, so everything after a proven function is proven.
        A function of region R (previous region A) is proven when

          a. it uses a float/double/string literal whose value the last unit
             of A also uses at a different address. One unit never holds two
             copies of a value, so the function is not in that unit. The same
             holds when it uses .data objects of another chunk than that unit
             (tools/tu_headers.py). "The
             last unit of A" is taken as A's `__sinit` and last function,
             every function after them, and (repeated) the functions from
             the earliest one that shares a pooled literal with those;
          b. it is R's `__sinit` or last function, or shares a pooled literal
             or pool base with a proven function, or uses a pooled literal at
             a higher address than one a proven function uses (the pools of
             the earlier unit lie below R's in every section);
          c. it lies after the last place where R's start can be: anything in
             a core that follows an undecided stretch, and, where the start
             comes from two copies of one constant and not from a `__sinit`,
             everything from the last candidate on; and all of a unit whose start
             tools/tu_walls.py proves exactly (option --starts);
          d. it or a function before it starts a run of three functions that A does not
             name and no table holds. What follows a `__sinit` is there because its file
             needs it (kind U of tools/tu_walls.py, which scores it)."""
        surely_after = self._after_last_candidate()
        keys: Dict[int, set] = {}
        vals: Dict[int, set] = {}
        fp_ok: Dict[int, bool] = {}
        mns: Dict[int, set] = defaultdict(set)
        for f in self.funcs:
            for a in self.access[f.addr]:
                if a.mode in ("load", "store"):
                    mns[a.addr].add(a.mn)
        for f in self.funcs:
            ks, vs = set(), set()
            for a in self.access[f.addr]:
                if a.mode == "call":
                    continue
                o = self.obj_at(a.addr)
                if o is None:
                    continue
                if self.is_literal(o):
                    ks.add((o.section, o.addr))
                    if "data:string" in o.attrs:
                        if o.section in (".data", ".rodata"):
                            vs.add((o.section, "s", self.dol.cstring(o.addr), o.addr))
                    elif o.section == ".sdata2" and o.size in (4, 8) and a.addr == o.addr:
                        ok = fp_ok.get(o.addr)
                        if ok is None:
                            ok = fp_ok[o.addr] = bool(mns[o.addr]) and all(FWIDTH.get(x) == o.size for x in mns[o.addr])
                        if ok:
                            vs.add((o.section, o.size, self.dol.read(o.addr, o.size), o.addr))
                ob = self.obj_at(a.base)
                if ob is not None and ob is not o and ob.section == o.section and o.section in POOL_SECTIONS:
                    ks.add((ob.section, ob.addr))
            keys[f.addr], vals[f.addr] = ks, vs
        self.pool_keys = keys
        out: Dict[int, int] = {}
        by_region: Dict[int, List[int]] = defaultdict(list)
        for f in self.funcs:
            r = self.region_of(f.addr)
            if r is not None:
                by_region[r].append(f.addr)
        self.head_proof: Dict[int, str] = {}
        for r, fl in sorted(by_region.items()):
            if r == 0:
                continue  # nothing precedes the first region
            # c. after the last possible start
            s = len(fl) - 1
            if r in surely_after:
                s = min(s, bisect.bisect_left(fl, surely_after[r]))
            # b. from the end of the region backwards
            if self.head_cap is not None:
                s = min(s, self.head_cap)
            for i, fa in enumerate(fl):
                if fa in self.sinits:
                    s = min(s, i)
            while s > 0:
                cert = set()
                for fa in fl[s:]:
                    cert |= keys[fa]
                lowest: Dict[str, int] = {}
                for sec, addr in cert:
                    lowest[sec] = min(lowest.get(sec, addr), addr)
                j = next((i for i in range(s) if any(k in cert or k[1] >= lowest.get(k[0], 1 << 40)
                                                      for k in keys[fl[i]])), None)
                if j is None:
                    break
                s = j
            # d. three functions in a row that the previous region has no use for
            pl = by_region.get(r - 1, [])
            if s > 0 and any(fa in self.sinits for fa in pl):
                needed = set().union(*(self._names(fa) for fa in pl))
                run = 0
                for i, fa in enumerate(fl):
                    run = 0 if fa in needed or fa in self._in_tables() else run + 1
                    needed |= self._names(fa)
                    if run == UNUSED_RUN:
                        s = min(s, i - UNUSED_RUN + 1)
                        break
            # a. duplicates against the last unit of the previous region
            pl = by_region.get(r - 1, [])
            if s > 0 and pl:
                lo = len(pl) - 1
                for i, fa in enumerate(pl):
                    if fa in self.sinits:
                        lo = min(lo, i)
                while lo > 0:
                    cert = set()
                    for fa in pl[lo:]:
                        cert |= keys[fa]
                    j = next((i for i in range(lo) if keys[pl[i]] & cert), None)
                    if j is None:
                        break
                    lo = j
                seen: Dict[tuple, set] = defaultdict(set)
                for fa in pl[lo:]:
                    for sec, kind, val, addr in vals[fa]:
                        seen[(sec, kind, val)].add(addr)
                chunks = {self.headers.chunk(k[1]) for fa in pl[lo:] for k in keys[fa] if k[0] == ".data"}
                for i in range(s):
                    mine = {self.headers.chunk(k[1]) for k in keys[fl[i]] if k[0] == ".data"}
                    if chunks and mine and not chunks & mine:
                        s = i
                        break
                    if any((sec, kind, val) in seen and addr not in seen[(sec, kind, val)]
                           for sec, kind, val, addr in vals[fl[i]]):
                        s = i
                        break
            for fa in fl[:s]:
                out[fa] = r
        return out

    def adopt(self, groups) -> int:
        """Functions of undecided stretches that share private data with the core next to
        them (tu_headers.Closure) are in the core's file: count them to the core."""
        for a in groups.members:
            rs = groups.regions(a)
            cores = [r for r in rs if self.regions[r].applied]
            if len(cores) == 1 and len(rs) > 1 and rs - set(cores) <= beside(self, cores[0]):
                for f in groups.members[a]:
                    r = self.region_of(f) if f in self.func_by_addr else None
                    if r is not None and r != cores[0]:
                        self.adopted[f] = cores[0]
                        self.unproven.pop(f, None)
        before = len(self.unproven)
        self.sure_before = {f.addr for f in self.funcs if f.addr not in self.unproven}
        self._refine_heads(groups)
        self.raw = self._collect()
        return len(self.adopted), before - len(self.unproven)

    def _refine_heads(self, groups):
        """More proof that the first functions of a region are not the tail of the unit
        before it (see _unproven_heads()), from the groups of tu_headers.Closure:

          d. a file has at least two functions before its `__sinit` (sinit_test()), so the
             two before the region's `__sinit` are the region's;
          e. the function is in one group with a proven function;
          f. its group and the group of the `__sinit` that ends the region before have
             .data in different chunks;
          g. it is 0x400 bytes long or more. Functions after a `__sinit` are copies of
             inline functions and thunks: the longest known one has 0x2C4 bytes.
        Not used: "a function that no table holds and no code of the region before refers to
        is no tail of it". tail_test() scores it (h) and finds counterexamples."""
        by_region: Dict[int, List[int]] = defaultdict(list)
        for f in self.funcs:
            r = self.region_of(f.addr)
            if r is not None:
                by_region[r].append(f.addr)

        def chunk(fa):
            ks = {self.headers.chunk(a) for a in groups.group(fa) if a in self.obj_index} - {None}
            return ks.pop() if len(ks) == 1 else None

        for r, fl in by_region.items():
            s = next((i for i, fa in enumerate(fl) if fa not in self.unproven), len(fl))
            if not s:
                continue
            i = next((i for i, fa in enumerate(fl) if fa in self.sinits), None)
            if i is not None and self.regions[r].applied:
                s = min(s, max(i - 2, 0) if i >= 2 else s)
            s = min([s] + [i for i, fa in enumerate(fl) if self.func_by_addr[fa].size >= BIG_FUNCTION])
            last = chunk(next((fa for fa in by_region.get(r - 1, []) if fa in self.sinits), 0))
            for i in range(s):
                c = chunk(fl[i])
                if last is not None and c is not None and c != last:
                    s = i
                    break
            while s:
                mine, lowest = set(), {}
                for fa in fl[s:]:
                    mine |= set(groups.group(fa))
                    for sec, addr in self.pool_keys[fa]:
                        lowest[sec] = min(lowest.get(sec, addr), addr)
                j = next((i for i in range(s) if fl[i] in mine or any(
                    a >= lowest.get(sec, 1 << 40) for sec, a in self.pool_keys[fl[i]])), None)
                if j is None:
                    break
                s = j
            for fa in fl[s:]:
                self.unproven.pop(fa, None)

    def tail_test(self) -> List[str]:
        """Rules d and g of _refine_heads(), and the rejected h, on units with a `__sinit`."""
        by_region: Dict[int, List[int]] = defaultdict(list)
        for f in self.funcs:
            r = self.region_of(f.addr)
            if r is not None and self.regions[r].applied:
                by_region[r].append(f.addr)
        before, size, used = Counter(), [], Counter()
        for r, fl in by_region.items():
            i = next((i for i, fa in enumerate(fl) if fa in self.sinits), None)
            if i is None:
                continue
            own = sum(1 for fa in fl[:i] if fa in self.sure_before)
            if own:
                before["at least two" if own >= 2 else "one, more unproven" if own < i else "ONE"] += 1
            for fa in fl[i + 1:]:
                size.append(self.func_by_addr[fa].size)
                if fa not in self.in_tables:
                    used["used by the unit" if r in {self.region_of(x) for x in self.func_refs[fa]} else "NOT USED"] += 1
        return [f"d. proven functions of a unit before its __sinit: {dict(before)}",
                f"g. functions after a __sinit: {len(size)}, longest {max(size):#x}, "
                f"at or above {BIG_FUNCTION:#x}: {sum(1 for x in size if x >= BIG_FUNCTION)}",
                f"h. (rejected, not used) of them in no table: {dict(used)}"]

    # -- anchors --------------------------------------------------------
    def _collect(self) -> Dict[Tuple[int, str], List[Tuple[int, str]]]:
        """(object address, kind) -> [(region, reason)]"""
        raw: Dict[Tuple[int, str], List[Tuple[int, str]]] = defaultdict(list)
        users: Dict[int, set] = defaultdict(set)         # object -> regions using it
        users_ns: Dict[int, set] = defaultdict(set)      # the same without static initialisers
        mns: Dict[int, set] = defaultdict(set)           # object -> (mnemonic, at symbol start)
        pool: Dict[int, list] = defaultdict(list)        # base object -> [(region, func, target, offset)]
        for f in self.funcs:
            r = self.region_of(f.addr)
            if r is None:
                continue
            q = "?" if f.addr in self.unproven else ""  # "?" kinds: claimed by an unproven head function
            accs = self.access[f.addr]
            for a in accs:
                if a.mode == "call":
                    continue
                o = self.obj_at(a.addr)
                if o is None:
                    continue
                users[o.addr].add((r, q))
                if f.addr not in self.sinits:
                    users_ns[o.addr].add((r, q))
                if a.mode != "addr":
                    mns[o.addr].add((a.mn, a.addr == o.addr, a.mode))
                # P: pooled addressing across symbols
                ob = self.obj_at(a.base)
                if ob is None or ob is o or ob.section != o.section or o.section not in POOL_SECTIONS:
                    continue
                if not (self.sec_range[o.section][0] <= a.addr < self.sec_range[o.section][1]):
                    continue
                if a.mode == "addr" and a.addr == self.obj_end(ob) and self.next_obj(ob) is o:
                    continue  # may be an end pointer (&array[N]) of the base object
                pool[ob.addr].append((r, f, o.addr, a.addr - ob.addr, q))
            self._guards(f, r, accs, raw, q)
            if f.addr in self.sinits:
                self._sinit(f, r, accs, raw)
        self.users = users
        self.users_no_sinit = users_ns
        self.pool_bases: Dict[int, dict] = {}
        self.shared_bases: Dict[int, dict] = {}
        for b, lst in pool.items():
            by_r: Dict[int, set] = defaultdict(set)
            for r, f, _, _, _ in lst:
                by_r[r].add(f.name)
            info = dict(regions={r: sorted(v) for r, v in by_r.items()}, targets=sorted({x[2] for x in lst}),
                        first_user=min(x[1].addr for x in lst), last_user=max(x[1].addr for x in lst),
                        proven=any(x[4] == "" for x in lst))
            if len(by_r) > 1:
                self.shared_bases[b] = info  # one object seen from two regions, or a wrong .text boundary
                continue
            self.pool_bases[b] = info
            bo = self.objs[self.obj_index[b]]
            for r, f, t, off, q in lst:
                why = f"{f.name}: {bo.name}+0x{off:X}"
                # pooled accesses made by a static initialiser count as kind I, so that
                # the self-test never scores P against I on the strength of one function
                kind = "I" if f.addr in self.sinits else "P" + q
                raw[(b, kind)].append((r, why))
                raw[(t, kind)].append((r, why))
        for oa, kind, r, why in TH.header_claims(self):
            raw[(oa, kind)].append((r, why))
        # S, F from the access table
        for oa, rs in users.items():
            o = self.objs[self.obj_index[oa]]
            if o.section not in OUT_SECTIONS:
                continue
            if len({r for r, _ in rs}) == 1 and oa not in self.switch_tables \
                    and not o.name.startswith("__vt__") \
                    and "data:string" not in o.attrs:
                # control only, never used for ranges: "only one region's code refers to this variable"
                raw[(oa, "U")].append((next(iter(rs))[0], "sole user"))
            if "data:string" in o.attrs and oa not in self.switch_tables:
                s = self.dol.cstring(o.addr)
                if s is not None and not self.padded_array(o, len(s) + 1):
                    for r, q in rs:
                        raw[(oa, "S" + q)].append((r, "string " + repr(s[:24])))
            if o.section == ".rodata" and o.size in (4, 8):
                m = mns.get(oa, set())
                if m and all(mn in FWIDTH and at0 and FWIDTH[mn] == o.size for mn, at0, _ in m):
                    for r, q in rs:
                        raw[(oa, "F" + q)].append((r, "fp constant"))
        # J: jump tables by the code their entries point into
        for o in self.objs:
            if o.addr not in self.switch_tables or o.section not in OUT_SECTIONS:
                continue
            rs = set()
            for a in range(o.addr, o.addr + o.size, 4):
                v = self.dol.u32(a)
                if v:
                    r = self.region_of_code(v)
                    if r is not None:
                        rs.add((r, "" if self.region_of_code(v, proven=True) is not None else "?"))
            for r, q in rs:
                raw[(o.addr, "J" + q)].append((r, "jump table"))
        return raw

    def region_of_code(self, addr: int, proven: bool = False) -> Optional[int]:
        """Region of the function holding addr; with proven=True, None for unproven head functions."""
        i = bisect.bisect_right(self.func_addrs, addr) - 1
        if i < 0:
            return None
        f = self.funcs[i]
        if addr >= f.addr + f.size or (proven and f.addr in self.unproven):
            return None
        return self.region_of(f.addr)

    def _guards(self, f, r: int, accs: List[Access], raw, q: str = ""):
        """lbz G; extsb.; bne L; <init>; li 1; stb G; L:  -> G, plus what <init> stores to."""
        ins = f.insns
        pc_index = {i.addr: k for k, i in enumerate(ins)}
        by_pc = defaultdict(list)
        for a in accs:
            by_pc[a.pc].append(a)
        for a in accs:
            if a.mn != "lbz" or a.addr != a.base:
                continue
            g = self.obj_at(a.addr)
            if g is None or g.section not in (".sbss", ".bss", ".sdata", ".data") or g.addr != a.addr:
                continue
            k = pc_index[a.pc]
            if k + 2 >= len(ins) or ins[k + 1].mn != "extsb." or ins[k + 2].mn != "bne":
                continue
            # find the closing `stb` to the same guard within a short window, no other branch out
            end = None
            for j in range(k + 3, min(k + 80, len(ins))):
                if ins[j].mn == "stb" and any(x.addr == g.addr for x in by_pc.get(ins[j].addr, ())):
                    if ins[j - 1].mn == "li" and ins[j - 1].ops[1:] == ["0x1"] or (
                            j >= 2 and ins[j - 2].mn == "li" and ins[j - 2].ops[1:] == ["0x1"]):
                        end = j
                    break
                if ins[j].mn in ("blr", "b"):
                    break
            if end is None:
                continue
            why = f"{f.name}: guard {g.name}"
            raw[(g.addr, "G" + q)].append((r, why))
            for j in range(k + 3, end):
                for x in by_pc.get(ins[j].addr, ()):
                    if x.mode == "store" and x.addr == x.base:
                        o = self.obj_at(x.addr)
                        if o is not None and o is not g:
                            raw[(o.addr, "G" + q)].append((r, why + " (stored to in the guarded block)"))
                    elif x.mode == "call" and "r3" in x.regs:
                        o = self.obj_at(x.regs["r3"][0])
                        if o is not None:
                            raw[(o.addr, "GA" + q)].append((r, why))

    def _sinit(self, f, r: int, accs: List[Access], raw):
        for a in accs:
            if a.mode == "store":
                o = self.obj_at(a.addr)
                if o is not None and o.section in OUT_SECTIONS and o.section != ".rodata":
                    raw[(o.addr, "I")].append((r, f"{f.name}: store"))
            elif a.mode == "call":
                if a.callee == "__register_global_object":
                    for reg in ("r3", "r5"):
                        if reg in a.regs:
                            o = self.obj_at(a.regs[reg][0])
                            if o is not None and o.section in OUT_SECTIONS:
                                raw[(o.addr, "I")].append((r, f"{f.name}: __register_global_object {reg}"))
                elif "r3" in a.regs:
                    o = self.obj_at(a.regs["r3"][0])
                    if o is not None and o.section in OUT_SECTIONS and o.section != ".rodata":
                        raw[(o.addr, "IA")].append((r, f"{f.name}: r3 at call to {a.callee}"))

    def anchors(self, kinds) -> Dict[int, Anchor]:
        """Merge the chosen kinds; objects claimed by two regions are set aside."""
        claims: Dict[int, Dict[int, List[Tuple[str, str]]]] = defaultdict(lambda: defaultdict(list))
        for (oa, kind), lst in self.raw.items():
            if kind in kinds:
                for r, why in lst:
                    claims[oa][r].append((kind, why))
        out: Dict[int, Anchor] = {}
        self.multi = {}
        self.tail_hits: Dict[int, dict] = {}
        for oa, by_r in claims.items():
            if len(by_r) > 1:
                sure = {r: v for r, v in by_r.items() if any(not k.endswith("?") for k, _ in v)}
                if len(sure) == 1:
                    # the other claimants are unproven head functions: they share this
                    # object with a proven function of another region, so they belong there
                    self.tail_hits[oa] = {r: sorted({w for _, w in v}) for r, v in by_r.items() if r not in sure}
                    by_r = sure
            if len(by_r) > 1:
                self.multi[oa] = {r: sorted({k for k, _ in v}) for r, v in by_r.items()}
                continue
            (r, lst), = by_r.items()
            a = Anchor(self.objs[self.obj_index[oa]], r)
            a.kinds = {k for k, _ in lst}
            a.why = sorted({w for _, w in lst})[:3]
            out[oa] = a
        return out


# -- order, spans, self-test -----------------------------------------------
def keep_ordered(seq: List[Tuple[int, int]]) -> Tuple[List[int], List[int]]:
    """seq: (address, region) sorted by address. Returns (kept, dropped) addresses:
    the longest subsequence whose regions never decrease."""
    tails: List[int] = []      # tails[k] = index in seq ending the best run of length k+1
    keys: List[int] = []
    prev = [-1] * len(seq)
    for i, (_, r) in enumerate(seq):
        k = bisect.bisect_right(keys, r)
        if k == len(keys):
            keys.append(r)
            tails.append(i)
        else:
            keys[k] = r
            tails[k] = i
        prev[i] = tails[k - 1] if k else -1
    keep = set()
    i = tails[-1] if tails else -1
    while i >= 0:
        keep.add(i)
        i = prev[i]
    return [a for i, (a, _) in enumerate(seq) if i in keep], [a for i, (a, _) in enumerate(seq) if i not in keep]


class Layout:
    """Anchors of one run: order check and the span of each region in each section."""

    def __init__(self, model: Model, anchors: Dict[int, Anchor]):
        self.m = model
        self.anchors = dict(anchors)
        self.dropped: List[Anchor] = []
        self.by_sec: Dict[str, List[Anchor]] = {}
        for sec in OUT_SECTIONS:
            seq = sorted((a.obj.addr, a.region) for a in self.anchors.values() if a.obj.section == sec)
            keep, drop = keep_ordered(seq)
            for oa in drop:
                self.dropped.append(self.anchors.pop(oa))
            self.by_sec[sec] = [self.anchors[oa] for oa in keep]
        self.spans: Dict[Tuple[int, str], Tuple[int, int]] = {}   # (region, section) -> (first obj addr, last obj addr)
        for sec, lst in self.by_sec.items():
            for a in lst:
                lo, hi = self.spans.get((a.region, sec), (a.obj.addr, a.obj.addr))
                self.spans[(a.region, sec)] = (min(lo, a.obj.addr), max(hi, a.obj.addr))
        self.span_list: Dict[str, List[Tuple[int, int, int]]] = {
            sec: sorted((lo, hi, r) for (r, s), (lo, hi) in self.spans.items() if s == sec) for sec in OUT_SECTIONS}

    def locate(self, sec: str, addr: int):
        """('in', region) if addr is inside a span, else ('gap', region below or None, region above or None)."""
        lst = self.span_list[sec]
        i = bisect.bisect_right([lo for lo, _, _ in lst], addr) - 1
        if i >= 0 and lst[i][0] <= addr <= lst[i][1]:
            return ("in", lst[i][2])
        below = lst[i][2] if i >= 0 else None
        above = lst[i + 1][2] if i + 1 < len(lst) else None
        return ("gap", below, above)


def selftest(model: Model, kinds=DEFAULT_KINDS, extra=()) -> List[str]:
    """Hide one anchor kind at a time and score it against the others."""
    out = []
    head = f"{'hidden':7}{'section':9}{'objects':>8}{'also':>6}{'own':>6}{'edge':>6}{'between':>8}{'MISS-in':>8}{'MISS-ord':>9}"
    out.append(head)
    tot = Counter()
    for k in tuple(kinds) + tuple(extra):
        others = tuple(x for x in kinds if x != k)
        lay = Layout(model, model.anchors(others))
        claims: Dict[int, set] = defaultdict(set)
        for (oa, kind), lst in model.raw.items():
            if kind == k:
                claims[oa] |= {r for r, _ in lst}
        rows: Dict[str, Counter] = defaultdict(Counter)
        for oa, rs in claims.items():
            o = model.objs[model.obj_index[oa]]
            c = rows[o.section]
            c["objects"] += 1
            if len(rs) > 1:
                c["MISS-in"] += 1
                continue
            r = next(iter(rs))
            if oa in lay.anchors:
                c["also"] += 1
                if lay.anchors[oa].region != r:
                    c["MISS-in"] += 1
                continue
            if oa in model.multi or any(d.obj.addr == oa for d in lay.dropped):
                c["MISS-ord"] += 1
                continue
            loc = lay.locate(o.section, oa)
            if loc[0] == "in":
                c["own" if loc[1] == r else "MISS-in"] += 1
            else:
                _, below, above = loc
                if (below is not None and below > r) or (above is not None and above < r):
                    c["MISS-ord"] += 1
                elif below == r or above == r:
                    c["edge"] += 1
                else:
                    c["between"] += 1
        for sec in OUT_SECTIONS:
            c = rows.get(sec)
            if not c:
                continue
            if k in kinds:
                tot.update(c)
            out.append(f"{k + ('*' if k not in kinds else ''):7}{sec:9}{c['objects']:>8}{c['also']:>6}{c['own']:>6}{c['edge']:>6}{c['between']:>8}"
                       f"{c['MISS-in']:>8}{c['MISS-ord']:>9}")
    if extra:
        out.append("(* control, not used for ranges and not in the total)")
    out.append(f"{'total':16}{tot['objects']:>8}{tot['also']:>6}{tot['own']:>6}{tot['edge']:>6}{tot['between']:>8}"
               f"{tot['MISS-in']:>8}{tot['MISS-ord']:>9}")
    return out


# -- same-unit links between data objects -----------------------------------
class Links:
    """Pointers stored in data that can only target an object of the same unit.

    T  a pointer to the start of a string literal (the literal is emitted by
       the unit that holds the pointer)
    K  the RTTI structure: vtable -> RTTI record -> base-class list ->
       the unit's own copies of the base classes' RTTI records
    """

    def __init__(self, model: Model):
        self.m = m = model
        self.parent: Dict[int, int] = {}
        self.pairs: List[Tuple[int, int, str]] = []
        lo, hi = m.sec_range[".rodata"][0], m.sec_range[".sdata2"][1]
        self.lo, self.hi = lo, hi
        self.vtables: List[int] = []
        self.records: set = set()
        # T links
        for o in m.objs:
            if o.section not in (".data", ".sdata", ".rodata") or "noreloc" in o.attrs:
                continue
            if o.addr in m.switch_tables or "data:string" in o.attrs:
                continue
            for a in range((o.addr + 3) & ~3, o.addr + o.size - 3, 4):
                t = self.string_at(m.dol.u32(a))
                if t is not None and t is not o:
                    self.pairs.append((o.addr, t.addr, "T"))
        # K links, walked from every vtable
        for o in m.objs:
            if o.section != ".data" or o.size < 12:
                continue
            rec = self.record_at(m.dol.u32(o.addr))
            first = m.dol.u32(o.addr + 8)
            if rec is None or m.dol.u32(o.addr + 4) != 0 or not first or not m.dol.is_text(first):
                continue
            self.vtables.append(o.addr)
            self.pairs.append((o.addr, rec.addr, "K"))
            self._walk(rec, 0)
        # RTTI records with a base list but no surviving vtable (the vtable was stripped)
        for o in m.objs:
            if o.section == ".sdata" and o.size == 8 and o.addr not in self.records and m.dol.u32(o.addr + 4):
                rec = self.record_at(o.addr)
                if rec is not None:
                    self._walk(rec, 0)
        for a, b, _ in self.pairs:
            self._union(a, b)

    def add(self, pairs: List[Tuple[int, int, str]]):
        self.pairs += pairs
        for a, b, _ in pairs:
            self._union(a, b)

    def string_at(self, v: Optional[int]):
        m = self.m
        if not v or not (self.lo <= v < self.hi):
            return None
        i = m.obj_index.get(v)
        if i is None:
            return None
        t = m.objs[i]
        if t.section not in OUT_SECTIONS or "data:string" not in t.attrs:
            return None
        s = m.dol.cstring(t.addr)
        if s is None or m.padded_array(t, len(s) + 1):
            return None
        return t

    def record_at(self, v: Optional[int]):
        """An RTTI record: { pointer to a class-name string, 0 or pointer to a base list }."""
        m = self.m
        if not v or not (self.lo <= v < self.hi):
            return None
        i = m.obj_index.get(v)
        if i is None:
            return None
        t = m.objs[i]
        if t.section not in (".sdata", ".data") or t.size < 8:
            return None
        if self.string_at(m.dol.u32(t.addr)) is None:
            return None
        bl = m.dol.u32(t.addr + 4)
        if bl and m.obj_index.get(bl) is None:
            return None
        return t

    def _walk(self, rec, depth: int):
        m = self.m
        if rec.addr in self.records or depth > 8:
            return
        self.records.add(rec.addr)
        name = self.string_at(m.dol.u32(rec.addr))
        self.pairs.append((rec.addr, name.addr, "K"))
        bl = m.dol.u32(rec.addr + 4)
        if not bl:
            return
        lst = m.objs[m.obj_index[bl]]
        if lst.section not in (".data", ".sdata"):
            return
        entries = []
        for a in range(lst.addr, lst.addr + lst.size - 7, 8):
            p = m.dol.u32(a)
            if not p:
                break
            r = self.record_at(p)
            if r is None:
                return  # not a base list after all
            entries.append(r)
        self.pairs.append((rec.addr, lst.addr, "K"))
        for r in entries:
            self.pairs.append((lst.addr, r.addr, "K"))
            self._walk(r, depth + 1)

    def _find(self, a: int) -> int:
        p = self.parent.setdefault(a, a)
        while p != self.parent[p]:
            self.parent[p] = self.parent[self.parent[p]]
            p = self.parent[p]
        self.parent[a] = p
        return p

    def _union(self, a: int, b: int):
        ra, rb = self._find(a), self._find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)

    def groups(self) -> Dict[int, List[int]]:
        g: Dict[int, List[int]] = defaultdict(list)
        for a in list(self.parent):
            g[self._find(a)].append(a)
        return g


def solve(model: Model, kinds=DEFAULT_KINDS, links: Optional[Links] = None, hide_section: Optional[str] = None):
    """Anchors of the chosen kinds, then spread through link groups until nothing changes.

    hide_section: drop the code-derived anchors of that section first (self-test).
    Returns (layout, link conflicts)."""
    anchors = model.anchors(kinds)
    if hide_section:
        anchors = {a: x for a, x in anchors.items() if x.obj.section != hide_section}
    lay = Layout(model, anchors)
    conflicts: Dict[int, dict] = {}
    if links is None:
        return lay, conflicts
    groups = links.groups()
    while True:
        new: Dict[int, Anchor] = {}
        for root, mem in groups.items():
            if root in conflicts:
                continue
            rs: Dict[int, int] = {}
            for a in mem:
                x = lay.anchors.get(a)
                if x is not None:
                    rs.setdefault(x.region, a)
                    continue
                o = model.objs[model.obj_index[a]]
                loc = lay.locate(o.section, a)
                if loc[0] == "in":
                    rs.setdefault(loc[1], a)
            if len(rs) > 1:
                conflicts[root] = rs
                continue
            if len(rs) == 1:
                (r, via), = rs.items()
                for a in mem:
                    if a not in lay.anchors:
                        x = Anchor(model.objs[model.obj_index[a]], r)
                        x.kinds = {"L"}
                        x.why = [f"linked (RTTI/string pointer) with {model.objs[model.obj_index[via]].name}"]
                        new[a] = x
        if not new:
            break
        merged = dict(lay.anchors)
        merged.update(new)
        dropped = lay.dropped
        lay = Layout(model, merged)
        lay.dropped = dropped + lay.dropped
    return lay, conflicts


def add_vtable_rule(model: Model, links: Links) -> Dict[str, int]:
    """Kind V: tie a vtable to a region from the compiler's emission rule.

    A vtable is emitted by the unit that defines the class's first non-inline
    virtual function, or, when every virtual function is inline, by each unit
    that refers to the vtable (the linker keeps the first). The rule claims a
    vtable for region R when (1) every function that appears in this vtable
    and in no other is in R, (2) there is at least one, (3) every code
    reference to the vtable is in R and there is at least one, and (4) none
    of those functions is an unproven head function. The RTTI records then
    follow through the K links."""
    m = model
    vfun: Dict[int, List[int]] = {}
    owners: Dict[int, set] = defaultdict(set)
    for v in links.vtables:
        o = m.objs[m.obj_index[v]]
        fs = []
        for a in range(o.addr + 8, o.addr + o.size - 3, 4):
            w = m.dol.u32(a)
            if w and m.dol.is_text(w):
                fs.append(w)
                owners[w].add(v)
        vfun[v] = fs
    refs: Dict[int, set] = defaultdict(set)
    for f in m.funcs:
        r = m.region_of(f.addr)
        if r is None:
            continue
        for a in m.access[f.addr]:
            if a.mode != "call":
                o = m.obj_at(a.addr)
                if o is not None and o.addr in vfun:
                    refs[o.addr].add(r if f.addr not in m.unproven else None)
    stats = Counter()
    m.vtable_rule: Dict[int, Optional[int]] = {}
    for v in links.vtables:
        own = {m.region_of_code(w, proven=True) for w in vfun[v] if len(owners[w]) == 1}
        rc = refs.get(v, set())
        if len(own) == 1 and own == rc and None not in own:
            r = next(iter(own))
            m.raw[(v, "V")].append((r, "vtable: own functions and every reference in this unit"))
            m.vtable_rule[v] = r
            stats["claimed"] += 1
        else:
            m.vtable_rule[v] = None
            stats["no claim"] += 1
    return dict(stats)


def sole_user(model: Model, oa: int, skip_sinits: bool = False) -> Optional[int]:
    """The one region whose proven functions use the object, or None."""
    rs = model.users_no_sinit.get(oa, set()) if skip_sinits else model.users.get(oa, set())
    if len({r for r, _ in rs}) != 1 or any(q for _, q in rs):
        return None
    return next(iter(rs))[0]


def in_window(lay: Layout, oa: int, sec: str, region: int) -> bool:
    """True if link order allows the object to belong to the region, judged by
    the nearest anchors of *other* regions on each side."""
    lst = lay.by_sec[sec]
    i = bisect.bisect_left([a.obj.addr for a in lst], oa)
    below = next((a.region for a in reversed(lst[:i]) if a.region != region), None)
    above = next((a.region for a in lst[i:] if a.obj.addr != oa and a.region != region), None)
    return (below is None or below < region) and (above is None or above > region)


def other_chunk(model: Model, lay: Layout, oa: int, region: int) -> bool:
    """True when the region has .data of its own, but none in the chunk (tu_headers.py) that
    holds the object: then the object is in another file, whoever uses it."""
    if not hasattr(lay, "chunks"):
        lay.chunks = defaultdict(set)
        for a in lay.by_sec[".data"]:
            lay.chunks[a.region].add(model.headers.chunk(a.obj.addr))
    return bool(lay.chunks[region]) and model.headers.chunk(oa) not in lay.chunks[region]


def beside(model: Model, core: int) -> set:
    """The undecided stretches of code next to a core (see tools/tu_cores.py).
    Their functions belong to the core's file, to the next one, or to a file between."""
    rs = model.regions
    if not (rs[core].name or "").startswith("auto/core_"):
        return set()
    return {i for i in (core - 1, core + 1) if 0 <= i < len(rs) and not rs[i].applied}


def near_user(model: Model, oa: int, skip_sinits: bool = False) -> Optional[int]:
    """The core whose proven functions use the object, when all other users sit in the
    undecided stretches next to it."""
    us = model.users_no_sinit.get(oa, set()) if skip_sinits else model.users.get(oa, set())
    applied = {(r, q) for r, q in us if model.regions[r].applied}
    if len(applied) != 1:
        return None
    (r, q), = applied
    others = {x for x, _ in us} - {r}
    return r if not q and others and others <= beside(model, r) else None


def near_window(model: Model, lay: Layout, oa: int, sec: str, region: int) -> bool:
    """in_window(), not counting anchors that belong to the stretches next to the core."""
    skip = beside(model, region) | {region}
    lst = lay.by_sec[sec]
    i = bisect.bisect_left([a.obj.addr for a in lst], oa)
    below = next((a.region for a in reversed(lst[:i]) if a.region not in skip), None)
    above = next((a.region for a in lst[i:] if a.obj.addr != oa and a.region not in skip), None)
    return (below is None or below < region) and (above is None or above > region)


def window_conflicts(model: Model, lay: Layout, oa: int, sec: str, region: int) -> List[int]:
    """Objects placed by kind W alone that are the only reason why near_window() fails."""
    skip = beside(model, region) | {region}
    lst = lay.by_sec[sec]
    i = bisect.bisect_left([a.obj.addr for a in lst], oa)
    out = []
    for side, wrong in ((reversed(lst[:i]), lambda x: x > region), (lst[i:], lambda x: x < region)):
        for a in side:
            if a.obj.addr == oa or a.region in skip:
                continue
            if not wrong(a.region):
                break
            if a.kinds - {"W"}:
                return []
            out.append(a.obj.addr)
    return out


def near_test(model: Model, links: Links) -> List[str]:
    """Kind N scored on objects whose owner other evidence gives."""
    lay, _ = solve(model, BASE_KINDS, links)
    vt = set(links.vtables)
    c, bad = Counter(), []
    for a in lay.anchors.values():
        o = a.obj
        if o.addr in vt or "data:string" in o.attrs or o.addr in model.switch_tables:
            continue
        r = near_user(model, o.addr)
        if r is None:
            continue
        if not near_window(model, lay, o.addr, o.section, r):
            c["refused"] += 1
        elif a.region == r:
            c["right"] += 1
        elif a.region in beside(model, r):
            c["stretch"] += 1
        else:
            c["WRONG"] += 1
            bad.append(f"  wrong: {o.section} {hx(o.addr)} {o.name}: {model.regions[r].label()}, "
                       f"known {model.regions[a.region].label()}")
    return [f"right {c['right']}, WRONG {c['WRONG']}, owned by a function in the stretch itself (either is possible) "
            f"{c['stretch']}, refused {c['refused']}"] + bad


def pool_groups(model: Model) -> List[Tuple[int, List[int]]]:
    """(region, objects from the pool base to its farthest target) for bases used from one
    undecided stretch. The compiler knows the distance, so all of it is one file's."""
    out = []
    for b, info in model.pool_bases.items():
        (r,) = info["regions"]
        if model.regions[r].applied:
            continue
        lo, hi = min([b] + info["targets"]), max([b] + info["targets"])
        i, j = model.obj_index[lo], model.obj_index[hi]
        out.append((r, [o.addr for o in model.objs[i:j + 1]]))
    return out


def add_near_rule(model: Model, links: Links) -> Dict[str, int]:
    """Kind N: near_user() inside near_window(), then whole pool groups that hold such an
    object. Claims out of order with each other are dropped, as for kind W."""
    lay, _ = solve(model, HIGH_KINDS, links)
    stats = Counter()
    vt = set(links.vtables)
    against: List[int] = []
    claims: Dict[str, List[Tuple[int, int]]] = defaultdict(list)
    for o in model.objs:
        if o.section not in OUT_SECTIONS or o.addr in lay.anchors or o.addr in vt or o.addr in model.multi \
                or "data:string" in o.attrs or o.addr in model.switch_tables or o.name.startswith("gap_"):
            continue
        r = near_user(model, o.addr)
        if r is None:
            continue
        if o.section == ".data" and other_chunk(model, lay, o.addr, r):
            stats["in another chunk than the unit's own data"] += 1
        elif near_window(model, lay, o.addr, o.section, r):
            claims[o.section].append((o.addr, r))
        else:
            stats["outside the window"] += 1
            against += window_conflicts(model, lay, o.addr, o.section, r)
    # A claim of kind W and one of kind N exclude each other: neither is sure.
    for oa in set(against):
        model.raw.pop((oa, "W"), None)
        stats["window claims dropped, they exclude a claim of this kind"] += 1
    good: Dict[int, int] = {}
    for sec, lst in claims.items():
        for i, (oa, r) in enumerate(lst):
            if any(x > r for _, x in lst[:i]) or any(x < r for _, x in lst[i + 1:]):
                stats["contradicted by another claim"] += 1
                continue
            good[oa] = r
    for s, mem in pool_groups(model):
        owners = {good[a] for a in mem if a in good}
        owners |= {lay.anchors[a].region for a in mem if a in lay.anchors and lay.anchors[a].region != s}
        if len(owners) != 1:
            stats["pool groups without one owner"] += 1
            continue
        (r,) = owners
        if s not in beside(model, r):
            stats["pool groups away from their owner"] += 1
            continue
        stats["pool groups"] += 1
        for a in mem:
            good[a] = r
            for kind in MEDIUM_KINDS:       # the stretch's own claim gives way to the core's
                model.raw[(a, kind)] = [x for x in model.raw.get((a, kind), []) if x[0] != s]
                if not model.raw[(a, kind)]:
                    del model.raw[(a, kind)]
    for oa, r in good.items():
        model.raw[(oa, "N")].append((r, "used by this core and the undecided code next to it only"))
        stats["claimed"] += 1
    return dict(stats)


def add_window_rule(model: Model, links: Links) -> Dict[str, int]:
    """Kind W. A variable can be used by one unit only and still be defined in
    another, so being the sole user proves nothing alone (control U). But the
    defining unit must also fit the link order, and in window_test() no object
    passed both conditions and turned out to belong elsewhere."""
    lay, _ = solve(model, BASE_KINDS, links)
    stats = Counter()
    claims: Dict[str, List[Tuple[int, int]]] = defaultdict(list)
    vt = set(links.vtables)
    for o in model.objs:
        if o.section not in OUT_SECTIONS or o.addr in lay.anchors or o.addr in vt or o.addr in model.multi \
                or "data:string" in o.attrs or o.addr in model.switch_tables or o.name.startswith("gap_"):
            continue
        r = sole_user(model, o.addr)
        if r is None:
            continue
        if o.section == ".data" and other_chunk(model, lay, o.addr, r):
            stats["in another chunk than the unit's own data"] += 1
        elif in_window(lay, o.addr, o.section, r):
            claims[o.section].append((o.addr, r))
        else:
            stats["outside the window"] += 1
    # Two claims out of order with each other: at least one is wrong, and nothing
    # says which, so both go.
    for sec, lst in claims.items():
        for i, (oa, r) in enumerate(lst):
            if any(x > r for _, x in lst[:i]) or any(x < r for _, x in lst[i + 1:]):
                stats["contradicted by another claim"] += 1
                continue
            model.raw[(oa, "W")].append((r, "sole user, inside the link-order window"))
            stats["claimed"] += 1
    return dict(stats)


def window_test(model: Model, links: Links) -> List[str]:
    """Score the window rule on objects whose unit is known without it: those
    placed only by a static initialiser (I) or a link (L). Uses by static
    initialisers are ignored, so the rule cannot see the evidence it is
    scored against."""
    lay, _ = solve(model, BASE_KINDS, links)
    vt = set(links.vtables)
    rows: Dict[str, Counter] = defaultdict(Counter)
    out = [f"{'section':9}{'right':>7}{'WRONG':>7}{'refused, sole user is right':>29}{'refused, sole user is wrong':>29}"]
    bad = []
    for a in lay.anchors.values():
        o = a.obj
        if a.kinds - {"I", "L"} or o.addr in vt or "data:string" in o.attrs:
            continue
        r = sole_user(model, o.addr, skip_sinits=True)
        if r is None:
            continue
        ok, inside = r == a.region, in_window(lay, o.addr, o.section, r)
        rows[o.section][(ok, inside)] += 1
        if inside and not ok:
            bad.append(f"  wrong: {o.section} {hx(o.addr)} {o.name}: {model.regions[r].label()}, "
                       f"known {model.regions[a.region].label()}")
    for sec in OUT_SECTIONS:
        c = rows.get(sec)
        if c:
            out.append(f"{sec:9}{c[(True, True)]:>7}{c[(False, True)]:>7}{c[(True, False)]:>29}{c[(False, False)]:>29}")
    return out + bad


# -- ranges -------------------------------------------------------------------
class Range:
    __slots__ = ("region", "section", "start", "end", "kinds", "n_anchors", "start_pin", "end_pin", "evidence",
                 "align")

    def __init__(self, region, section, start, end):
        self.region, self.section, self.start, self.end = region, section, start, end
        self.kinds = Counter()
        self.n_anchors = 0
        self.start_pin = self.end_pin = "-"
        self.evidence = ""
        self.align = None


def build_ranges(model: Model, lay: Layout) -> List[Range]:
    """One range per region and section: first anchor to the end of the last anchor."""
    out: List[Range] = []
    for sec in OUT_SECTIONS:
        lst = lay.by_sec[sec]
        spans = lay.span_list[sec]
        for i, (lo, hi, r) in enumerate(spans):
            end = model.obj_end(model.objs[model.obj_index[hi]])
            rg = Range(r, sec, lo, end)
            mine = [a for a in lst if a.region == r]
            rg.n_anchors = len(mine)
            for a in mine:
                for k in a.kinds:
                    rg.kinds[k] += 1
            first = model.objs[model.obj_index[lo]]
            if i > 0:
                prev_end = model.obj_end(model.objs[model.obj_index[spans[i - 1][1]]])
                if prev_end == lo:
                    rg.start_pin = "adjacent"
            if rg.start_pin == "-" and lo in model.pool_bases and model.pool_bases[lo]["proven"]:
                rg.start_pin = "pool-base"
            if i + 1 < len(spans) and spans[i + 1][0] == end:
                rg.end_pin = "adjacent"
            w = lay.anchors[lo].why
            rg.evidence = f"first: {first.name} ({'/'.join(sorted(lay.anchors[lo].kinds))}: {w[0] if w else ''}); " \
                          f"last: {model.objs[model.obj_index[hi]].name} ({'/'.join(sorted(lay.anchors[hi].kinds))})"
            out.append(rg)
    return out


class Evidence:
    """Everything main() needs from the rules, gathered once by gather()."""


def gather(model: Model, other_name: Optional[str] = None, tests: bool = False) -> Evidence:
    """Run the rules in order; their claims go to model.raw."""
    ev = Evidence()
    ev.links = links = Links(model)
    src = "GLME01" if other_name == "GLMJ01" else "GLMJ01"
    other = TH.Other(src, other_name) if other_name else None
    ev.stats, ev.tests, ev.near = {}, [], []
    if tests:
        lay, _ = solve(model, BASE_KINDS, links)
        ev.tests += ["-- alignment (kind A), on objects placed by kinds S J F P G I H and T K links --"]
        ev.tests += TH.glue_test(model, lay)
        ev.tests += ["", "-- header copies --"] + TH.header_test(model, lay)
        ev.tests += ["", "-- groups of same-file things without kinds A and R --"]
        ev.tests += TH.closure_test(model, TH.Closure(model, links))
    pairs = TH.glue_pairs(model, other)
    links.add(pairs)
    table = TH.table_pairs(model, links)
    if tests:
        ev.tests += ["", "-- pointer tables (kind R), on groups built without it --"]
        ev.tests += TH.table_test(model, links, TH.Closure(model, links))
    links.add(table)
    ev.groups = TH.Closure(model, links)
    adopted, proven = model.adopt(ev.groups)
    ev.stats["links"] = f"alignment {len(pairs)}, pointer tables {len(table)}"
    ev.stats["functions"] = f"{adopted} of undecided stretches counted to a core, {proven} head functions proven, " \
                            f"{len(model.unproven)} still unproven"
    if tests:
        ev.tests += ["", "-- the same groups with kinds A and R --"] + TH.closure_test(model, ev.groups)
        ev.tests += ["", "-- what comes after a __sinit --"] + model.tail_test()
    ev.stats["header rule"] = TH.add_header_rule(model, solve(model, BASE_KINDS, links)[0])
    ev.stats["window rule"] = add_window_rule(model, links)
    if tests:
        ev.near = near_test(model, links)
    ev.stats["near rule"] = add_near_rule(model, links)
    ev.stats["class rule"] = TH.add_class_rule(model, links, solve(model, HIGH_KINDS, links)[0])
    ev.stats["header rule, again"] = TH.add_header_rule(model, solve(model, HIGH_KINDS, links)[0])
    lay = solve(model, HIGH_KINDS, links)[0]
    ev.stats["claims dropped, another chunk than the unit's own data"] = TH.drop_other_chunks(model, lay)
    if tests:
        ev.tests += ["", "-- class tables (kind C) --"] + TH.class_test(model, links, lay)
    ev.cuts = TH.padding_starts(model, other) if other else []
    if tests and other:
        ev.tests += ["", "-- padding between files (kind D) --"] + TH.padding_test(model, lay, other)
    ev.stats["vtable rule"] = add_vtable_rule(model, links)
    return ev


SECTION_ORDER = (".init", "extab", "extabindex", ".text", ".ctors", ".dtors", ".rodata", ".data", ".bss", ".sdata",
                 ".sbss", ".sdata2", ".sbss2")


def fit_ranges(model: Model, ranges: List[Range]) -> Tuple[List[Range], List[str]]:
    """Keep the applied units' ranges and make them acceptable to dtk.

    Ranges already start and end where a symbol starts. A range must also
    start and end on a 4-byte boundary (objects are aligned to 4 at least);
    a range that begins or ends at an odd-addressed byte object is trimmed
    to the nearest aligned symbol inside it. dtk assumes 8-byte alignment
    for a data split, so a range that starts on a 4-byte boundary carries
    `align:4`."""
    out, notes = [], []
    for rg in ranges:
        if not model.regions[rg.region].applied:
            continue
        name = model.regions[rg.region].name
        s0, e0 = rg.start, rg.end
        while rg.start % 4 and rg.start < rg.end:
            rg.start = model.obj_end(model.obj_at(rg.start))
        while rg.end % 4 and rg.end > rg.start:
            rg.end = model.obj_at(rg.end - 1).addr
        if rg.start >= rg.end:
            notes.append(f"{name} {rg.section} {hx(s0)}-{hx(e0)}: no 4-aligned symbol boundary inside, left out")
            continue
        if rg.start != s0:
            rg.start_pin = "-"
        if rg.end != e0:
            rg.end_pin = "-"
        if (rg.start, rg.end) != (s0, e0):
            notes.append(f"{name} {rg.section} {hx(s0)}-{hx(e0)}: trimmed to {hx(rg.start)}-{hx(rg.end)} "
                         f"(4-byte alignment)")
        if rg.start % 8:
            rg.align = 4
        out.append(rg)
    return out, notes


def write_splits(model: Model, ranges: List[Range], src: Path, dst: Path):
    by_unit: Dict[str, List[Range]] = defaultdict(list)
    for rg in ranges:
        by_unit[model.regions[rg.region].name].append(rg)
    lines = src.read_text().split("\n")
    managed = {r.name for r in model.regions if r.applied}
    out: List[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        name = line.strip().split(":")[0] if line and not line[0].isspace() else None
        if name is None or name == "Sections" or name not in managed:
            out.append(line)
            i += 1
            continue
        block = []
        j = i + 1
        while j < len(lines) and lines[j].strip() and lines[j][0].isspace():
            block.append(lines[j])
            j += 1
        block = [b for b in block if b.split()[0] not in OUT_SECTIONS]  # replace ranges written earlier
        for rg in by_unit[name]:
            al = f" align:{rg.align}" if rg.align else ""
            block.append(f"\t{rg.section:<11} start:0x{hx(rg.start)} end:0x{hx(rg.end)}{al}")
        block.sort(key=lambda b: SECTION_ORDER.index(b.split()[0]))
        out.append(line)
        out.extend(block)
        i = j
    dst.write_text("\n".join(out))


def extend_ranges(model: Model, ranges: List[Range]) -> List[str]:
    """--extend: join the ranges found here with the ones the splits file already has
    (ported from the other build, where more evidence is known). A join that would
    run into another unit's range is not made, and the file's range stays."""
    have = {(u["name"], sec): lst[0] for u in model.units for sec, lst in u["secs"].items() if sec in OUT_SECTIONS}
    regions = {r.name: i for i, r in enumerate(model.regions) if r.applied}
    found = {(model.regions[rg.region].name, rg.section): rg for rg in ranges}
    hull = {k: (rg.start, rg.end) for k, rg in found.items()}
    for k, (s, e) in have.items():
        a, b = hull.get(k, (s, e))
        hull[k] = (min(a, s), max(b, e))
    notes, out = [], {}
    for (name, sec), (s, e) in hull.items():
        if any(k != (name, sec) and k[1] == sec and a < e and s < b for k, (a, b) in hull.items()):
            notes.append(f"{name} {sec} {hx(s)}-{hx(e)}: not joined, another unit's range is in the way")
            if (name, sec) not in have:
                continue
            s, e = have[name, sec]
        rg = found.get((name, sec)) or Range(regions[name], sec, s, e)
        rg.start, rg.end = s, e
        rg.align = 4 if s % 8 else 0
        out[name, sec] = rg
    ranges[:] = out.values()
    return notes


def existing_ranges(model: Model) -> Dict[str, List[Tuple[int, int]]]:
    out: Dict[str, List[Tuple[int, int]]] = defaultdict(list)
    for u in model.units:
        for sec, lst in u["secs"].items():
            if sec in DATA_SECTIONS and sec not in OUT_SECTIONS:
                out[sec].extend(lst)
    return out


def close_slivers(model: Model, ranges: List[Range]) -> List[str]:
    """dtk emits no unit for a leftover of a few bytes that ends in padding or, at the end
    of a section, off a 4-byte boundary, or that is zero up to an 8-byte boundary, so an
    object in there would be lost: give it a neighbour to share a piece with."""
    notes = []
    fixed = existing_ranges(model)
    for sec in DATA_SECTIONS:
        if sec not in model.sec_range:
            continue
        cuts = sorted([(r.start, r.end) for r in ranges if r.section == sec] + fixed.get(sec, []))
        edges = [e for _, e in cuts], [s for s, _ in cuts[1:]] + [model.sec_range[sec][1]]
        for s, e in zip(*edges):
            objs = [o for o in model.objs if o.section == sec and s <= o.addr < e] if 0 < e - s < 8 else []
            below = next((r for r in ranges if r.section == sec and r.end == s), None)
            # four zero bytes in front of an 8-byte border look like padding to dtk
            blank = bool(objs) and s % 8 != 0 and e % 8 == 0 and (sec in (".bss", ".sbss") or not any(model.dol.read(s, e - s)))
            if objs and below is not None and (objs[-1].addr + objs[-1].size < e or e % 4 or blank):
                below.end = model.obj_at(below.end - 1).addr
                below.end_pin = "-"
                notes.append(f"{model.regions[below.region].name} {sec}: end moved back to {hx(below.end)} so that "
                             f"{objs[-1].name} is not left in a piece too small to be emitted")
                if below.end <= below.start:
                    ranges.remove(below)
    return notes


# -- reports ------------------------------------------------------------------
def crosstest(model: Model, links: Links, kinds) -> List[str]:
    """Hide every code-derived anchor of one section, rebuild that section's ranges only
    from the other sections through the links, and score the hidden anchors."""
    out = [f"{'section':9}{'hidden':>8}{'also':>6}{'own':>6}{'edge':>6}{'between':>8}{'MISS-in':>8}{'MISS-ord':>9}"
           f"{'spans from links':>18}"]
    full = model.anchors(kinds)
    for sec in OUT_SECTIONS:
        lay, _ = solve(model, kinds, links, hide_section=sec)
        c = Counter()
        for oa, a in full.items():
            if a.obj.section != sec:
                continue
            c["hidden"] += 1
            if oa in lay.anchors:
                c["also" if lay.anchors[oa].region == a.region else "MISS-in"] += 1
                continue
            loc = lay.locate(sec, oa)
            if loc[0] == "in":
                c["own" if loc[1] == a.region else "MISS-in"] += 1
            else:
                _, below, above = loc
                if (below is not None and below > a.region) or (above is not None and above < a.region):
                    c["MISS-ord"] += 1
                elif below == a.region or above == a.region:
                    c["edge"] += 1
                else:
                    c["between"] += 1
        out.append(f"{sec:9}{c['hidden']:>8}{c['also']:>6}{c['own']:>6}{c['edge']:>6}{c['between']:>8}"
                   f"{c['MISS-in']:>8}{c['MISS-ord']:>9}{len(lay.span_list[sec]):>18}")
    return out


def link_test(model: Model, links: Links, kinds) -> List[str]:
    """Pointer pairs whose two ends are both placed by code-derived anchors alone."""
    lay = Layout(model, model.anchors(kinds))
    c = Counter()
    for a, b, kind in links.pairs:
        la = lay.locate(model.objs[model.obj_index[a]].section, a)
        lb = lay.locate(model.objs[model.obj_index[b]].section, b)
        if la[0] == "in" and lb[0] == "in":
            c[kind, "same" if la[1] == lb[1] else "DIFFERENT"] += 1
        else:
            ra = (la[1], la[1]) if la[0] == "in" else (la[1], la[2])
            rb = (lb[1], lb[1]) if lb[0] == "in" else (lb[1], lb[2])
            lo = max(-1 if ra[0] is None else ra[0], -1 if rb[0] is None else rb[0])
            hi = min(1 << 30 if ra[1] is None else ra[1], 1 << 30 if rb[1] is None else rb[1])
            c[kind, "possible" if lo <= hi else "IMPOSSIBLE"] += 1
    out = [f"{'link':6}{'pairs':>7}{'both ends placed, same unit':>30}{'different':>11}{'order allows':>14}{'order forbids':>15}"]
    for k in ("T", "K", "A"):
        n = sum(v for (kk, _), v in c.items() if kk == k)
        out.append(f"{k:6}{n:>7}{c[k, 'same']:>30}{c[k, 'DIFFERENT']:>11}{c[k, 'possible']:>14}{c[k, 'IMPOSSIBLE']:>15}")
    return out


def vtable_test(model: Model, kinds, links: Links) -> List[str]:
    lay, _ = solve(model, tuple(k for k in kinds if k != "V"), links)
    c = Counter()
    for v, r in model.vtable_rule.items():
        loc = lay.locate(".data", v)
        if loc[0] == "in":
            c["placed by other evidence: " + ("no claim" if r is None else "right" if r == loc[1] else "WRONG")] += 1
        elif r is None:
            c["not placed: no claim"] += 1
        else:
            _, below, above = loc
            ok = (below is None or below <= r) and (above is None or above >= r)
            c["not placed: claim " + ("fits the order" if ok else "BREAKS THE ORDER")] += 1
    return [f"{k}: {v}" for k, v in sorted(c.items())]


def pool_report(model: Model) -> List[str]:
    """Checks behind kind P and the `pool-base` pin.

    If a pool base is the first object its unit puts in the section, then
    (1) bases sit on the 8-byte alignment the linker gives each object's
    section, (2) the functions using one base form one run in .text that
    does not overlap the run of the next base, and (3) no string literal or
    jump table below a base is used by code at or after the base's first
    user (such a literal would belong to an earlier unit)."""
    m = model
    out = []
    lit_users: Dict[int, int] = {}
    for f in m.funcs:
        for a in m.access[f.addr]:
            if a.mode != "call":
                o = m.obj_at(a.addr)
                if o is not None and o.section in POOL_SECTIONS and m.is_literal(o):
                    lit_users[o.addr] = max(lit_users.get(o.addr, 0), f.addr)
    for sec in POOL_SECTIONS:
        bs = sorted(b for b in m.pool_bases if m.objs[m.obj_index[b]].section == sec)
        al = sum(1 for b in bs if b % 8 == 0)
        inter = sum(1 for x, y in zip(bs, bs[1:]) if not m.pool_bases[x]["last_user"] < m.pool_bases[y]["first_user"])
        allsym = [o.addr for o in m.objs if o.section == sec]
        lits = sorted(a for a in lit_users if m.objs[m.obj_index[a]].section == sec)
        pairs = bad = 0
        for b in bs:
            for a in lits:
                if a >= b:
                    break
                pairs += 1
                bad += lit_users[a] >= m.pool_bases[b]["first_user"]
        out.append(f"{sec:8} pool bases: {len(bs):4}  8-byte aligned: {al:4} (all symbols of the section: "
                   f"{sum(1 for a in allsym if a % 8 == 0)} of {len(allsym)})  bases whose users overlap the next "
                   f"base's users in .text: {inter}  literal-below-base pairs: {pairs}, used at or after the "
                   f"base's first user: {bad}")
    out.append(f"bases addressed from two regions (set aside): {len(m.shared_bases)}")
    return out


def findings(model: Model, links: Links) -> List[str]:
    m = model
    out = []
    names = {f.addr: f.name for f in m.funcs}
    out.append(f"functions: {len(m.funcs)}; unproven head functions: {len(m.unproven)} in "
               f"{len(set(m.unproven.values()))} regions")
    out.append("")
    out.append("objects addressed as base+offset from more than one region (not used as anchors):")
    for b, info in sorted(m.shared_bases.items()):
        o = m.objs[m.obj_index[b]]
        who = "; ".join(f"{m.regions[r].label()}: {', '.join(v[:3])}" for r, v in sorted(info["regions"].items()))
        out.append(f"  {o.section} {hx(b)} {o.name}: {who}")
    out.append("")
    out.append("vtables referenced from two neighbouring regions where the later region's references all sit in "
               "its first four functions (the functions probably belong to the earlier unit):")
    vt = set(links.vtables)
    refs: Dict[int, Dict[int, set]] = defaultdict(lambda: defaultdict(set))
    for f in m.funcs:
        r = m.region_of(f.addr)
        for a in m.access[f.addr]:
            if a.mode != "call":
                o = m.obj_at(a.addr)
                if o is not None and o.addr in vt:
                    refs[o.addr][r].add(f.addr)
    first = {r.idx: bisect.bisect_left(m.func_addrs, r.start) for r in m.regions}
    fidx = {f.addr: i for i, f in enumerate(m.funcs)}
    for v in sorted(refs):
        rs = sorted(refs[v])
        if len(rs) == 2 and rs[1] == rs[0] + 1:
            late = sorted(refs[v][rs[1]])
            if all(fidx[f] - first[rs[1]] <= 3 for f in late):
                out.append(f"  {m.objs[m.obj_index[v]].name}: {m.regions[rs[0]].label()} | {m.regions[rs[1]].label()}: "
                           f"{', '.join(names[f] for f in late)}")
    return out


def write_tsv(model: Model, rows: List[Tuple[Range, str, str]], path: Path):
    lines = ["unit\tsection\tstart\tend\tevidence\tconfidence\tbytes\tanchors\tkinds\tstart_pin\tend_pin\tin_splits"]
    for rg, conf, where in rows:
        kinds = " ".join(f"{k}:{v}" for k, v in sorted(rg.kinds.items()))
        lines.append("\t".join([model.regions[rg.region].name, rg.section, "0x" + hx(rg.start), "0x" + hx(rg.end),
                                rg.evidence, conf, str(rg.end - rg.start), str(rg.n_anchors), kinds, rg.start_pin,
                                rg.end_pin, where]))
    path.write_text("\n".join(lines) + "\n")


def tier_ranges(model: Model, links: Links, kinds):
    lay, conflicts = solve(model, kinds, links)
    ranges = build_ranges(model, lay)
    fit, notes = fit_ranges(model, ranges)
    notes += close_slivers(model, fit)
    return lay, conflicts, fit, notes


def summary_lines(model: Model, fit: List[Range]) -> List[str]:
    out = []
    for sec in OUT_SECTIONS:
        rs = [r for r in fit if r.section == sec]
        size = model.sec_range[sec][1] - model.sec_range[sec][0]
        b = sum(r.end - r.start for r in rs)
        out.append(f"{sec:8} units with a range: {len(rs):4}  bytes: {b:7} of {size} ({100.0 * b / size:.1f}%)  "
                   f"start pinned: {sum(1 for r in rs if r.start_pin != '-'):3}  end pinned: "
                   f"{sum(1 for r in rs if r.end_pin != '-'):3}")
    units = {r.region for r in fit}
    out.append(f"units with at least one data range: {len(units)} of {sum(1 for r in model.regions if r.applied)}")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--splits", type=Path, default=SPLITS, help="splits.txt to read (default: config/GLME01/splits.txt)")
    ap.add_argument("--symbols", type=Path, default=SYMBOLS)
    ap.add_argument("--dol", type=Path, default=DOL_PATH)
    ap.add_argument("--asm", type=Path, default=ASM_DIR)
    ap.add_argument("--tier", choices=("high", "medium"), default="high",
                    help="high: anchors from proven functions only; medium: also unproven head functions and the vtable rule")
    ap.add_argument("--selftest", action="store_true", help="print the self-tests")
    ap.add_argument("--findings", action="store_true", help="print the things that look wrong in the inputs")
    ap.add_argument("--tsv", type=Path, help="write the per-unit table (both tiers) here")
    ap.add_argument("--write-splits", type=Path, help="write splits.txt with the ranges of --tier here")
    ap.add_argument("--apply", action="store_true", help="rewrite the splits file that was read")
    ap.add_argument("--other", help="the other build, for tu_headers.py (default: GLMJ01, or GLME01 for --dol of "
                                     "another build; `none` does without)")
    ap.add_argument("--starts", type=Path, help="unit starts that are proven exactly, from `tu_walls.py --starts`")
    ap.add_argument("--extend", action="store_true", help="keep the data ranges the splits file has and only add to them")
    args = ap.parse_args()
    if args.other is None:
        args.other = "GLMJ01" if args.dol.resolve() == DOL_PATH.resolve() else "GLME01"

    starts = [int(x, 16) for x in args.starts.read_text().split()] if args.starts else ()
    model = Model(args.dol, args.symbols, args.splits, args.asm, starts=starts)
    ev = gather(model, None if args.other == "none" else args.other, args.selftest)
    links = ev.links
    out: List[str] = []
    out.append(f"regions: {len(model.regions)} ({sum(1 for r in model.regions if r.applied)} applied units, "
               f"{sum(1 for r in model.regions if not r.applied)} runs of unsplit code)")
    res = {}
    for tier, kinds in (("high", HIGH_KINDS), ("medium", MEDIUM_KINDS)):
        lay, conflicts, fit, notes = tier_ranges(model, links, kinds)
        res[tier] = (lay, fit)
        ak = Counter(k for a in lay.anchors.values() for k in a.kinds)
        out.append("")
        out.append(f"tier {tier}: {len(lay.anchors)} anchors ({', '.join(f'{k} {v}' for k, v in sorted(ak.items()))})")
        out.append(f"  anchors dropped for breaking the order: {len(lay.dropped)}; objects claimed by two regions: "
                   f"{len(model.multi)}; link groups spanning two regions: {len(conflicts)}; objects shared between "
                   f"a proven function and another region's unproven head: {len(model.tail_hits)}")
        for a in lay.dropped:
            out.append(f"    dropped {a.obj.section} {hx(a.obj.addr)} {a.obj.name} ({model.regions[a.region].label()})")
        for oa, d in sorted(model.multi.items()):
            o = model.objs[model.obj_index[oa]]
            out.append(f"    two regions: {o.section} {hx(oa)} {o.name}: "
                       + "; ".join(f"{model.regions[r].label()} {'/'.join(k)}" for r, k in sorted(d.items())))
        for oa, d in sorted(model.tail_hits.items()):
            o = model.objs[model.obj_index[oa]]
            out.append(f"    head function of another region uses {o.section} {hx(oa)} {o.name}: "
                       + "; ".join(f"{model.regions[r].label()}: {w[0]}" for r, w in sorted(d.items())))
        out += ["  " + x for x in summary_lines(model, fit)]
        out += ["  note: " + n for n in notes]
    out.append("")
    out += [f"{k}: {v}" for k, v in ev.stats.items()]
    if model.headers.hidden:
        out.append("header copies inside another symbol, not used (split the symbol first): "
                   + ", ".join(hx(h) for h in model.headers.hidden))

    if args.selftest:
        for tier, kinds in (("high", HIGH_KINDS), ("medium", MEDIUM_KINDS)):
            out += ["", f"== self-test, tier {tier}: hide one kind, score it against the others (no links) =="]
            out += selftest(model, kinds, extra=TEST_ONLY_KINDS if tier == "high" else ())
            out += ["", f"== self-test, tier {tier}: hide one section's code anchors, predict it through the links =="]
            out += crosstest(model, links, kinds)
        out += ["", "== links: pairs with both ends placed by code anchors (tier high) =="]
        out += link_test(model, links, HIGH_KINDS)
        out += ["", "== window rule on objects placed only by a static initialiser or a link =="]
        out += window_test(model, links)
        out += ["", "== near rule (kind N) on objects placed by other evidence =="]
        out += ev.near
        out += ["", "== vtable rule against vtables placed by the other evidence (tier medium without V) =="]
        out += vtable_test(model, MEDIUM_KINDS, links)
        out += ["", "== pooled addressing =="]
        out += pool_report(model)
        out += ["", "== tu_headers.py: rules scored before they are used =="] + ev.tests
    if args.findings:
        out += ["", "== findings =="] + findings(model, links)

    if args.tsv:
        rows = []
        hi = {(r.region, r.section): r for r in res["high"][1]}
        for rg in sorted(res["medium"][1] + [r for k, r in hi.items()
                                              if k not in {(x.region, x.section) for x in res["medium"][1]}],
                         key=lambda r: (r.region, OUT_SECTIONS.index(r.section))):
            h = hi.get((rg.region, rg.section))
            if h is not None:
                rows.append((h, "high", "splits.txt"))
                if (h.start, h.end) != (rg.start, rg.end) and rg is not h:
                    rows.append((rg, "medium", "splits_medium.txt"))
            else:
                rows.append((rg, "medium", "splits_medium.txt"))
        write_tsv(model, rows, args.tsv)
    lay, fit = res[args.tier]
    units, left = TH.data_units(model, ev.groups, links, lay, ev.cuts)
    if args.extend:
        out += [""] + extend_ranges(model, fit) + close_slivers(model, fit)
        have = TH.read_data_units(args.splits)
        units = have + [u for u in units if not any(u.overlaps(h) for h in have)]
    units, drop = TH.free_of_overlap(model, units, fit)
    out += ["", "files that show only data:"] + ["  " + u.line() for u in units]
    out += ["  left out: " + x for x in drop + left]
    for path in ([args.write_splits] if args.write_splits else []) + ([args.splits] if args.apply else []):
        write_splits(model, fit, args.splits, path)
        print("\n".join(["", "data units not written:"] + TH.write_data_units(units, path)))
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
