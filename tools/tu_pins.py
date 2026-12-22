#!/usr/bin/env python3
"""Pin translation-unit boundaries in .text with evidence tu_boundaries.py does not use.

Input: orig/GLME01/sys/main.dol, the dtk assembly in build/GLME01/asm,
config/GLME01/symbols.txt and config/GLME01/splits.txt. Nothing else.

tools/tu_boundaries.py finds boundaries from `__sinit`/.ctors, per-unit
literal pools and duplicated literals. Many of its boundaries are only known
to lie somewhere in a window of functions that use no literal. This tool
adds evidence of other kinds, tests each kind on boundaries that are
already sure, and applies a new unit only when both its edges are exact.

Evidence is of two forms. A *link* (i, j) says functions i..j are in one
unit, so no boundary can sit in a gap between them. A *split* (lo, hi] says
at least one boundary sits before one of the functions lo+1..hi. A split
whose gaps are all but one spanned by links is a pin.

Kinds (tier 1: from how the compiler and linker lay out one unit):

  L   literal pools (the evidence tu_boundaries.py already uses, taken from
      it unchanged): users of one pooled literal are linked; two copies of
      one value are split.
  O   order of the literals. Units lie in the same order in every section,
      so a function that uses a literal lying below a literal of an earlier
      function is in that function's unit: a link.
  P   pool base. With pooled data addressing the compiler loads the address
      of the unit's own part of .data/.bss/.rodata once and reaches the
      unit's objects at constant offsets from it. Seen in the assembly as
      `base + constant` landing in a different symbol from `base`. All
      functions that pool on one base are linked; two different bases of one
      section are split, lower base first.
  PO  order against a pool base. A unit-local object (string literal, jump
      table) above a base cannot belong to an earlier unit than the base's,
      one below it cannot belong to a later one. A user of an object at or
      above the base that sits before the base's first user is linked to it;
      a user of a lower object that sits after the base's last user is
      linked to that.
  Z   .sdata2 padding. Inside one unit a 4-byte constant never needs
      padding, so four bytes of padding followed by a 4-byte constant is
      where the next unit's constants start. Constants below that address
      belong to earlier units than constants at or above it: a split.
  A   function alignment. A run of functions that are all aligned to 32
      bytes with zero padding between them was compiled with a different
      alignment setting from its neighbours, so the run starts and ends at
      unit boundaries.

Kinds (class tier: from which class a function belongs to; a class's
functions are assumed to be in one unit when they lie close together):

  C   class members: the functions that appear in exactly one vtable,
      destructors left out, when they lie within CLASS_REACH functions of
      each other.
  CW  constructor: a function that stores a vtable at offset 0 of its first
      argument, linked to the nearest function that appears in that vtable
      alone, within CLASS_REACH.

Tested and not used: PD (a function that names an object directly which a
unit reaches through its pool base).

Tail rule. A unit that ends with `__sinit` (and its thunks) can go on with
out-of-line copies of inline functions. tail_run() extends such a unit over
the functions that follow when they are proven members of a class whose
other code is in the unit (proof kinds M and W; V and S were tested and are
not used). The new end is a lower bound unless a split confirms it.

Self-test (`--selftest`). The sure boundaries are the ends of applied units
that follow a `__sinit` (and its thunks) directly. Each is hidden in a
window of K functions per side that holds no other known boundary, and each
kind is asked where the boundary is. Columns: pinned right, pinned wrong,
true gap excluded without a pin, narrowed, no answer. Two more tables: the
links of each kind that span a known boundary, and the tail rule per proof
kind.

Usage:
    python3 tools/tu_pins.py                      # pins, moved edges, new units
    python3 tools/tu_pins.py --selftest --details # the tables per kind
    python3 tools/tu_pins.py --report             # what stays open and why
    python3 tools/tu_pins.py --tsv units.tsv      # new and changed units
    python3 tools/tu_pins.py --apply              # rewrite config/GLME01/splits.txt
    python3 tools/tu_pins.py --splits FILE ...    # read (and with --apply write) another splits file

After --apply run `python3 configure.py && ninja`, then
`python3 tools/tu_data_ranges.py --apply` for the data ranges (--apply
removes the .rodata/.data/.bss/.sdata/.sbss lines of units whose .text
changed), then build again and run tools/asm_roundtrip.py.
"""

import argparse
import bisect
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tu_boundaries as TB  # noqa: E402
import tu_data_ranges as TD  # noqa: E402
from symtab import ASM_REF_RE, asm_symbol_addr  # noqa: E402
from xrefs import XRefs  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SPLITS = ROOT / "config/GLME01/splits.txt"
hx = TD.hx

POOL_SECTIONS = (".rodata", ".data", ".bss")
CLASS_REACH = 12      # C: members further apart than this many functions are not linked
TAIL_REACH = 12       # tail rule: how far after a `__sinit` unit's end out-of-line inline functions are looked for
ALIGN = 32            # A: function alignment that marks a separately compiled library
ALIGN_MIN_RUN = 16    # A: shortest run of aligned functions that counts


class Link:
    __slots__ = ("lo", "hi", "kind", "why")

    def __init__(self, lo, hi, kind, why):
        self.lo, self.hi, self.kind, self.why = lo, hi, kind, why


class Split:
    """At least one boundary at a gap k with lo < k <= hi (gap k = before function k)."""
    __slots__ = ("lo", "hi", "kind", "why")

    def __init__(self, lo, hi, kind, why):
        self.lo, self.hi, self.kind, self.why = lo, hi, kind, why


