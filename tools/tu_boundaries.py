#!/usr/bin/env python3
"""Propose translation-unit (source file) boundaries in main.dol's .text.

Everything here comes from the binary itself (main.dol, the dtk-generated
assembly in build/GLME01/asm and config/GLME01/symbols.txt). The method
relies on how CodeWarrior compiles and links a translation unit (TU):

1. Static initialisers. A TU with global constructors gets one `__sinit_*`
   function and one pointer to it in .ctors. .ctors is laid out in link
   order, so every non-zero .ctors entry marks the end region of one TU.
   CodeWarrior emits this-adjusting thunks (`subi r3, r3, N; b target`)
   and out-of-line inline functions after `__sinit`, so the TU is extended
   over thunks whose target lies in the TU and over functions that share a
   literal with it (see 2).

2. Literal pools are per TU. Float/double constants (.sdata2, .rodata),
   string literals (.data, .sdata, .sdata2, .rodata) and switch jump tables
   are emitted once per TU and are never shared with another TU. So when
   two functions reference the same literal they are in the same TU, and
   since a TU's .text is contiguous no TU boundary can fall anywhere between
   them ("must-link"). The gaps between consecutive functions that survive
   this test are the only places a boundary may go ("allowed gaps").
   Strings followed by more zero padding than 4-byte alignment needs are
   fixed-size char arrays (variables), not literals, and are left out.

3. Duplicate literals force a boundary. Inside one TU identical float,
   double and (.data/.rodata) string literals are merged, so the same value
   stored at two addresses belongs to two different TUs. All sections are
   linked in the same TU order, so the users of the lower copy are in an
   earlier TU than the users of the higher copy: there is at least one
   boundary between the last user of copy 1 and the first user of copy 2.
   The interval is narrowed with the pool order of every literal section: a
   function in it that uses a literal below one already owned by copy 1's
   TU must still be in that TU; one that uses a literal above one owned by
   copy 2's TU is already in it (repeated until stable). Floats and doubles
   only count when every access is an FP load of the right width, so const
   structs that happen to hold the same bytes are not mistaken for pooled
   literals. Small .sdata/.sdata2 strings are not merged by the compiler (the
   same function can use two copies), so they only give must-links. Two
   different `__FILE__` names also force a boundary between their users.

4. Placement. Fixed first: the ends of objects dtk already splits out
   (asm files not named auto_*), each `__sinit` end (after its tail), and
   duplicate intervals that contain a single allowed gap. A run of thunks
   outside a `__sinit` tail also ends a TU. Intervals not yet satisfied are
   stabbed greedily (earliest right end first), preferring a gap after a
   thunk run, then the gap that cuts the fewest call-graph edges nearby.
   Each such boundary is certain to exist somewhere in its candidate range,
   which is reported; its exact position is a guess.

5. Hints. Functions that pass a file name string (`__FILE__` for an assert
   or panic) give the TU its name; all users of one such string must land in
   one TU, which is checked.

Confidence of a boundary: high = existing dtk split, end of a `__sinit` TU,
or a duplicate interval with a single allowed gap; medium = end of a thunk
run, or a duplicate interval with 2-3 allowed gaps; low = a wider interval
(the boundary exists, but its position is a guess). A TU's confidence is the
lower of its two boundaries. It says nothing about whether the TU is one
source file: a TU between two high-confidence boundaries may hold several
when nothing inside it forces a split (`open_gaps` counts the gaps inside it
where a further boundary is possible; 0 means it is certainly one TU).

`--validate` runs the self-checks, including a hold-out test that reruns the
analysis without .ctors and counts how many `__sinit` TU ends the other
evidence finds on its own.

Usage:
    python3 tools/tu_boundaries.py                       # table for all of .text
    python3 tools/tu_boundaries.py --range 80005760-8019C000
    python3 tools/tu_boundaries.py --markdown -o build/GLME01/tu_boundaries.md
    python3 tools/tu_boundaries.py --json -o build/GLME01/tu_boundaries.json
    python3 tools/tu_boundaries.py --splits build/GLME01/tu_splits.txt --min-confidence high [--splits-sdata2]
    python3 tools/tu_boundaries.py --validate            # self-checks only

The --splits fragment names each TU auto/tu_<start>.cpp (or after its
`__FILE__` hint) and skips TUs that hold a .dtors target, whose .dtors
entries would also need assigning.
"""

import argparse
import bisect
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol  # noqa: E402
from symtab import SymbolTable, asm_symbol_addr, switch_tables  # noqa: E402
from xrefs import XRefs  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DOL_PATH = ROOT / "orig/GLME01/sys/main.dol"
SYMBOLS = ROOT / "config/GLME01/symbols.txt"
ASM_DIR = ROOT / "build/GLME01/asm"