class Ctx:
    def __init__(self, splits: Path = SPLITS):
        self.m = TD.Model(splits=splits, head_guard=False)
        m = self.m
        xr = XRefs.load()
        self.prog = TB.Program(m.dol, m.st, xr)
        self.an = TB.Analysis(self.prog, TB.TEXT_START, TB.TEXT_END)
        self.addrs = self.prog.addrs
        self.n = len(self.addrs)
        self.index = self.prog.index
        self.names = self.prog.names
        self.fn = {f.addr: f for f in m.funcs}
        self.is_pad = [self.names[i].startswith("gap_") for i in range(self.n)]
        self.text_end = self.addrs[-1] + self.prog.sizes[-1]
        # applied units
        self.units = [(u["secs"][".text"][0][0], u["secs"][".text"][0][1], u["name"]) for u in m.units
                      if u["secs"][".text"][0][0] >= TB.TEXT_START
                      and not u["name"].startswith("auto/core_")]  # their ends are not file boundaries
        self.unit_edges: Dict[int, str] = {}
        for s, e, name in self.units:
            for a in (s, e):
                k = self.gap_of(a)
                if k is not None:
                    self.unit_edges.setdefault(k, name)
        self.links: Dict[str, List[Link]] = defaultdict(list)
        self.splits: Dict[str, List[Split]] = defaultdict(list)
        self.notes: Dict[str, List[str]] = defaultdict(list)
        self._kind_L()
        self._kind_O()
        self._pool()
        self._kind_P()
        self._kind_PO()
        self._kind_PD()
        self._refs()
        self._vtables()
        self._kind_C()
        self._kind_CW()
        self._kind_Z()
        self._kind_A()

    # -- helpers ----------------------------------------------------------
    def gap_of(self, addr: int) -> Optional[int]:
        """Gap index of a function start address (n = end of .text)."""
        if addr == self.text_end:
            return self.n
        return self.index.get(addr)

    def gap_addr(self, k: int) -> int:
        return self.addrs[k] if k < self.n else self.text_end

    def fname(self, i: int) -> str:
        return self.names[i]

    # -- L: what tu_boundaries.py uses ---------------------------------------
    def _kind_L(self):
        an = self.an
        for lit in an.lits.values():
            if lit.users[0] < lit.users[-1]:
                self.links["L"].append(Link(lit.users[0], lit.users[-1], "L", f"{lit.kind} {lit.section} {hx(lit.addr)}"))
        for iv in an.intervals:
            self.splits["L"].append(Split(iv["lo"] - 1, iv["hi"], "L", TB.Analysis._dup_desc(iv)))
        # padding the linker puts before an aligned function stays with the function before it
        for i in range(1, self.n):
            if self.is_pad[i]:
                self.links["L"].append(Link(i - 1, i, "L", "alignment padding"))

    # -- O: order of the literals ---------------------------------------------
    def _kind_O(self):
        """Units lie in the same order in every section, and a literal (float or double
        constant, string, jump table) is in its user's unit. So when a function uses a
        literal that lies below a literal an earlier function uses, the two functions are
        in one unit: across two units the earlier function's literals would all be lower."""
        by_sec: Dict[str, List] = defaultdict(list)
        for lit in self.an.lits.values():
            by_sec[lit.section].append(lit)
        for sec, lits in sorted(by_sec.items()):
            lits.sort(key=lambda l: l.addr)
            first_above = 1 << 30       # first function that uses a literal above the current one
            for lit in reversed(lits):
                if first_above < lit.users[-1]:
                    self.links["O"].append(Link(first_above, lit.users[-1], "O",
                                                f"{lit.kind} {sec} {hx(lit.addr)} lies below a literal of an earlier function"))
                first_above = min(first_above, lit.users[0])

    # -- pooled addressing ---------------------------------------------------
    def _pool(self):
        """strong[(section, base)] = functions that reach another symbol through the base;
        targets[(section, base)] = those symbols; direct[obj] = functions naming obj itself."""
        m = self.m
        self.strong: Dict[Tuple[str, int], Set[int]] = defaultdict(set)
        self.targets: Dict[Tuple[str, int], Set[int]] = defaultdict(set)
        self.direct: Dict[int, Set[int]] = defaultdict(set)
        for i, a in enumerate(self.addrs):
            for ac in m.access[a]:
                if ac.mode == "call":
                    continue
                o, ob = m.obj_at(ac.addr), m.obj_at(ac.base)
                if o is None or ob is None:
                    continue
                if ob is o:
                    if o.section in POOL_SECTIONS:
                        self.direct[o.addr].add(i)
                    continue
                if ob.section not in POOL_SECTIONS or o.section != ob.section:
                    continue
                lo, hi = m.sec_range[o.section]
                if not (lo <= ac.addr < hi):
                    continue
                if ac.mode == "addr" and ac.addr == m.obj_end(ob) and m.next_obj(ob) is o:
                    continue  # may be an end pointer (&array[N]) of the base object
                self.strong[(ob.section, ob.addr)].add(i)
                self.targets[(ob.section, ob.addr)].add(o.addr)

    def _kind_P(self):
        """Links between the users of one base, splits between neighbouring bases.

        A base whose users enclose the users of another base of the same
        section is not a pool base (it is one array that symbols.txt holds as
        two symbols and that several units index with a constant): it is set
        aside and reported."""
        self.bad_bases: Dict[Tuple[str, int], str] = {}
        for sec in POOL_SECTIONS:
            bs = sorted((b, sorted(us)) for (s, b), us in self.strong.items() if s == sec)
            for b, us in bs:
                inner = [hx(b2) for b2, u2 in bs if b2 != b and us[0] < u2[0] and u2[-1] < us[-1]]
                if inner:
                    self.bad_bases[(sec, b)] = f"users {hx(self.addrs[us[0]])}..{hx(self.addrs[us[-1]])} enclose the users of base(s) {', '.join(inner[:4])}"
            good = [(b, us) for b, us in bs if (sec, b) not in self.bad_bases]
            for b, us in good:
                if us[0] < us[-1]:
                    self.links["P"].append(Link(us[0], us[-1], "P", f"pool base {sec} {hx(b)}"))
            for (b1, u1), (b2, u2) in zip(good, good[1:]):
                if u1[-1] < u2[0]:
                    self.splits["P"].append(Split(u1[-1], u2[0], "P", f"pool bases {sec} {hx(b1)} / {hx(b2)}"))
                else:
                    self.notes["P"].append(f"bases {sec} {hx(b1)} and {hx(b2)}: users overlap in .text")
        self.good_bases = {k: sorted(v) for k, v in self.strong.items() if k not in self.bad_bases}

    def _kind_PO(self):
        """Unit-local literals of a pool section against the bases of that section."""
        an = self.an
        by_sec: Dict[str, List] = defaultdict(list)
        for lit in an.lits.values():
            if lit.section in POOL_SECTIONS and lit.kind in ("string", "jumptable"):
                by_sec[lit.section].append(lit)
        self.po_below = 0   # literal below a base, used after the base's first user (must not happen)
        for (sec, b), us in sorted(self.good_bases.items()):
            f0, f1 = us[0], us[-1]
            for lit in by_sec.get(sec, ()):
                if lit.addr >= b:
                    early = [u for u in lit.users if u < f0]
                    if early:
                        self.links["PO"].append(Link(min(early), f0, "PO", f"{lit.kind} {hx(lit.addr)} above base {sec} {hx(b)}"))
                else:
                    late = [u for u in lit.users if u > f1]
                    if late:
                        self.links["PO"].append(Link(f1, max(late), "PO", f"{lit.kind} {hx(lit.addr)} below base {sec} {hx(b)}"))
                    if any(u >= f0 for u in lit.users):
                        self.po_below += 1

    def _kind_PD(self):
        for (sec, b), us in sorted(self.good_bases.items()):
            for t in sorted(self.targets[(sec, b)]):
                for i in sorted(self.direct.get(t, ())):
                    if i < us[0]:
                        self.links["PD"].append(Link(i, us[0], "PD", f"names {hx(t)}, pooled on {sec} {hx(b)}"))
                    elif i > us[-1]:
                        self.links["PD"].append(Link(us[-1], i, "PD", f"names {hx(t)}, pooled on {sec} {hx(b)}"))

    # -- vtables ------------------------------------------------------------
    def _vtables(self):
        m = self.m
        self.vt: Dict[int, List[int]] = {}        # vtable address -> member function indexes
        self.vt_name: Dict[int, str] = {}
        self.in_vt: Dict[int, Set[int]] = defaultdict(set)
        for o in m.objs:
            if not o.name.startswith("__vt__") or o.section != ".data":
                continue
            members = []
            for a in range(o.addr, m.obj_end(o), 4):
                w = m.dol.u32(a)
                i = self.index.get(w) if w else None
                if i is not None:
                    members.append(i)
                    self.in_vt[i].add(o.addr)
            self.vt[o.addr] = members
            self.vt_name[o.addr] = o.name
        thunk = self.prog.thunk_target
        self.own: Dict[int, List[int]] = {}
        for v, members in self.vt.items():
            own = sorted({i for i in members if len(self.in_vt[i]) == 1})
            self.own[v] = own
        self.is_dtor = [bool(re.search(r"(^__dt__|_Dtor(Thunk)?$|Dtor$)", nm)) for nm in self.names]
        self.thunks = thunk
        # functions whose code forms the address of a vtable
        self.vt_users: Dict[int, Set[int]] = defaultdict(set)
        for i, a in enumerate(self.addrs):
            for ac in m.access[a]:
                if ac.mode == "call":
                    continue
                o = m.obj_at(ac.addr)
                if o is not None and o.addr in self.vt:
                    self.vt_users[o.addr].add(i)

    def _kind_C(self):
        for v, own in sorted(self.own.items()):
            mem = [i for i in own if not self.is_dtor[i]]
            for a, b in zip(mem, mem[1:]):
                if b - a <= CLASS_REACH:
                    self.links["C"].append(Link(a, b, "C", f"members of {self.vt_name[v]}"))

    # -- who refers to a function -------------------------------------------------
    def _refs(self):
        """code_refs[i]: functions whose code calls function i or forms its address.
        data_refs[i]: data objects that hold its address."""
        name_idx = {self.names[i]: i for i in range(self.n)}
        self.code_refs: Dict[int, Set[int]] = defaultdict(set)
        self.data_refs: Dict[int, Set[int]] = defaultdict(set)
        for i, a in enumerate(self.addrs):
            for ins in self.fn[a].insns:
                if ins.mn in ("bl", "b") and ins.ops:
                    t = name_idx.get(ins.ops[0])
                    if t is not None and t != i:
                        self.code_refs[t].add(i)
                    continue
                for op in ins.ops[1:]:
                    mm = ASM_REF_RE.match(op)
                    if mm and mm.group("rel") in ("l", "sda21"):
                        t = name_idx.get(mm.group("sym").strip('"'))
                        if t is not None and t != i:
                            self.code_refs[t].add(i)
        m = self.m
        for o in m.objs:
            if o.section not in (".data", ".rodata", ".sdata"):
                continue
            for a in range((o.addr + 3) & ~3, m.obj_end(o) - 3, 4):
                w = m.dol.u32(a)
                if w and w in self.index:
                    self.data_refs[self.index[w]].add(o.addr)

    def called_before(self, i: int, before: int) -> bool:
        """Function i is called (or has its address formed) by code that lies before gap
        `before`. If `before` is a true boundary at or before the start of the unit that
        could hold i as an out-of-line copy of an inline function, i is not such a copy:
        the linker keeps the copy of the first unit that refers to the function."""
        return any(h < before for h in self.code_refs.get(i, ()))

    def _kind_CW(self):
        """Constructors: a function that stores a vtable at offset 0 of its own first argument
        and does not test that argument against null first. The last vtable stored there is
        its own class's (base constructors store theirs before). Linked to that vtable's
        members when they are within CLASS_REACH. A function that tests the argument first
        and then stores a vtable is a destructor of that vtable's class."""
        vt_addr = set(self.vt)
        self.ctor_of: Dict[int, int] = {}
        self.dtor_of: Dict[int, int] = {}
        sym_addr = self.m.sym_addr
        for i, a in enumerate(self.addrs):
            this, reg_vt, stores, nullcheck = {"r3"}, {}, [], False
            slots: Set[str] = set()      # stack slots that hold the first argument
            for ins in self.fn[a].insns:
                mn, ops = ins.mn, ins.ops
                if mn in ("stw", "lwz") and len(ops) == 2 and ops[1].endswith("(r1)"):
                    if mn == "stw":
                        if ops[0] in this:
                            slots.add(ops[1])
                        else:
                            slots.discard(ops[1])
                    else:
                        if ops[1] in slots:
                            this.add(ops[0])
                        else:
                            this.discard(ops[0])
                        reg_vt.pop(ops[0], None)
                    continue
                if mn == "addi" and len(ops) == 3 and ops[2] in ("0", "0x0"):
                    mn, ops = "mr", ops[:2]
                if mn in ("bl", "bctrl", "blrl"):
                    for r in TD.VOLATILE:
                        this.discard(r)
                        reg_vt.pop(r, None)
                    continue
                if not ops:
                    continue
                dst = ops[0]
                if mn in ("mr", "mr.") and len(ops) == 2:
                    if mn == "mr." and ops[1] in this:
                        nullcheck = nullcheck or not stores
                    if ops[1] in this:
                        this.add(dst)
                    else:
                        this.discard(dst)
                    if ops[1] in reg_vt:
                        reg_vt[dst] = reg_vt[ops[1]]
                    else:
                        reg_vt.pop(dst, None)
                    continue
                if mn in ("cmplwi", "cmpwi") and len(ops) >= 2 and ops[-2] in this and ops[-1] in ("0", "0x0"):
                    nullcheck = nullcheck or not stores
                    continue
                if mn == "addi" and len(ops) == 3:
                    mm = ASM_REF_RE.match(ops[2])
                    v = asm_symbol_addr(mm.group("sym"), sym_addr) if mm and mm.group("rel") == "l" else None
                    this.discard(dst)
                    if v in vt_addr:
                        reg_vt[dst] = v
                    else:
                        reg_vt.pop(dst, None)
                    continue
                if mn == "stw" and len(ops) == 2:
                    mo = TD.OFF_RE.match(ops[1])
                    if mo and dst in reg_vt and mo.group("reg") in this and int(mo.group("off"), 0) == 0:
                        stores.append(reg_vt[dst])
                    continue
                if mn.startswith(("cmp", "b", "st", "mt")):
                    continue
                this.discard(dst)
                reg_vt.pop(dst, None)
            if not stores:
                continue
            if nullcheck:
                self.dtor_of[i] = stores[0]
            else:
                self.ctor_of[i] = stores[-1]
        for i, v in sorted(self.ctor_of.items()):
            mem = [j for j in self.own.get(v, ()) if not self.is_dtor[j] and j != i]
            near = [j for j in mem if abs(j - i) <= CLASS_REACH]
            if near:
                j = min(near, key=lambda j: abs(j - i))
                self.links["CW"].append(Link(min(i, j), max(i, j), "CW", f"constructor of {self.vt_name[v]} and its members"))

    # -- Z: padding in .sdata2 -------------------------------------------------
    def _kind_Z(self):
        m, an = self.m, self.an
        objs = [o for o in m.objs if o.section == ".sdata2"]
        lits = sorted((l for l in an.lits.values() if l.section == ".sdata2"), key=lambda l: l.addr)
        la = [l.addr for l in lits]
        pre_max, suf_min = [], [0] * (len(lits) + 1)
        cur = -1
        for l in lits:
            cur = max(cur, l.users[-1])
            pre_max.append(cur)
        cur = 1 << 30
        suf_min[len(lits)] = cur
        for j in range(len(lits) - 1, -1, -1):
            cur = min(cur, lits[j].users[0])
            suf_min[j] = cur

        def four_byte(o) -> bool:
            mns = self.prog.fp_access.get(o.addr, set())
            return bool(mns) and all(TB.FLOAD.get(x) == 4 for x in mns)

        self.z_cuts: List[int] = []
        self.z_conflicts = 0
        for o, nx in zip(objs, objs[1:]):
            if nx.addr % 8 or not four_byte(nx):
                continue
            # o ends 4 bytes before nx: either a gap, or a 4-byte constant that symbols.txt holds as 8 bytes
            end = o.addr + o.size
            padded = (end == nx.addr - 4) or (end == nx.addr and o.size == 8 and four_byte(o)
                                              and m.dol.read(o.addr + 4, 4) == b"\0\0\0\0")
            if not padded:
                continue
            j = bisect.bisect_left(la, nx.addr)
            if j == 0 or j >= len(lits):
                continue
            lo, hi = pre_max[j - 1], suf_min[j]
            self.z_cuts.append(nx.addr)
            if lo >= hi:
                self.z_conflicts += 1
                self.notes["Z"].append(f".sdata2 {hx(nx.addr)}: a constant below is used at {hx(self.addrs[lo])}, "
                                       f"one above at {hx(self.addrs[hi])}")
                continue
            self.splits["Z"].append(Split(lo, hi, "Z", f"padding before 4-byte constant .sdata2 {hx(nx.addr)}"))

    # -- A: function alignment ---------------------------------------------------
    def _kind_A(self):
        """Runs of real functions that all start on an ALIGN boundary, with padding between them."""
        self.align_runs: List[Tuple[int, int]] = []
        real = [i for i in range(self.n) if not self.is_pad[i]]
        run: List[int] = []

        def close():
            if len(run) >= ALIGN_MIN_RUN and any(self.is_pad[i] for i in range(run[0], run[-1])):
                self.align_runs.append((run[0], run[-1]))

        for pos, i in enumerate(real):
            ok = self.addrs[i] % ALIGN == 0
            if not ok and run:
                # a fragment that follows its function without padding (unreachable tail code) stays in the run
                prev = real[pos - 1]
                if prev == i - 1 and self.prog.sizes[i] <= 8:
                    continue
            if ok:
                run.append(i)
            else:
                close()
                run = []
        close()
        # merge runs separated only by such fragments is already handled; emit pins
        for a, b in self.align_runs:
            end = b + 1
            while end < self.n and (self.is_pad[end] or (self.addrs[end] % ALIGN and self.prog.sizes[end] <= 8
                                                         and self.addrs[end] == self.addrs[end - 1] + self.prog.sizes[end - 1]
                                                         and end + 1 < self.n and self.is_pad[end + 1])):
                end += 1
            self.splits["A"].append(Split(a - 1, a, "A", f"first function aligned to {ALIGN} with padding before it"))
            self.splits["A"].append(Split(end - 1, end, "A", f"last function of the run aligned to {ALIGN}"))
            self.links["A"].append(Link(a, end - 1, "A-run", "inside the aligned run (not a link; listed for the report)"))

    # -- sure boundaries for the self-test ---------------------------------------
    def sure_boundaries(self) -> Dict[int, str]:
        """gap -> how it is known. Ends of applied units that follow a `__sinit` directly
        or after its thunks only."""
        out = {}
        for s, (k, nlit, nthunk) in self.an.tail_info.items():
            if self.names[s] == "__init_cpp_exceptions" or k not in self.unit_edges:
                continue
            if nlit == 0 and k - s - 1 == nthunk:
                out[k] = "sinit" if nthunk == 0 else "sinit+thunks"
        return out


def covered(links: List[Link], n: int) -> List[bool]:
    """cov[k]: gap k is spanned by a link."""
    diff = [0] * (n + 2)
    for l in links:
        if l.lo < l.hi:
            diff[l.lo + 1] += 1
            diff[l.hi + 1] -= 1
    cov, c = [False] * (n + 1), 0
    for k in range(n + 1):
        c += diff[k]
        cov[k] = c > 0
    return cov


# -- self-test ------------------------------------------------------------------
def selftest_rows(ctx: Ctx, kinds: Tuple[str, ...], K: int, sure: Dict[int, str], detail: Optional[List[str]] = None,
                  moved: Optional[Dict[int, int]] = None):
    links = [l for k in kinds for l in ctx.links.get(k, ()) if l.kind != "A-run"]
    splits = [s for k in kinds for s in ctx.splits.get(k, ())]
    cov = covered(links, ctx.n)
    moved = moved or {}
    known = sorted({moved.get(k, k) for k in set(ctx.an.boundaries) | set(ctx.unit_edges)})
    sure = {moved.get(k, k): v for k, v in sure.items()}
    res = Counter()
    for t in sorted(sure):
        j = bisect.bisect_left(known, t)
        prev = known[j - 1] if j > 0 else 0
        nxt = known[j + 1] if j + 1 < len(known) and known[j] == t else (known[j] if j < len(known) and known[j] != t else ctx.n)
        lo, hi = max(t - K + 1, prev + 1), min(t + K - 1, nxt - 1)
        win = list(range(lo, hi + 1))
        if len(win) < 2:
            res["window too small"] += 1
            continue
        cand = [k for k in win if not cov[k]]
        for s in splits:
            if lo - 1 <= s.lo and s.hi <= hi:
                cand = [k for k in cand if s.lo < k <= s.hi]
        if len(cand) == len(win):
            res["no answer"] += 1
        elif len(cand) == 1:
            if cand[0] == t:
                res["pinned right"] += 1
            else:
                res["pinned wrong"] += 1
                if detail is not None:
                    detail.append(f"  {'+'.join(kinds)} K={K}: true {hx(ctx.gap_addr(t))} ({sure[t]}), pinned {hx(ctx.gap_addr(cand[0]))} "
                                  f"({ctx.fname(min(cand[0], ctx.n - 1))})")
        elif t not in cand:
            res["true gap excluded"] += 1
            if detail is not None:
                detail.append(f"  {'+'.join(kinds)} K={K}: true {hx(ctx.gap_addr(t))} ({sure[t]}) excluded; left "
                              f"{[hx(ctx.gap_addr(k)) for k in cand]}")
        else:
            res["narrowed"] += 1
    return res