TEXT_START, TEXT_END = 0x80005760, 0x8020BAC0
CTORS_START, CTORS_END = 0x8020BAC0, 0x8020BDE0
DTORS_START, DTORS_END = 0x8020BDE0, 0x8020BE00
DATA_SECTIONS = (".rodata", ".data", ".sdata", ".sdata2", ".bss", ".sbss")
LITERAL_SECTIONS = (".rodata", ".data", ".sdata", ".sdata2")
FLOAD = {"lfs": 4, "lfsu": 4, "lfsx": 4, "lfd": 8, "lfdu": 8, "lfdx": 8}
MEMOP_RE = re.compile(r'^(?P<sym>"[^"]+"|[^@\s()"]+)@(?:l|sda21)\(r\d+\)$')
FILE_RE = re.compile(r"^[\w./\\-]+\.(?:c|cpp|cp|cxx|h|hpp|s)$", re.I)
CONF_ORDER = {"low": 0, "medium": 1, "high": 2}


def hx(a: int) -> str:
    return f"{a:08X}"


class Program:
    """Functions of .text in address order plus their literal references."""

    def __init__(self, dol: Dol, st: SymbolTable, xr: XRefs):
        self.dol = dol
        self.xr = xr
        self.addrs: List[int] = sorted(a for a in xr.functions if TEXT_START <= a < TEXT_END)
        self.index = {a: i for i, a in enumerate(self.addrs)}
        self.names = [xr.functions[a].name for a in self.addrs]
        self.sizes = [xr.functions[a].size for a in self.addrs]
        objs = sorted((s for s in st.symbols if s.section in DATA_SECTIONS and s.type == "object"),
                      key=lambda s: s.addr)
        self.obj_addrs = [s.addr for s in objs]
        self.objs = objs
        self.switch_tables = switch_tables(st, dol)
        labels = sorted((s.addr, s.section) for s in st.symbols if s.section in DATA_SECTIONS)
        self.label_addrs = [a for a, _ in labels]
        self.label_secs = [sec for _, sec in labels]
        self.fp_access = self._fp_access()
        self.ctors = self._ctors()
        self.thunk_target = self._thunks()
        self.dtors = self._ctors(DTORS_START, DTORS_END)

    # -- binary helpers -------------------------------------------------
    def obj_at(self, addr: int):
        i = bisect.bisect_right(self.obj_addrs, addr) - 1
        if i >= 0:
            o = self.objs[i]
            if o.addr <= addr < o.addr + max(o.size, 1):
                return o
        return None

    def padded_array(self, addr: int, n: int) -> bool:
        """True if a string at addr is followed by more zero bytes than 4-byte
        alignment needs: a fixed-size char array (a variable that other files
        may use), not a pooled literal."""
        i = bisect.bisect_right(self.obj_addrs, addr)
        nxt = self.obj_addrs[i] if i < len(self.obj_addrs) else addr + n
        pad_end = (addr + n + 3) & ~3
        if nxt <= pad_end:
            return False
        tail = self.dol.read(addr + n, min(nxt, addr + 0x100) - addr - n) or b""
        return tail[:pad_end - addr - n + 1] == bytes(len(tail[:pad_end - addr - n + 1]))

    def section_of(self, addr: int) -> Optional[str]:
        i = bisect.bisect_right(self.label_addrs, addr) - 1
        return self.label_secs[i] if i >= 0 else None

    def _ctors(self, start: int = CTORS_START, end: int = CTORS_END) -> List[int]:
        out = []
        for a in range(start, end, 4):
            v = self.dol.u32(a)
            if v:
                out.append(v)
        return out

    def _thunks(self) -> Dict[int, int]:
        """index -> target index for this-adjusting thunks (`subi r3, r3, N; b target`)."""
        out = {}
        for i, a in enumerate(self.addrs):
            ins = self.xr.functions[a].insns
            if len(ins) != 2 or ins[0].mn not in ("addi", "subi") or ins[1].mn != "b":
                continue
            if len(ins[0].ops) != 3 or ins[0].ops[0] != ins[0].ops[1] or ins[0].ops[0] not in ("r3", "r4"):
                continue
            t = self.xr.by_name.get(ins[1].ops[0])
            if t in self.index:
                out[i] = self.index[t]
        return out

    def _fp_access(self) -> Dict[int, Set[str]]:
        """data address -> mnemonics of every memory access naming it directly."""
        acc: Dict[int, Set[str]] = defaultdict(set)
        for f in self.xr.functions.values():
            for ins in f.insns:
                for op in ins.ops[1:]:
                    m = MEMOP_RE.match(op)
                    if m:
                        a = asm_symbol_addr(m.group("sym"), self.xr.sym_addr)
                        if a is not None:
                            acc[a].add(ins.mn)
        return acc