SELFTEST_SETS = (("L",), ("O",), ("P",), ("PO",), ("PD",), ("C",), ("CW",), ("Z",), ("L", "O", "P", "PO"),
                 ("L", "O", "P", "PO", "Z"), ("L", "O", "P", "PO", "C", "CW"), ("L", "O", "P", "PO", "C", "CW", "Z"))


def selftest(ctx: Ctx, details: bool) -> List[str]:
    sure = ctx.sure_boundaries()
    out = [f"sure boundaries: {len(sure)} ({dict(Counter(sure.values()))})"]
    head = f"{'kind':<18} {'K':>2} {'windows':>7} {'right':>6} {'wrong':>6} {'excluded':>9} {'narrowed':>9} {'no answer':>10}"
    moves = {m["old"]: m["new"] for m in solve(ctx).moves if m["kind"] in ("tail", "link")}
    for title, moved in (("each sure boundary hidden in a window of K functions per side:", None),
                         (f"the same after the {len(moves)} tail and pool-base moves of this tool "
                          "(class kinds and the combinations only):", moves)):
        out += ["", title, head]
        det: List[str] = []
        for kinds in SELFTEST_SETS:
            if moved is not None and not (set(kinds) & set(CLASS_LINKS)):
                continue
            for K in (2, 4, 8):
                r = selftest_rows(ctx, kinds, K, sure, det if details else None, moved)
                tot = sum(v for k, v in r.items() if k != "window too small")
                out.append(f"{'+'.join(kinds):<18} {K:>2} {tot:>7} {r['pinned right']:>6} {r['pinned wrong']:>6} "
                           f"{r['true gap excluded']:>9} {r['narrowed']:>9} {r['no answer']:>10}")
        if details:
            out += ["", "pins and exclusions that disagree with the sure boundary:"] + sorted(set(det))
    return out


# -- pins, tails, units --------------------------------------------------------------
TIER1_LINKS = ("L", "O", "P", "PO")
CLASS_LINKS = ("C", "CW")
SPLIT_KINDS = ("L", "P", "Z", "A")


class Pin:
    __slots__ = ("gap", "tier", "why")

    def __init__(self, gap, tier, why):
        self.gap, self.tier, self.why = gap, tier, [why]


class Result:
    def __init__(self):
        self.pins: Dict[int, Pin] = {}
        self.moves: List[dict] = []         # applied-unit edges that move
        self.suspects: List[str] = []       # possible tails that are not moved
        self.conflicts: List[str] = []
        self.unsat: List[Tuple[Split, List[int]]] = []
        self.segments: List[dict] = []


def tail_run(ctx: Ctx, t: int, a0: int, s_idx: Optional[int], stop: int,
             kinds: Tuple[str, ...] = ("M", "W")) -> List[Tuple[int, str]]:
    """Functions from gap t on that belong to the unit before it (which starts at gap a0
    and whose `__sinit` is function s_idx): out-of-line copies of inline functions, which
    the compiler emits after `__sinit` and the thunks.

    The window is the TAIL_REACH functions after the last proven one (at first: from t
    on), cut at gap `stop`. A function of the window is *proven* to belong to the unit
    before when
      V  it stores a vtable (destructor) or appears in exactly one vtable, and outside the
         window that vtable's address is formed only by code of the unit, at least once,
         and the functions that appear in that vtable alone all lie in the unit; or
      M  it appears in exactly one vtable, the other functions that appear in that vtable
         alone all lie in the unit (at least one before the `__sinit` that is neither a
         thunk nor a destructor), and no code outside the unit and the window calls it; or
      W  as M, but in place of another member the vtable's constructor (a function that
         stores this vtable last through its first argument) lies in the unit before the
         `__sinit`; or
      S  the unit's `__sinit` refers to it (constructor or destructor of a static object)
         and no code outside the unit and the window and no data does.
    The run is everything from t to the last proven function: a unit's code is
    contiguous, so the functions in between go with it."""
    def in_a(x):
        return a0 <= x < t

    proofs: Dict[int, str] = {}
    end = min(t + TAIL_REACH, stop, ctx.n)
    while True:
        def in_w(x):
            return t <= x < end

        for j in range(t, end):
            if j in proofs:
                continue
            vts = ctx.in_vt.get(j, ())
            v = next(iter(vts)) if len(vts) == 1 else ctx.dtor_of.get(j) if not vts else None
            refs = ctx.code_refs.get(j, set())
            if v is not None:
                users = [x for x in ctx.vt_users.get(v, ()) if not in_w(x)]
                own = [x for x in ctx.own.get(v, ()) if not in_w(x)]
                if "V" in kinds and users and all(in_a(x) for x in users) and all(in_a(x) for x in own):
                    proofs[j] = (f"V: {'stores' if ctx.dtor_of.get(j) == v else 'member of'} {ctx.vt_name[v]}, which "
                                 f"only this unit otherwise uses ({ctx.fname(min(users))})")
                    continue
                body = [x for x in own if x not in ctx.thunks and not ctx.is_dtor[x] and (s_idx is None or x < s_idx)]
                if "M" in kinds and len(vts) == 1 and body and all(in_a(x) for x in own) \
                        and all(in_a(x) or in_w(x) for x in refs):
                    proofs[j] = (f"M: member of {ctx.vt_name[v]} alone, whose other members are all in this unit "
                                 f"({ctx.fname(body[0])} ..)")
                    continue
                ctors = [c for c, cv in ctx.ctor_of.items() if cv == v and in_a(c) and (s_idx is None or c < s_idx)]
                if "W" in kinds and len(vts) == 1 and ctors and all(in_a(x) for x in own) \
                        and all(in_a(x) or in_w(x) for x in refs):
                    proofs[j] = (f"W: member of {ctx.vt_name[v]} alone, whose constructor {ctx.fname(ctors[0])} "
                                 f"and other members are in this unit")
                    continue
            if "S" in kinds and s_idx is not None and s_idx in refs and all(in_a(x) or in_w(x) for x in refs) \
                    and not ctx.data_refs.get(j):
                proofs[j] = f"S: referred to by {ctx.fname(s_idx)} and by nothing outside the unit"
        if not proofs:
            return []
        grown = min(max(proofs) + 1 + TAIL_REACH, stop, ctx.n)
        if grown <= end:
            break
        end = grown
    last = max(proofs)
    return [(j, proofs.get(j, "lies before a proven function")) for j in range(t, last + 1)]


TAIL_KINDS = ("M", "W")