class Literal:
    __slots__ = ("addr", "section", "kind", "key", "users", "size")

    def __init__(self, addr, section, kind, key, size):
        self.addr = addr
        self.section = section
        self.kind = kind  # float, double, string, jumptable, const, local
        self.key = key  # value key for duplicate detection (None = no dup test)
        self.users: List[int] = []
        self.size = size


def classify(prog: Program, addr: int) -> Optional[Literal]:
    """Decide whether a referenced data address is TU-local, and its value key."""
    sec = prog.section_of(addr)
    o = prog.obj_at(addr)
    if o is not None and "scope:local" in o.attrs and o.addr == addr:
        return Literal(addr, sec, "local", None, o.size)
    if sec not in LITERAL_SECTIONS or o is None:
        return None
    if o.addr in prog.switch_tables:
        return Literal(addr, sec, "jumptable", None, o.size)
    if "data:string" in o.attrs:
        s = prog.dol.cstring(addr)
        if s is None or prog.padded_array(addr, len(s) + 1):
            return None
        return Literal(addr, sec, "string", (sec, "s", s), len(s) + 1)
    if sec in (".sdata2", ".rodata") and o.addr == addr:
        mns = prog.fp_access.get(addr, set())
        if mns and all(m in FLOAD for m in mns):
            widths = {FLOAD[m] for m in mns}
            if len(widths) == 1 and widths == {o.size}:
                kind = "float" if o.size == 4 else "double"
                return Literal(addr, sec, kind, (sec, kind, prog.dol.read(addr, o.size)), o.size)
    if sec == ".sdata2":
        return Literal(addr, sec, "const", None, max(o.size, 1))
    return None