class Known:
    """The boundaries that are already there: edges of applied units, and the sure
    boundaries of tu_boundaries.py that lie outside applied units."""

    def __init__(self, ctx: Ctx):
        self.ctx = ctx
        self.unit_by_start = {ctx.gap_of(s): (ctx.gap_of(e), name) for s, e, name in ctx.units}
        self.starts = sorted(self.unit_by_start)
        self.pins: Dict[int, Pin] = {}
        for k, name in ctx.unit_edges.items():
            self.pins[k] = Pin(k, "applied", f"edge of applied unit {name}")
        # units dtk finds by itself (they are not in splits.txt)
        self.dtk_units = {}
        for (lo, hi), name in ctx.an.existing.items():
            a, b = ctx.gap_of(lo), ctx.gap_of(hi)
            if a is not None and b is not None and a not in self.unit_by_start:
                self.dtk_units[a] = (b, name)
                self.unit_by_start[a] = (b, "dtk:" + name)
                for q in (a, b):
                    self.pins.setdefault(q, Pin(q, "applied", f"edge of dtk unit {name}"))
        self.starts = sorted(self.unit_by_start)
        sinit_end = {k for k, _a, _b in ctx.an.tail_info.values()}
        self.hand_moved: Dict[int, int] = {}     # `__sinit` end -> start of the applied unit after it
        for k, b in sorted(ctx.an.boundaries.items()):
            if b["conf"] == "high" and k not in self.pins and self.unit_at(k) is None:
                nxt = min((q for q in self.starts if q > k), default=None)
                if k in sinit_end and nxt is not None and nxt - k <= TAIL_REACH and nxt in ctx.unit_edges:
                    # the unit after this `__sinit` end was moved forward by hand earlier and the
                    # functions in between were left unsplit: they are the tail, not a unit
                    self.hand_moved[k] = nxt
                    continue
                self.pins[k] = Pin(k, "sure", "; ".join(b["why"][:2]))
        self.t1 = [l for k in TIER1_LINKS for l in ctx.links.get(k, ())]
        self.cov1 = covered(self.t1, ctx.n)
        self.cov2 = covered(self.t1 + [l for k in CLASS_LINKS for l in ctx.links.get(k, ())], ctx.n)
        self.splits = [s for k in SPLIT_KINDS for s in ctx.splits.get(k, ())]

    def unit_at(self, i: int) -> Optional[Tuple[int, int]]:
        j = bisect.bisect_right(self.starts, i) - 1
        if j >= 0 and i < self.unit_by_start[self.starts[j]][0]:
            return self.starts[j], self.unit_by_start[self.starts[j]][0]
        return None

    def unit_start_of(self, s_idx: int) -> int:
        """Start of the unit that holds `__sinit` s_idx: the applied unit's start, or, where
        nothing is applied, the first function that literal, pool and class links tie to
        it (the unit may start earlier; this is the part that is known)."""
        u = self.unit_at(s_idx)
        if u is not None:
            return u[0]
        a = s_idx
        while a > 0 and self.cov2[a] and a not in self.pins:
            a -= 1
        return a

    def tails(self, kinds: Tuple[str, ...], start_at: Optional[Dict[int, int]] = None):
        """For every `__sinit` unit end: (k, a0, hand, run, bad).
        k: the end tu_boundaries.py found; hand: where the applied unit ends when that is
        later (moved by hand earlier), else None; run: tail_run's answer; bad: evidence the
        run contradicts."""
        ctx, n = self.ctx, self.ctx.n
        edges = sorted(self.pins)
        for s_idx, (k, _nlit, _nthunk) in sorted(ctx.an.tail_info.items()):
            if k >= n:
                continue
            u = self.unit_at(s_idx)
            a0 = self.unit_start_of(s_idx)
            if u is not None and k < u[1]:
                if any(u[0] <= s2 < u[1] and s2 > s_idx for s2 in ctx.an.tail_info):
                    continue    # a unit with more than one `__sinit`
                yield k, a0, u[1], tail_run(ctx, k, a0, s_idx, n, kinds), []
                continue
            if k in self.hand_moved:
                yield k, a0, self.hand_moved[k], tail_run(ctx, k, a0, s_idx, n, kinds), []
                continue
            if k not in self.pins:
                continue
            start = (start_at or {}).get(k, k)
            run = tail_run(ctx, start, a0, s_idx, n, kinds)
            bad: List[str] = []
            if run:
                new = run[-1][0] + 1
                j = bisect.bisect_right(edges, k)
                if j < len(edges) and edges[j] < new:
                    bad.append(f"runs past the next boundary {hx(ctx.gap_addr(edges[j]))}")
                bad += [f"{l.kind} link {ctx.fname(l.lo)}..{ctx.fname(l.hi)} ({l.why})" for l in self.t1
                        if k <= l.lo < new <= l.hi]
                bad += [f"split {s.kind} ({s.why})" for s in self.splits if s.lo < k <= s.hi < new
                        and not any(s.lo < q <= s.hi for q in self.pins if q != k)]
            yield k, a0, None, run, bad


def tail_selftest(ctx: Ctx) -> List[str]:
    kn = Known(ctx)
    out = ["tail rule, per proof kind. On the unit ends that were moved by hand earlier: same / short / long",
           "against the applied end. On the other `__sinit` unit ends: moved and not contradicted / contradicted",
           "by literal, pool or padding evidence or by the next boundary / not moved.",
           "",
           f"{'kinds':<9} {'same':>5} {'short':>6} {'long':>5} {'moved':>6} {'contradicted':>13} {'not moved':>10}"]
    notes = []
    for kinds in (("V",), ("M",), ("W",), ("S",), ("M", "W"), ("V", "M", "W", "S")):
        c = Counter()
        for k, a0, hand, run, bad in kn.tails(kinds):
            got = run[-1][0] + 1 if run else k
            if hand is not None:
                c["same" if got == hand else "short" if got < hand else "long"] += 1
            elif not run:
                c["none"] += 1
            elif bad:
                c["bad"] += 1
                notes.append(f"  {'+'.join(kinds)}: {hx(ctx.gap_addr(k))} -> {hx(ctx.gap_addr(got))} contradicted: {bad[0]}")
            else:
                c["moved"] += 1
        out.append(f"{'+'.join(kinds):<9} {c['same']:>5} {c['short']:>6} {c['long']:>5} {c['moved']:>6} {c['bad']:>13} {c['none']:>10}")
    return out + [""] + notes


def link_crossings(ctx: Ctx) -> List[str]:
    """A link that spans a known boundary is a wrong link (or a wrong boundary)."""
    kn = Known(ctx)
    edges = sorted(kn.pins)
    out = ["links that span a known boundary (edges of applied units and sure boundaries):",
           f"{'kind':<5} {'links':>6} {'spanning':>9}"]
    notes = []
    for kind in ("L", "O", "P", "PO", "PD", "C", "CW"):
        ls = ctx.links.get(kind, [])
        bad = [l for l in ls if bisect.bisect_right(edges, l.hi) > bisect.bisect_right(edges, l.lo)]
        out.append(f"{kind:<5} {len(ls):>6} {len(bad):>9}")
        if kind != "PD":
            for l in bad:
                j = bisect.bisect_right(edges, l.lo)
                notes.append(f"  {kind}: {ctx.fname(l.lo)} .. {ctx.fname(l.hi)} ({l.why}) spans "
                             f"{', '.join(hx(ctx.gap_addr(q)) for q in edges[j:bisect.bisect_right(edges, l.hi)][:3])}")
    return out + [""] + notes