class Analysis:
    def __init__(self, prog: Program, lo: int, hi: int, use_sinit: bool = True, use_dups: bool = True,
                 no_dup_kinds=((".sdata", "s"), (".sdata2", "s")), asm_dir: Path = ASM_DIR):
        self.prog = prog
        self.asm_dir = asm_dir
        self.no_dup_kinds = set(no_dup_kinds)
        self.first = bisect.bisect_left(prog.addrs, lo)
        self.last = bisect.bisect_left(prog.addrs, hi)  # exclusive
        self.n = len(prog.addrs)
        self.use_sinit = use_sinit
        self.use_dups = use_dups
        self.lits: Dict[int, Literal] = {}
        self.func_lits: Dict[int, List[Literal]] = defaultdict(list)
        self._collect()
        self._allowed()
        self.sinit_idx = sorted(prog.index[c] for c in prog.ctors if c in prog.index)
        self.file_hints = self._file_hints()
        self.intervals = self._dup_intervals() if use_dups else []
        self.boundaries: Dict[int, dict] = {}
        self._place()

    # -- evidence -------------------------------------------------------
    def _collect(self):
        p = self.prog
        for i in range(self.n):
            for a in sorted(p.xr.data_refs.get(p.addrs[i], ())):
                lit = self.lits.get(a)
                if lit is None:
                    lit = classify(p, a)
                    if lit is None:
                        continue
                    self.lits[a] = lit
                lit.users.append(i)
                self.func_lits[i].append(lit)

    def _allowed(self):
        """allowed[k]: a boundary may sit before function k (no literal spans it)."""
        diff = [0] * (self.n + 2)
        for lit in self.lits.values():
            if lit.users[0] < lit.users[-1]:
                diff[lit.users[0] + 1] += 1
                diff[lit.users[-1] + 1] -= 1
        self.allowed = [False] * (self.n + 1)
        c = 0
        for k in range(self.n + 1):
            c += diff[k]
            self.allowed[k] = c == 0
        self.allowed[0] = self.allowed[self.n] = True

    def _dup_intervals(self) -> List[dict]:
        groups: Dict[tuple, List[Literal]] = defaultdict(list)
        for lit in self.lits.values():
            if lit.key is not None and lit.key[:2] not in self.no_dup_kinds:
                groups[lit.key].append(lit)
        pairs = []
        for key, lits in groups.items():
            lits.sort(key=lambda x: x.addr)
            for l1, l2 in zip(lits, lits[1:]):
                pairs.append((key, l1.addr, l2.addr, l1.users[-1], l2.users[0]))
        # two different __FILE__ names are two different TUs
        files = sorted(self.file_hints.items(), key=lambda kv: min(kv[1]))
        for (f1, u1), (f2, u2) in zip(files, files[1:]):
            pairs.append((("-", "file", f"{f1}|{f2}"), 0, 0, max(u1), min(u2)))
        out = []
        self.dup_conflicts = []
        for key, a1, a2, lo, hi in pairs:
            if lo >= hi:
                self.dup_conflicts.append((key, a1, a2))
                continue
            nlo, nhi = self._narrow(lo, hi)
            order_ok = nlo < nhi and any(self.allowed[k] for k in range(nlo + 1, nhi + 1))
            if order_ok:
                lo, hi = nlo, nhi
            cands = [k for k in range(lo + 1, hi + 1) if self.allowed[k]]
            if not cands:
                self.dup_conflicts.append((key, a1, a2))
                continue
            out.append(dict(lo=lo + 1, hi=hi, cands=cands, key=key, a1=a1, a2=a2, narrowed=order_ok))
        return out

    def _narrow(self, lo: int, hi: int) -> Tuple[int, int]:
        """Shrink (lo, hi] using pool order in every literal section.

        Function lo is in the TU of the lower copy (A), function hi in that of
        the upper copy (B). A function in between that uses a literal below
        one of A's literals (same section) is in A or earlier, so in A; one
        that uses a literal above one of B's is in B or later. Functions
        newly known to be in A or B add their literals; repeat until stable.
        """
        amax: Dict[str, int] = {}
        bmin: Dict[str, int] = {}

        def take(i, side):
            for lit in self.func_lits.get(i, ()):
                if side == "a":
                    amax[lit.section] = max(amax.get(lit.section, 0), lit.addr)
                else:
                    bmin[lit.section] = min(bmin.get(lit.section, 1 << 40), lit.addr)

        take(lo, "a")
        take(hi, "b")
        changed = True
        while changed and lo < hi:
            changed = False
            for i in range(lo + 1, hi):
                lits = self.func_lits.get(i, ())
                if any(lit.addr < amax.get(lit.section, 0) for lit in lits):
                    for j in range(lo + 1, i + 1):
                        take(j, "a")
                    lo, changed = i, True
            for i in range(hi - 1, lo, -1):
                lits = self.func_lits.get(i, ())
                if any(lit.addr > bmin.get(lit.section, 1 << 40) for lit in lits):
                    for j in range(i, hi):
                        take(j, "b")
                    hi, changed = i, True
        return lo, hi

    def _file_hints(self) -> Dict[str, Set[int]]:
        hints: Dict[str, Set[int]] = defaultdict(set)
        p = self.prog
        for i in range(self.n):
            for a in p.xr.data_refs.get(p.addrs[i], ()):
                if p.section_of(a) not in LITERAL_SECTIONS:
                    continue
                s = p.dol.cstring(a, 80)
                if s and FILE_RE.match(s):
                    hints[s.replace("\\", "/").rsplit("/", 1)[-1]].add(i)
        return hints

    # -- placement ------------------------------------------------------
    def _add(self, k: int, conf: str, why: str, cands: Optional[List[int]] = None):
        b = self.boundaries.get(k)
        if b is None:
            self.boundaries[k] = dict(conf=conf, why=[why], cands=cands or [k])
            return
        b["why"].append(why)
        if CONF_ORDER[conf] > CONF_ORDER[b["conf"]]:
            b["conf"] = conf
        if conf != "low" and "sinit" in why and any("dup" in w for w in b["why"]):
            b["conf"] = "high"

    def _cut_cost(self, k: int, lo: int, hi: int) -> int:
        """Calls crossing gap k among functions in [lo-8, hi+8)."""
        p = self.prog
        a, b = max(0, lo - 8), min(self.n, hi + 8)
        cost = 0
        for i in range(a, b):
            for t in p.xr.calls.get(p.addrs[i], ()):
                j = p.index.get(t)
                if j is not None and a <= j < b and (i < k) != (j < k):
                    cost += 1
        return cost

    def _tail_end(self, s: int) -> Tuple[int, int, int]:
        """End (exclusive index) of the TU whose `__sinit` is function s.

        CodeWarrior emits out-of-line inline functions and this-adjusting
        thunks after `__sinit`. The TU is extended over functions that use a
        literal of the TU, and over thunks whose target is in the TU (allowing
        up to two unlinked functions between linked ones). Returns (end,
        literal-linked count, thunk count).
        """
        end, nlit, nthunk = s + 1, 0, 0
        prev = max([x for x in self.sinit_idx if x < s], default=-1)
        j = s + 1
        while j < self.n and j - end <= 2:
            t = self.prog.thunk_target.get(j)
            if t is not None and prev < t < j:
                end, nthunk = j + 1, nthunk + 1
            elif any(lit.users[0] < end for lit in self.func_lits.get(j, ())):
                end, nlit = j + 1, nlit + 1
            elif not self.allowed[j] and j == end:
                end, nlit = j + 1, nlit + 1
            j += 1
        while end < self.n and not self.allowed[end]:
            end += 1
        return end, nlit, nthunk

    def _thunk_run_ends(self) -> List[int]:
        """Gaps right after a run of thunks whose targets precede the run."""
        out = []
        th = self.prog.thunk_target
        for i in sorted(th):
            if i + 1 in th or not (self.first <= i < self.last):
                continue
            a = i
            while a - 1 in th:
                a -= 1
            if all(th[j] < a for j in range(a, i + 1)) and self.allowed[i + 1] and self.allowed[a]:
                out.append(i + 1)
        return out

    def known_splits(self) -> List[Tuple[str, int, int]]:
        """.text ranges of objects dtk already splits out (asm files not named auto_*)."""
        out = []
        for path in sorted(self.asm_dir.rglob("*.s")):
            # auto_* are dtk's own chunks; auto/ holds TUs this tool proposed itself
            if path.name.startswith("auto_") or path.relative_to(self.asm_dir).parts[0] == "auto":
                continue
            pending = None
            for line in path.read_text().splitlines():
                m = re.match(r"^# 0x([0-9A-F]+)\.\.0x([0-9A-F]+) \|", line)
                if m:
                    pending = (int(m.group(1), 16), int(m.group(2), 16))
                elif line.strip() == ".text" and pending:
                    out.append((path.stem, pending[0], pending[1]))
                elif line.strip():
                    pending = None if not line.startswith("#") else pending
        return out

    def _place(self):
        self.existing = {(lo, hi): name for name, lo, hi in self.known_splits()}
        for name, lo, hi in self.known_splits():
            for a in (lo, hi):
                k = bisect.bisect_left(self.prog.addrs, a)
                if k < self.n and self.prog.addrs[k] == a or k == self.n:
                    self._add(k, "high", f"existing dtk split {name}")
        self.thunk_ends = set(self._thunk_run_ends())
        self.tail_info = {}
        if self.use_sinit:
            for s in self.sinit_idx:
                k, nlit, nthunk = self._tail_end(s)
                self.tail_info[s] = (k, nlit, nthunk)
                extra = []
                if nthunk:
                    extra.append(f"{nthunk} thunk(s)")
                if nlit or k - s - 1 > nthunk:
                    extra.append(f"{k - s - 1 - nthunk} literal-linked/inline function(s)")
                what = "ctors" if self.prog.names[s] == "__init_cpp_exceptions" else "sinit"
                why = f"{what} {hx(self.prog.addrs[s])}" + (" + " + ", ".join(extra) if extra else "")
                self._add(k, "high", why)
        for k in sorted(self.thunk_ends):
            if k not in self.boundaries:
                self._add(k, "medium", f"end of thunk run before {hx(self.prog.addrs[k])}" if k < self.n
                          else "end of thunk run")
        for iv in self.intervals:
            if len(iv["cands"]) == 1:
                self._add(iv["cands"][0], "high", self._dup_desc(iv))
        pending = [iv for iv in self.intervals if not self._satisfied(iv)]
        pending.sort(key=lambda iv: iv["hi"])
        for iv in pending:
            if self._satisfied(iv):
                continue
            cands = iv["cands"]
            k = min(cands, key=lambda c: (c not in self.thunk_ends, self._cut_cost(c, cands[0], cands[-1]), -c))
            conf = "medium" if len(cands) <= 3 else "low"
            self._add(k, conf, self._dup_desc(iv), cands)
        # a boundary inside a duplicate interval also gets that interval as evidence
        cuts = sorted(self.boundaries)
        extra: Dict[int, list] = defaultdict(list)
        for iv in self.intervals:
            inside = cuts[bisect.bisect_left(cuts, iv["lo"]):bisect.bisect_right(cuts, iv["hi"])]
            if len(inside) == 1:  # the only boundary that satisfies this interval
                extra[inside[0]].append(iv)
        for k, ivs in extra.items():
            why = self.boundaries[k]["why"]
            for iv in sorted(ivs, key=lambda iv: len(iv["cands"])):
                d = self._dup_desc(iv)
                if d not in why and len(why) < 6:
                    why.append(d)

    def _satisfied(self, iv) -> bool:
        return any(iv["lo"] <= k <= iv["hi"] for k in self.boundaries)

    @staticmethod
    def _dup_desc(iv) -> str:
        sec, kind, val = iv["key"]
        if kind == "file":
            return f"different __FILE__ {val} ({len(iv['cands'])} gap(s))"
        if kind == "s":
            v = repr(val if len(val) <= 24 else val[:21] + "...")
        else:
            v = val.hex()
        return f"dup {kind} {sec} {v} @{hx(iv['a1'])}/{hx(iv['a2'])} ({len(iv['cands'])} gap(s))"

    # -- results --------------------------------------------------------
    def tus(self) -> List[dict]:
        p = self.prog
        cuts = sorted(k for k in self.boundaries if self.first < k < self.last)
        edges = [self.first] + cuts + [self.last]
        sinits = set(self.sinit_idx)
        out = []
        for a, b in zip(edges, edges[1:]):
            if a >= b:
                continue
            start_b = self.boundaries.get(a, dict(conf="high", why=["range start"], cands=[a]))
            end_b = self.boundaries.get(b, dict(conf="high", why=["range end"], cands=[b]))
            conf = min(start_b["conf"], end_b["conf"], key=lambda c: CONF_ORDER[c])
            spans: Dict[str, List[int]] = {}
            nlit = 0
            for i in range(a, b):
                for lit in self.func_lits.get(i, ()):
                    nlit += 1
                    s = spans.setdefault(lit.section, [lit.addr, lit.addr + lit.size])
                    s[0] = min(s[0], lit.addr)
                    s[1] = max(s[1], lit.addr + lit.size)
            files = sorted(f for f, us in self.file_hints.items() if any(a <= u < b for u in us))
            inner = sum(1 for k in range(a + 1, b) if self.allowed[k])
            end_addr = p.addrs[b] if b < self.n else p.addrs[b - 1] + p.sizes[b - 1]
            out.append(dict(
                start=p.addrs[a], end=end_addr, nfuncs=b - a,
                sinit=[hx(p.addrs[i]) for i in range(a, b) if i in sinits],
                literal_spans={k: [hx(v[0]), hx(v[1])] for k, v in sorted(spans.items())},
                literal_refs=nlit, files=files, confidence=conf, open_gaps=inner,
                existing=self.existing.get((p.addrs[a], end_addr)),
                dtors=sorted({hx(d) for d in p.dtors if p.addrs[a] <= d < end_addr}),
                start_evidence=start_b["why"], end_evidence=end_b["why"],
                start_range=self._range(start_b), end_range=self._range(end_b),
            ))
        # .sdata2 holds only pooled constants, so a TU's .sdata2 runs from its first
        # constant up to the next TU's first constant (unreferenced constants in
        # between are given to the earlier TU).
        nxt = None
        for t in reversed(out):
            s = t["literal_spans"].get(".sdata2")
            if s:
                end = nxt if nxt is not None else s[1]
                t["sdata2_range"] = [s[0], end]
                nxt = s[0]
            else:
                t["sdata2_range"] = None
        return out

    def _range(self, b: dict) -> Optional[List[str]]:
        """First and last function a boundary could sit before, if it is not pinned."""
        c = b["cands"]
        if len(c) < 2:
            return None
        p = self.prog
        last = hx(p.addrs[c[-1]]) if c[-1] < self.n else hx(p.addrs[-1] + p.sizes[-1])
        return [hx(p.addrs[c[0]]), last]

    def validate(self, tus: List[dict]) -> List[str]:
        p = self.prog
        msgs = []
        ct = p.ctors
        nz = [c for c in ct if c in p.index]
        msgs.append(f".ctors: {len(ct)} non-zero entries of {(CTORS_END - CTORS_START) // 4}; "
                    f"{len(nz)} point at .text functions")
        ordered = all(x < y for x, y in zip(nz[1:], nz[2:]))
        msgs.append(f".ctors entries after the first (__init_cpp_exceptions) ascending in .text: {ordered}")
        multi = [t for t in tus if len(t["sinit"]) > 1]
        msgs.append(f"TUs with more than one __sinit: {len(multi)}"
                    + (" (" + ", ".join(hx(t['start']) for t in multi) + ")" if multi else ""))
        in_range = [s for s in self.sinit_idx if self.first <= s < self.last]
        cpp_exc = sum(1 for s in in_range if p.names[s] == "__init_cpp_exceptions")
        with_s = sum(1 for t in tus if t["sinit"])
        msgs.append(f".ctors targets in range: {len(in_range)} ({len(in_range) - cpp_exc} __sinit + "
                    f"{cpp_exc} __init_cpp_exceptions); TUs holding one: {with_s}")
        multi_file = [t for t in tus if len(t["files"]) > 1]
        msgs.append(f"TUs holding more than one __FILE__ name: {len(multi_file)}")
        ti = self.tail_info.values()
        msgs.append(f"__sinit followed by thunks: {sum(1 for t in ti if t[2])}; by literal-linked or inline "
                    f"functions: {sum(1 for t in ti if t[1])}; boundary directly after __sinit: "
                    f"{sum(1 for s, t in self.tail_info.items() if t[0] == s + 1)}")
        msgs.append(f"thunk-run ends used as boundaries outside __sinit tails: "
                    f"{sum(1 for k in self.thunk_ends if any('thunk run' in w for w in self.boundaries[k]['why']))}")
        bad = []
        cuts = sorted(self.boundaries)
        for f, us in sorted(self.file_hints.items()):
            us = sorted(u for u in us if self.first <= u < self.last)
            if not us:
                continue
            split = [k for k in cuts if us[0] < k <= us[-1]]
            status = "one TU" if not split else f"SPLIT at {', '.join(hx(p.addrs[k]) for k in split)}"
            if split:
                bad.append(f)
            msgs.append(f"__FILE__ hint {f}: {len(us)} function(s) "
                        f"{' '.join(p.names[u] for u in us[:4])}{' ...' if len(us) > 4 else ''} -> {status}")
        msgs.append(f"__FILE__ groups split across TUs: {len(bad)}")
        msgs.append(f"duplicate-literal intervals: {len(self.intervals)}; unsatisfiable (order/must-link "
                    f"conflicts, ignored): {len(self.dup_conflicts)}")
        unsat = [iv for iv in self.intervals if not self._satisfied(iv)]
        msgs.append(f"duplicate intervals left without a boundary: {len(unsat)}")
        for sec in LITERAL_SECTIONS:
            prev_end, over = 0, 0
            for t in tus:
                s = t["literal_spans"].get(sec)
                if s:
                    if int(s[0], 16) < prev_end:
                        over += 1
                    prev_end = max(prev_end, int(s[1], 16))
            msgs.append(f"{sec}: TUs whose literal span starts below an earlier TU's span end: {over}")
        return msgs