def solve(ctx: Ctx, use_class: bool = True) -> Result:
    res = Result()
    n = ctx.n
    kn = Known(ctx)
    res.pins = kn.pins
    t1, splits, unit_at = kn.t1, kn.splits, kn.unit_at
    unit_by_start = kn.unit_by_start
    sinit_end = {k: s for s, (k, nlit, nthunk) in ctx.an.tail_info.items()}

    # 2. literal and pool links that span a boundary: the boundary is early (or the link is wrong)
    edges = sorted(res.pins)
    moved: Dict[int, dict] = {}
    for l in t1:
        j = bisect.bisect_right(edges, l.lo)
        while j < len(edges) and edges[j] <= l.hi:
            k = edges[j]
            j += 1
            u = unit_at(k - 1) if k else None
            if k in sinit_end and l.kind in ("P", "PO") and u is not None and l.lo >= u[0]:
                m = moved.setdefault(k, dict(old=k, new=k, why=[], kind="link", a0=u[0]))
                m["new"] = max(m["new"], l.hi + 1)
                m["why"].append(f"{l.why} is used on both sides ({ctx.fname(l.lo)} .. {ctx.fname(l.hi)})")
            else:
                res.conflicts.append(f"{l.kind} link {hx(ctx.addrs[l.lo])}..{hx(ctx.addrs[l.hi])} ({l.why}) crosses "
                                     f"{hx(ctx.gap_addr(k))} ({res.pins[k].why[0]})")
    # 3. out-of-line inline functions after `__sinit`
    res.tail_test = []
    for k, a0, hand, run, bad in kn.tails(TAIL_KINDS, {k: m["new"] for k, m in moved.items()}):
        got = run[-1][0] + 1 if run else k
        if hand is not None:
            res.tail_test.append((k, hand, got))
            continue
        if not run:
            continue
        if bad:
            res.conflicts.append(f"move {hx(ctx.gap_addr(k))} -> {hx(ctx.gap_addr(got))} not applied: " + "; ".join(bad[:3]))
            continue
        m = moved.setdefault(k, dict(old=k, new=k, why=[], kind="tail", a0=a0))
        m["new"] = got
        m["why"] += [f"{ctx.fname(j)}: {w}" for j, w in run]
    for k, a0, hand, run, bad in kn.tails(("V", "M", "W", "S")):
        got = run[-1][0] + 1 if run else k
        end_now = hand if hand is not None else moved[k]["new"] if k in moved else k
        if got > end_now:
            res.suspects.append(f"{hx(ctx.gap_addr(end_now))} -> {hx(ctx.gap_addr(got))}"
                                + (" (contradicted: " + bad[0] + ")" if bad else "") + ": "
                                + "; ".join(f"{ctx.fname(j)} ({w.split(':')[0]})" for j, w in run if j >= end_now)[:300])
    tail_links: List[Link] = []
    for k, m in sorted(moved.items()):
        res.moves.append(m)
        tail_links.append(Link(m["old"] - 1, m["new"] - 1, "T", "tail of the unit before"))
        old = res.pins.pop(m["old"])
        if m["new"] in res.pins:
            m["merged"] = True
            continue
        p = Pin(m["new"], "tail" if m["kind"] == "tail" else "pool", old.why[0])
        p.why = [f"moved from {hx(ctx.gap_addr(m['old']))}: " + "; ".join(m["why"][:3])]
        res.pins[m["new"]] = p
    t1 = t1 + tail_links
    t2 = t1 + [l for k in CLASS_LINKS for l in ctx.links.get(k, ())]
    cov1, cov2 = covered(t1, n), covered(t2, n)
    res.cov2 = cov2 if use_class else cov1
    # is the new position exact? only when a split leaves no other gap for the boundary
    for m in res.moves:
        m["exact"] = any(s.lo < m["new"] <= s.hi and not any(not cov1[q] for q in range(s.lo + 1, s.hi + 1) if q != m["new"])
                         for s in splits)
        if not m["exact"] and not m.get("merged"):
            res.pins[m["new"]].why[0] += " (a lower bound: the functions that follow may belong to the unit before too)"

    # 4. edges of applied units that were only medium: do class links leave one candidate?
    res.medium = []
    if True:
        for k in sorted(ctx.unit_edges):
            b = ctx.an.boundaries.get(k)
            if not b or b["conf"] != "medium" or k not in res.pins:
                continue
            lo, hi = b["cands"][0], b["cands"][-1]
            r1 = [q for q in range(lo, hi + 1) if not cov1[q]]
            r2 = [q for q in r1 if not cov2[q]] if use_class else r1
            why = "; ".join(f"{l.kind} {ctx.fname(l.lo)}..{ctx.fname(l.hi)} ({l.why})" for l in t2
                            if l.kind in CLASS_LINKS and any(l.lo < q <= l.hi for q in r1))
            if r2 == [k]:
                state = "one candidate" if len(r1) == 1 else "confirmed by class links"
            elif len(r2) == 1 and r2[0] not in res.pins:
                state = "moved"
                old = res.pins.pop(k)
                p = Pin(r2[0], "class", f"moved from {hx(ctx.gap_addr(k))}: {old.why[0]}; class links exclude it: {why}")
                res.pins[r2[0]] = p
                res.moves.append(dict(old=k, new=r2[0], why=[why], kind="class", a0=None, exact=True))
            elif not r2:
                state = "disputed"
                res.conflicts.append(f"class links span the medium edge {hx(ctx.gap_addr(k))} and every other candidate: {why}")
            else:
                state = "open"
            res.medium.append((k, len(r1), [q for q in r2], state))

    # 5. splits with one possible gap
    covk = {kind: covered([l for l in t2 if l.kind == kind], n) for kind in TIER1_LINKS + CLASS_LINKS + ("T",)}

    def spanned_by(gaps: List[int]) -> str:
        return "+".join(kind for kind in covk if any(covk[kind][q] for q in gaps))

    for tier, cov in (("pinned", cov1), ("class", cov2)):
        if tier == "class" and not use_class:
            break
        changed = True
        while changed:
            changed = False
            pl = sorted(res.pins)
            for sp in splits:
                j = bisect.bisect_right(pl, sp.lo)
                if j < len(pl) and pl[j] <= sp.hi:
                    continue
                cands = [k for k in range(sp.lo + 1, sp.hi + 1) if not cov[k]]
                if len(cands) == 1:
                    k = cands[0]
                    others = [q for q in range(sp.lo + 1, sp.hi + 1) if q != k]
                    res.pins[k] = Pin(k, tier, f"{sp.kind}: {sp.why}"
                                      + (f"; the other {len(others)} gap(s) are spanned by {spanned_by(others)} links"
                                         if others else ""))
                    bisect.insort(pl, k)
                    changed = True
    # more evidence for pins that exist
    pl = sorted(res.pins)
    for sp in splits:
        j = bisect.bisect_right(pl, sp.lo)
        inside = []
        while j < len(pl) and pl[j] <= sp.hi:
            inside.append(pl[j])
            j += 1
        if len(inside) == 1:
            w = res.pins[inside[0]].why
            d = f"{sp.kind}: {sp.why}"
            if not any(d in x for x in w) and len(w) < 3:
                w.append(d)
        elif not inside:
            cov = cov2 if use_class else cov1
            res.unsat.append((sp, [k for k in range(sp.lo + 1, sp.hi + 1) if not cov[k]]))

    # 6. units: every applied unit with its edges where they are now, then what lies between
    open_medium = {k for k, _n1, _r2, state in res.medium if state in ("open", "disputed")}
    pin_map = {m["old"]: m["new"] for m in res.moves}
    pl = sorted(set(res.pins) | {0, n})
    dirty: Dict[int, List] = defaultdict(list)
    for sp, cands in res.unsat:
        dirty[pl[bisect.bisect_right(pl, sp.lo) - 1]].append((sp, cands))
    taken: Dict[int, dict] = {}
    for a, (b, name) in sorted(kn.unit_by_start.items()):
        na, nb = pin_map.get(a, a), pin_map.get(b, b)
        cuts = [q for q in pl if na <= q <= nb]
        for x, y in zip(cuts, cuts[1:]):
            state = "applied" if (x, y) == (a, b) else "moved" if len(cuts) == 2 else "piece"
            taken[x] = dict(a=x, b=y, nfuncs=y - x, dirty=dirty.get(x, []), state=state, name=name, old=(a, b))
    for x, y in zip(pl, pl[1:]):
        seg = taken.get(x)
        if seg is None:
            if any(t["a"] < y and x < t["b"] for t in taken.values()):
                raise SystemExit(f"segment {hx(ctx.gap_addr(x))}-{hx(ctx.gap_addr(y))} overlaps an applied unit")
            seg = dict(a=x, b=y, nfuncs=y - x, dirty=dirty.get(x, []), state="open" if dirty.get(x) else "new")
            unsure = [q for q in (x, y) if q in open_medium]
            if seg["state"] == "new" and unsure:
                seg["state"] = "unsure edge"
                seg["unsure"] = unsure
        res.segments.append(seg)
    return res


def unit_name(ctx: Ctx, a: int) -> str:
    return f"auto/tu_{hx(ctx.gap_addr(a))}.cpp"


def pin_text(ctx: Ctx, res: Result, k: int) -> Tuple[str, str]:
    p = res.pins.get(k)
    if p is None:
        return ("start/end of .text", "sure")
    return (" | ".join(p.why), p.tier)


def new_units(ctx: Ctx, res: Result) -> List[dict]:
    """Segments to write to splits.txt: clean segments outside applied units, pieces of
    applied units that new pins cut, and applied units whose edges moved."""
    out = []
    for seg in res.segments:
        if seg["state"] not in ("new", "moved", "piece") or (seg.get("name") or "").startswith("dtk:"):
            continue
        a, b = seg["a"], seg["b"]
        se, st = pin_text(ctx, res, a)
        ee, et = pin_text(ctx, res, b)
        conf = "class" if {st, et} & {"class", "tail"} else "high"
        lower = {m["new"] for m in res.moves if not m["exact"]}
        if a in lower:
            conf += "; start is a lower bound"
        if b in lower:
            conf += "; end is a lower bound"
        old = seg.get("name")
        if seg["state"] == "moved" and (seg["old"][0] == a or not re.fullmatch(r"auto/tu_[0-9A-F]{8}\.cpp", old)):
            name = old
        else:
            name = unit_name(ctx, a)
        out.append(dict(a=a, b=b, name=name, old=old, state=seg["state"], start_ev=se, end_ev=ee, conf=conf,
                        nfuncs=b - a, old_range=seg.get("old")))
    return out


def start_check(ctx: Ctx, res: Result, units: List[dict]) -> None:
    """The weak-function tail check on the start of each new or changed unit: do its first
    functions look like the tail of the unit before? Every proof kind of tail_run is
    asked, the ones that failed the self-test too, because this is a warning only."""
    by_end = {sg["b"]: sg for sg in res.segments}
    sinits = sorted(ctx.an.tail_info)
    for u in units:
        prev = by_end.get(u["a"])
        if prev is None:
            u["start_check"] = "start of .text"
            continue
        j = bisect.bisect_left(sinits, u["a"]) - 1
        s_idx = sinits[j] if j >= 0 and sinits[j] >= prev["a"] else None
        a0 = prev["a"] if prev["state"] in ("applied", "moved", "piece", "new") else (s_idx if s_idx is not None else u["a"])
        run = tail_run(ctx, u["a"], a0, s_idx, u["b"], ("V", "M", "W", "S")) if a0 < u["a"] else []
        if run:
            u["start_check"] = ("WARNING, may still be the tail of the unit before: "
                                + "; ".join(f"{ctx.fname(q)} ({w.split(':')[0]})" for q, w in run[:4]))
        else:
            u["start_check"] = "no tail pattern" + ("" if a0 < u["a"] else " (the code before is unsplit and has no `__sinit` tied to it)")