def sinit_recall(prog: Program, lo: int, hi: int) -> List[str]:
    """Hold-out check: rerun without .ctors and see which __sinit TU ends are found anyway.

    The __sinit ends (with their thunk/inline tails) are the only exact
    ground truth in the binary, so this measures how well the other
    evidence (duplicate literals, thunk runs, call-graph placement) does on
    its own, per confidence level of the boundary it produced.
    """
    full = Analysis(prog, lo, hi, use_sinit=True)
    blind = Analysis(prog, lo, hi, use_sinit=False)
    ends = sorted(k for k, b in full.boundaries.items()
                  if any(w.startswith("sinit") for w in b["why"]) and full.first < k < full.last)
    exact: Dict[str, int] = defaultdict(int)
    ranged: Dict[str, int] = defaultdict(int)
    placed: Dict[str, int] = defaultdict(int)
    missed = 0
    for k in ends:
        b = blind.boundaries.get(k)
        if b is not None:
            exact[b["conf"]] += 1
            continue
        owners = [o for o in blind.boundaries.values() if k in o["cands"]]
        if owners:
            ranged[max((o["conf"] for o in owners), key=lambda c: CONF_ORDER[c])] += 1
        else:
            missed += 1
    for b in blind.boundaries.values():
        placed[b["conf"]] += 1
    levels = ("high", "medium", "low")
    return [
        f"hold-out without .ctors: {len(ends)} __sinit TU ends (after tails) as ground truth",
        "  placed at exactly that gap: " + ", ".join(f"{exact[c]} {c}" for c in levels),
        "  inside the candidate range of a boundary placed elsewhere: "
        + ", ".join(f"{ranged[c]} {c}" for c in levels),
        f"  not inside any candidate range: {missed}",
        "  boundaries the blind run placed: " + ", ".join(f"{placed[c]} {c}" for c in levels),
    ]