def summary(ctx: Ctx, res: Result) -> List[str]:
    out = []
    tiers = Counter(p.tier for p in res.pins.values())
    out.append(f"boundaries: {dict(tiers)}")
    st = Counter(s["state"] for s in res.segments)
    out.append(f"segments: {dict(st)}")
    for key in ("new", "piece", "moved"):
        segs = [s for s in res.segments if s["state"] == key]
        out.append(f"  {key}: {len(segs)} segment(s), {sum(s['nfuncs'] for s in segs)} functions, "
                   f"{sum(ctx.gap_addr(s['b']) - ctx.gap_addr(s['a']) for s in segs)} bytes")
    opens = [s for s in res.segments if s["state"] == "open"]
    out.append(f"  open (a boundary is known to lie inside, position not pinned): {len(opens)} segment(s), "
               f"{sum(s['nfuncs'] for s in opens)} functions")
    for sg in res.segments:
        if sg["state"] == "unsure edge":
            out.append(f"  not applied, an edge is a medium edge with more than one candidate left: "
                       f"{hx(ctx.gap_addr(sg['a']))}-{hx(ctx.gap_addr(sg['b']))} ({sg['nfuncs']} functions; edge "
                       f"{', '.join(hx(ctx.gap_addr(q)) for q in sg['unsure'])})")
    out.append("")
    out.append("new pins:")
    for k in sorted(res.pins):
        p = res.pins[k]
        if p.tier in ("pinned", "class"):
            out.append(f"  {hx(ctx.gap_addr(k))} [{p.tier}] before {ctx.fname(min(k, ctx.n - 1))}: {' | '.join(p.why[:3])}")
    out.append("")
    out.append("applied edges that move:")
    for m in sorted(res.moves, key=lambda m: m["old"]):
        out.append(f"  {hx(ctx.gap_addr(m['old']))} -> {hx(ctx.gap_addr(m['new']))} ({m['kind']}, "
                   f"{'exact' if m['exact'] else 'at least'}): " + "; ".join(m["why"]))
    out.append("")
    out.append("unit ends where the proof kinds that failed the self-test (V, S) see a longer tail; not moved:")
    out += ["  " + x for x in res.suspects]
    out.append("")
    out.append("tail rule on the unit ends that were moved earlier (was, applied, the rule's answer):")
    for k, e, got in res.tail_test:
        out.append(f"  {hx(ctx.gap_addr(k))} {hx(ctx.gap_addr(e))} {hx(ctx.gap_addr(got))} "
                   f"{'same' if got == e else 'short' if got < e else 'long'}")
    out.append("")
    out.append("edges of applied units that were medium (edge, candidates left by literal/pool links, by class links too, result):")
    for k, n1, r2, state in getattr(res, "medium", []):
        out.append(f"  {hx(ctx.gap_addr(k))} {n1} {len(r2)} {state}" + (f" -> {hx(ctx.gap_addr(r2[0]))}" if state == "moved" else ""))
    out.append("")
    out.append("conflicts:")
    out += ["  " + x for x in res.conflicts]
    return out


def report_tus(ctx: Ctx, res: Result) -> List[str]:
    """The translation units tu_boundaries.py proposes that are still not applied, and why."""
    pins = res.pins
    covered_by = {}
    for sg in res.segments:
        if sg["state"] in ("applied", "moved", "piece", "new"):
            for q in range(sg["a"], sg["b"]):
                covered_by[q] = sg

    def edge(k: int) -> str:
        if k in pins:
            return pins[k].tier
        b = ctx.an.boundaries.get(k)
        if not b:
            return "moved"
        lo, hi = b["cands"][0], b["cands"][-1]
        left = [q for q in range(lo, hi + 1) if not res.cov2[q]]
        return f"{b['conf']}, {len(left)} of {hi - lo + 1} candidate gaps left ({hx(ctx.gap_addr(lo))}..{hx(ctx.gap_addr(hi))})"

    out = ["proposed units of tu_boundaries.py that are not applied: start end functions confidence | start | end"]
    n = Counter()
    for tu in ctx.an.tus():
        a, b = ctx.gap_of(tu["start"]), ctx.gap_of(tu["end"])
        if (b - 1) in covered_by and (a in covered_by or covered_by[b - 1]["a"] > a):
            n["applied"] += 1       # the second case: its first functions went to the unit before as a tail
            continue
        n["not applied, " + tu["confidence"]] += 1
        out.append(f"{hx(tu['start'])} {hx(tu['end'])} {tu['nfuncs']:4d} {tu['confidence']:<6} | {edge(a)} | {edge(b)}")
    out.append("")
    out.append("totals: " + ", ".join(f"{k}: {v}" for k, v in sorted(n.items())))
    return out


def report_open(ctx: Ctx, res: Result) -> List[str]:
    out = _report_dirty(ctx, res, ("open",),
                        "open segments (not applied): start end functions | unpinned boundaries inside (candidate gaps)")
    out.append("")
    out += _report_dirty(ctx, res, ("applied", "moved", "piece"),
                         "applied units that hold a boundary which is not pinned: start end functions | "
                         "unpinned boundaries inside (candidate gaps)")
    return out


def _report_dirty(ctx: Ctx, res: Result, states: Tuple[str, ...], title: str) -> List[str]:
    out = [title]
    for seg in res.segments:
        if seg["state"] not in states or not seg["dirty"]:
            continue
        ivs = {}
        for s, cands in seg["dirty"]:
            key = (cands[0], cands[-1]) if cands else (s.lo + 1, s.hi)
            ivs.setdefault(key, (s, cands))
        # keep the narrowest interval of each overlapping group
        keys = sorted(ivs, key=lambda k: (k[1] - k[0], k))
        kept: List[Tuple[int, int]] = []
        for k in keys:
            if not any(not (k[1] < q[0] or q[1] < k[0]) for q in kept):
                kept.append(k)
        kept.sort()
        out.append(f"{hx(ctx.gap_addr(seg['a']))} {hx(ctx.gap_addr(seg['b']))} {seg['nfuncs']:4d} | " + "; ".join(
            f"{hx(ctx.gap_addr(k[0]))}..{hx(ctx.gap_addr(k[1]))} ({len(ivs[k][1])} gaps, {ivs[k][0].kind})" for k in kept))
    return out


def write_tsv(ctx: Ctx, units: List[dict], path: Path):
    rows = ["unit\tstart\tend\tfunctions\tchange\twas\tevidence_start\tevidence_end\tconfidence\tstart_check"]
    for u in units:
        change = {"new": "new unit", "piece": f"piece of {u['old']}", "moved": "edge moved"}[u["state"]]
        if u["state"] == "moved":
            oa, ob = u["old_range"]
            change += f" (was {hx(ctx.gap_addr(oa))}-{hx(ctx.gap_addr(ob))})"
        rows.append("\t".join([u["name"], hx(ctx.gap_addr(u["a"])), hx(ctx.gap_addr(u["b"])), str(u["nfuncs"]), change,
                               u["old"] or "", u["start_ev"], u["end_ev"], u["conf"], u.get("start_check", "")]))
    path.write_text("\n".join(rows) + "\n")


# -- splits.txt ------------------------------------------------------------------------
def read_blocks(path: Path):
    """(header lines, [(name line, [section lines])])"""
    lines = path.read_text().split("\n")
    header, blocks, cur = [], [], None
    for line in lines:
        if line and not line[0].isspace():
            cur = (line, [])
            if line.startswith("Sections:"):
                header.append(cur)
            else:
                blocks.append(cur)
        elif line.strip() and cur is not None:
            cur[1].append(line)
    return header, blocks


def sec_ranges(lines: List[str]) -> Dict[str, Tuple[int, int, str]]:
    out = {}
    for ln in lines:
        m = re.match(r"\s+(\S+)\s+start:0x([0-9A-Fa-f]+) end:0x([0-9A-Fa-f]+)(.*)", ln)
        if m:
            out[m.group(1)] = (int(m.group(2), 16), int(m.group(3), 16), m.group(4))
    return out


def fmt_line(sec: str, s: int, e: int, rest: str = "") -> str:
    return f"\t{sec:<11} start:0x{hx(s)} end:0x{hx(e)}{rest}"