def fmt_table(tus: List[dict]) -> List[str]:
    rows = ["| # | Start | End | Funcs | Conf | `__sinit` | File hint | Literal spans | End evidence |",
            "|---|---|---|---|---|---|---|---|---|"]
    for n, t in enumerate(tus):
        spans = "<br>".join(f"`{k}` {v[0]}-{v[1]}" for k, v in t["literal_spans"].items())
        ev = "; ".join(t["end_evidence"][:2]).replace("|", "/")
        start = hx(t["start"]) + (f" ({t['start_range'][0]}..{t['start_range'][1]})" if t["start_range"] else "")
        end = hx(t["end"]) + (f" ({t['end_range'][0]}..{t['end_range'][1]})" if t["end_range"] else "")
        rows.append(f"| {n} | {start} | {end} | {t['nfuncs']} | {t['confidence']} | "
                    f"{' '.join(t['sinit'])} | {' '.join(t['files'])} | {spans} | {ev} |")
    return rows


def fmt_text(tus: List[dict]) -> List[str]:
    out = []
    for n, t in enumerate(tus):
        out.append(f"TU {n:3d} {hx(t['start'])}-{hx(t['end'])} funcs={t['nfuncs']:<4d} {t['confidence']:<6s} "
                   f"sinit={','.join(t['sinit']) or '-'} files={','.join(t['files']) or '-'}")
        for k, v in t["literal_spans"].items():
            out.append(f"        {k:<8s} {v[0]}-{v[1]}")
        if t["start_range"]:
            out.append(f"        start: anywhere from {t['start_range'][0]} to {t['start_range'][1]}")
        if t["end_range"]:
            out.append(f"        end: anywhere from {t['end_range'][0]} to {t['end_range'][1]}")
        out.append(f"        end evidence: {'; '.join(t['end_evidence'][:3])}")
    return out


def summary(tus: List[dict]) -> List[str]:
    c = defaultdict(int)
    for t in tus:
        c[t["confidence"]] += 1
    return [f"TUs proposed: {len(tus)} (high {c['high']}, medium {c['medium']}, low {c['low']})",
            f"with __sinit: {sum(1 for t in tus if t['sinit'])}, with a file hint: "
            f"{sum(1 for t in tus if t['files'])}"]


def write_splits(tus: List[dict], path: Path, min_conf: str, sdata2: bool):
    lines = []
    for t in tus:
        if CONF_ORDER[t["confidence"]] < CONF_ORDER[min_conf] or t["existing"]:
            continue
        if t["dtors"]:
            # its .dtors entries would need assigning too; dtk's auto split keeps them in place
            lines.append(f"# skipped {hx(t['start'])}-{hx(t['end'])}: holds .dtors target(s) {' '.join(t['dtors'])}")
            lines.append("")
            continue
        name = t["files"][0] if len(t["files"]) == 1 else f"tu_{hx(t['start'])}.cpp"
        lines.append(f"auto/{name}:")
        lines.append(f"\t.text       start:0x{hx(t['start'])} end:0x{hx(t['end'])}")
        if sdata2 and t["sdata2_range"]:
            lines.append(f"\t.sdata2     start:0x{t['sdata2_range'][0]} end:0x{t['sdata2_range'][1]}")
        lines.append("")
    path.write_text("\n".join(lines))