def ctors_of(ctx: Ctx, lo: int, hi: int) -> Optional[Tuple[int, int]]:
    ents = [a for a in range(TB.CTORS_START, TB.CTORS_END, 4) if lo <= (ctx.m.dol.u32(a) or 0) < hi]
    if not ents:
        return None
    if ents[-1] - ents[0] != 4 * (len(ents) - 1):
        return None
    return ents[0], ents[-1] + 4


def sdata2_of(ctx: Ctx, a: int, b: int, taken: List[Tuple[int, int]]) -> Optional[Tuple[int, int]]:
    """The unit's own constants, when they form one block that nothing else uses."""
    lits = sorted((l for l in ctx.an.lits.values() if l.section == ".sdata2"), key=lambda l: l.addr)
    mine = [l for l in lits if any(a <= u < b for u in l.users)]
    if not mine:
        return None
    lo, hi = mine[0].addr, mine[-1].addr + mine[-1].size
    o = ctx.m.obj_at(mine[-1].addr)
    hi = max(hi, ctx.m.obj_end(o)) if o is not None and ctx.m.obj_end(o) - hi < 8 else hi
    if lo % 8:
        return None
    for l in lits:
        if lo <= l.addr < hi and any(not (a <= u < b) for u in l.users):
            return None
    if any(s < hi and lo < e for s, e in taken):
        return None
    return lo, hi


def apply_splits(ctx: Ctx, res: Result, units: List[dict], path: Path) -> List[str]:
    header, blocks = read_blocks(path)
    by_name = {b[0].split(":")[0]: b for b in blocks}
    log = []
    taken = [r[".sdata2"][:2] for b in blocks for r in [sec_ranges(b[1])] if ".sdata2" in r]
    new_blocks = []
    drop = set()
    for u in units:
        s, e = ctx.gap_addr(u["a"]), ctx.gap_addr(u["b"])
        if u["state"] == "moved":
            blk = by_name[u["old"]]
            lines = [fmt_line(".text", s, e) if ln.split()[0] == ".text" else ln for ln in blk[1]]
            lines = [ln for ln in lines if ln.split()[0] not in TD.OUT_SECTIONS]   # recomputed by tu_data_ranges.py
            drop.add(u["old"])
            new_blocks.append((u["name"] + ":", lines))
            log.append(f"{u['old']} -> {u['name']}: .text {hx(s)}-{hx(e)}")
            continue
        lines = [fmt_line(".text", s, e)]
        ct = ctors_of(ctx, s, e)
        if ct:
            lines.append(fmt_line(".ctors", ct[0], ct[1]))
        if u["state"] == "piece":
            old = sec_ranges(by_name[u["old"]][1])
            drop.add(u["old"])
            if ".sdata2" in old:
                u.setdefault("_sd", old[".sdata2"])
        else:
            sd = sdata2_of(ctx, u["a"], u["b"], taken)
            if sd:
                lines.append(fmt_line(".sdata2", sd[0], sd[1]))
                taken.append(sd)
        new_blocks.append((u["name"] + ":", lines))
        log.append(f"{u['name']}: .text {hx(s)}-{hx(e)} ({u['state']})")
    # pieces of one applied unit share its .sdata2 range: cut it at each piece's first constant
    pieces: Dict[str, List[dict]] = defaultdict(list)
    for u in units:
        if u["state"] == "piece":
            pieces[u["old"]].append(u)
    lits = sorted((l for l in ctx.an.lits.values() if l.section == ".sdata2"), key=lambda l: l.addr)
    blk_of = {b[0][:-1]: b for b in new_blocks}
    for old, pcs in pieces.items():
        rng = sec_ranges(by_name[old][1]).get(".sdata2")
        if not rng:
            continue
        pcs.sort(key=lambda u: u["a"])
        firsts = []
        for u in pcs:
            mine = [l.addr for l in lits if rng[0] <= l.addr < rng[1] and any(u["a"] <= x < u["b"] for x in l.users)]
            firsts.append(min(mine) if mine else None)
        ok = all(f is None or f % 8 == 0 for f in firsts)
        cuts = [f for f in firsts if f is not None]
        ok = ok and cuts == sorted(cuts)
        for l in lits:
            if rng[0] <= l.addr < rng[1]:
                owners = {i for i, u in enumerate(pcs) if any(u["a"] <= x < u["b"] for x in l.users)}
                if len(owners) > 1:
                    ok = False
        if not ok or not cuts:
            blk_of[pcs[0]["name"]][1].append(fmt_line(".sdata2", rng[0], rng[1], rng[2]))
            log.append(f"{old}: .sdata2 range kept whole on {pcs[0]['name']}")
            continue
        have = [(u, f) for u, f in zip(pcs, firsts) if f is not None]
        for i, (u, f) in enumerate(have):
            lo = rng[0] if i == 0 else f
            hi = have[i + 1][1] if i + 1 < len(have) else rng[1]
            blk_of[u["name"]][1].append(fmt_line(".sdata2", lo, hi))
    kept = [b for b in blocks if b[0].split(":")[0] not in drop] + new_blocks

    def key(b):
        r = sec_ranges(b[1])
        return r[".text"][0] if ".text" in r else (r[".init"][0] if ".init" in r else 0)

    kept.sort(key=key)
    order = [ln.split()[0] for ln in header[0][1]]
    out = [header[0][0]] + header[0][1] + [""]
    for name, lines in kept:
        lines = sorted(lines, key=lambda ln: order.index(ln.split()[0]) if ln.split()[0] in order else 99)
        out += [name] + lines + [""]
    path.write_text("\n".join(out))
    return log + check_sdata2(ctx, kept)


def check_sdata2(ctx: Ctx, blocks) -> List[str]:
    """Every constant a unit's functions use must lie outside the .sdata2 ranges of the other units."""
    rngs = []
    for name, lines in blocks:
        r = sec_ranges(lines)
        if ".text" in r:
            rngs.append((r[".text"][0], r[".text"][1], r.get(".sdata2", (0, 0))[:2], name.rstrip(":")))
    rngs.sort()
    tstart = [x[0] for x in rngs]

    def unit_of(addr):
        j = bisect.bisect_right(tstart, addr) - 1
        return rngs[j] if j >= 0 and addr < rngs[j][1] else None

    out = []
    for lit in ctx.an.lits.values():
        if lit.section != ".sdata2":
            continue
        owner = next((x for x in rngs if x[2][0] <= lit.addr < x[2][1]), None)
        for i in lit.users:
            u = unit_of(ctx.addrs[i])
            if owner is not None and (u is None or u[3] != owner[3]):
                out.append(f"WARNING .sdata2 {hx(lit.addr)} is in the range of {owner[3]} but {ctx.fname(i)} "
                           f"({u[3] if u else 'unsplit'}) uses it")
    return out or ["every .sdata2 constant inside a unit's range is used by that unit only"]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--splits", type=Path, default=SPLITS)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--details", action="store_true", help="with --selftest: list every disagreement")
    ap.add_argument("--report", action="store_true", help="list the segments that stay open and why")
    ap.add_argument("--no-class", action="store_true", help="do not use the class kinds C and CW for pins")
    ap.add_argument("--tsv", type=Path, help="write the new and changed units here")
    ap.add_argument("--apply", action="store_true", help="rewrite the splits file")
    args = ap.parse_args()
    ctx = Ctx(args.splits)
    out: List[str] = []
    for k in ("L", "O", "P", "PO", "PD", "C", "CW", "Z", "A"):
        out.append(f"kind {k}: {len(ctx.links.get(k, []))} links, {len(ctx.splits.get(k, []))} splits")
    out.append(f"pool bases: {len(ctx.strong)}; set aside: {len(ctx.bad_bases)}")
    for (sec, b), why in sorted(ctx.bad_bases.items()):
        out.append(f"  {sec} {hx(b)}: {why}")
    out.append(f"literal below a pool base used at or after the base's first user: {ctx.po_below}")
    out.append(f".sdata2 padding cuts: {len(ctx.z_cuts)}; contradicted by literal use: {ctx.z_conflicts}")
    out.append(f"aligned runs: {[(hx(ctx.addrs[a]), hx(ctx.addrs[b])) for a, b in ctx.align_runs]}")
    for k, notes in ctx.notes.items():
        out += [f"  note {k}: {x}" for x in notes]
    if args.selftest:
        out += [""] + selftest(ctx, args.details) + [""] + link_crossings(ctx) + [""] + tail_selftest(ctx)
    res = solve(ctx, use_class=not args.no_class)
    units = new_units(ctx, res)
    start_check(ctx, res, units)
    out += [""] + summary(ctx, res)
    if args.report:
        out += [""] + report_open(ctx, res) + [""] + report_tus(ctx, res)
    if args.tsv:
        write_tsv(ctx, units, args.tsv)
    if args.apply:
        out += ["", "splits.txt:"] + ["  " + x for x in apply_splits(ctx, res, units, args.splits)]
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