def parse_range(s: str) -> Tuple[int, int]:
    a, b = s.split("-")
    return int(a, 16), int(b, 16)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--range", type=parse_range, default=(TEXT_START, TEXT_END),
                    help="hex address range START-END of .text to analyse (default: all of .text)")
    ap.add_argument("--asm", type=Path, default=ASM_DIR)
    ap.add_argument("--symbols", type=Path, default=SYMBOLS)
    ap.add_argument("--dol", type=Path, default=DOL_PATH)
    ap.add_argument("--markdown", action="store_true", help="markdown table output")
    ap.add_argument("--json", action="store_true", help="JSON output")
    ap.add_argument("--validate", action="store_true", help="print only the validation checks")
    ap.add_argument("--no-sinit", action="store_true", help="ignore .ctors (to test the literal evidence alone)")
    ap.add_argument("--min-confidence", choices=list(CONF_ORDER), default="low",
                    help="only list TUs at or above this confidence")
    ap.add_argument("--splits", type=Path, help="write a draft splits.txt fragment (.text only) here")
    ap.add_argument("--splits-sdata2", action="store_true", help="also write each TU's proposed .sdata2 range")
    ap.add_argument("-o", "--output", type=Path, help="write the report here instead of stdout")
    args = ap.parse_args()

    st = SymbolTable(args.symbols)
    xr = XRefs.load(args.asm, args.symbols)
    prog = Program(Dol(args.dol), st, xr)
    lo, hi = args.range
    an = Analysis(prog, lo, hi, use_sinit=not args.no_sinit, asm_dir=args.asm)
    tus = an.tus()
    shown = [t for t in tus if CONF_ORDER[t["confidence"]] >= CONF_ORDER[args.min_confidence]]

    out: List[str] = []
    if args.json:
        rows = [dict(t, start=hx(t["start"]), end=hx(t["end"])) for t in shown]
        out.append(json.dumps(dict(range=[hx(lo), hx(hi)], tus=rows), indent=1))
    else:
        out += summary(tus)
        out.append("")
        out += ["Validation:"] + ["  " + m for m in an.validate(tus)]
        if not args.no_sinit:
            out += ["  " + m for m in sinit_recall(prog, lo, hi)]
        if not args.validate:
            out.append("")
            out += fmt_table(shown) if args.markdown else fmt_text(shown)
    text = "\n".join(out) + "\n"
    if args.output:
        args.output.write_text(text)
    else:
        sys.stdout.write(text)
    if args.splits:
        write_splits(shown, args.splits, args.min_confidence, args.splits_sdata2)


if __name__ == "__main__":
    main()
