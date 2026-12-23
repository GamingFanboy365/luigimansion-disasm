#!/usr/bin/env python3
"""
More file boundaries in .text (and .init), and shorter undecided stretches.

tools/tu_cores.py leaves a stretch of functions undecided wherever a file
boundary is known to exist but not where. This tool adds seven kinds of evidence
that tu_boundaries.py and tu_pins.py do not use, tests each on the boundaries
that are already known, and writes the cores and units again.

As in tu_pins.py, a *link* says two functions (and all between them) are in one
file, and a *split* says a boundary lies in a range of gaps.

Splits:
  H  hole in small data. Every file's part of a data section starts on an 8-byte
     border. Inside one file a 4-byte variable, a string or a jump table follows
     the object before it directly. So four unused bytes in front of an 8-byte
     border are the end of one file's part: a boundary lies between the owner of
     the object before the hole and the owner of the object after it.
     Not counted: a hole before a 64-bit value, before an array or structure in
     .sbss/.sdata (these may be aligned to 8), and a hole any code touches.
  T  type records. The compiler emits a class's type record {name, base list}
     once in every file that needs it. Two copies of one record, reached from the
     vtables of two classes, put these classes in two files.
  C  header copies. Nearly every file of the game starts its .data with a copy of the same constants (see
     tu_headers.py), and at a few places padding that differs between the two builds shows a file's start.
     Two functions tied to data on different sides of such a start are in two files.
  U  unused run. What follows a file's __sinit are copies of inline functions and class members that the file
     needs. Three or more functions in a row that it neither names nor holds in a table are not among them, so
     the file ends before the first of them.
  E  stack frame style. Functions that restore the stack pointer before they read
     the return address back were built with other compiler settings than those
     that do it the other way round.

Links:
  G  data group: functions tied to data that alignment, tables and links prove to be of one file (the groups
     of tu_headers.py).
  t  two vtables that reach the same copy of a type record are in one file, so
     are the nearest members of the two classes.
  V  span of a variable: the functions that name one variable, when they lie close
     together. How close is set per section (SPAN).
  I  inversion. Files lie in the same order in every section. When an object is
     used only by functions after those that use an object above it, both groups
     are in one file. The objects are variables, literals, vtables (used by the
     members of the class) and type records.
  B  callback: a function that is never called, only handed over by address, and
     only by functions within CALLBACK_REACH. Constructors, destructors and what
     a static initialiser refers to are left out (inline functions among them).
  K  class: members of one class, as in tu_pins.py (C), but a function that
     several vtables hold is given to the topmost class of them, and destructors
     and constructors are linked to the nearest member of their class.

H, I and V need the owner of a variable. The assumption is that at least one
function of the file that defines a variable names it. That fails for a variable
defined far from its users (a file of tunable values, a table for other files),
so an object is set aside when its users are out of order with the objects around
it in the section by more than OUT_OF_PLACE functions.

Limits (SPAN, the reaches) are at most half of the smallest distance at which the
kind makes a mistake; `--selftest` prints both. That uses the same boundaries for
choosing the limit and for the score, so the self-test also chooses the limits
from one random half of the known boundaries and counts the mistakes at the other
half. Distances count functions, not the padding between aligned ones.

Tried and left out, because they make mistakes: I with variables in .rodata (the
tables of logf, 802065F0, lie between those of the file before it), plain calls
between neighbours, and .text padding outside the audio library.

Usage:
    python3 tools/tu_walls.py                      # list units and stretches
    python3 tools/tu_walls.py --from 80100000      # only from this address on
    python3 tools/tu_walls.py --selftest           # score each kind
    python3 tools/tu_walls.py --why 801EABD4       # the evidence around an address
    python3 tools/tu_walls.py --tsv FILE           # the changed lines, with evidence
    python3 tools/tu_walls.py --starts FILE        # the file starts that are proven exactly
    python3 tools/tu_walls.py --apply [--splits F] # write them
Run it on a build made from the splits file it reads. After --apply run
`python3 configure.py && ninja`, then `python3 tools/tu_data_ranges.py --extend
--apply` for the data sections (the changed units lose their data lines), and
build again. dtk writes the assembly name of a unit-local symbol without its
address; when two symbols share a name (BootInfo), the tools can then take one for
the other, so give them different names before running this on the new build.
"""

import argparse
import bisect
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, NamedTuple, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tu_boundaries as TB  # noqa: E402
import tu_cores as TC  # noqa: E402
import tu_pins as TP  # noqa: E402
from asmparse import iter_functions  # noqa: E402
from symtab import ASM_REF_RE, asm_symbol_addr  # noqa: E402

hx = TP.hx

LIBRARIES = 0x8018D000      # from here on the code is libraries, which share variables less than the game
SPAN = {".sbss": (4, 13), ".sdata": (3, 13), ".data": (3, 11), ".bss": (20, 20), ".rodata": (12, 12)}  # game, libraries
INVERSION_REACH = 6         # I with variables
CLASS_INVERSION_REACH = 35  # I between vtables, type records and literals
OUT_OF_PLACE = 10
CALLBACK_REACH = 5
CLASS_REACH = 12            # K, members
DTOR_REACH = 4              # K, destructors and constructors
UNUSED_RUN = 3              # U

# .init has no literals and no variables. Its code runs from the start of the section to the
# tables the linker makes for the start-up code.
INIT_START, INIT_END = 0x80003100, 0x8000540C


class Link(NamedTuple):
    lo: int
    hi: int
    kind: str
    why: str


class Split(NamedTuple):
    lo: int     # the boundary is before one of the functions lo+1..hi
    hi: int
    kind: str
    why: str


class Obj(NamedTuple):
    addr: int
    users: List[int]
    exact: bool     # every user is in the file that owns it (a literal)
    cls: bool       # a vtable or type record
    name: str


WIDTH = {"lbz": 1, "lbzu": 1, "stb": 1, "stbu": 1, "lhz": 2, "lha": 2, "lhzu": 2, "sth": 2, "sthu": 2,
         "lwz": 4, "lwzu": 4, "stw": 4, "stwu": 4, "lfs": 4, "stfs": 4, "lfd": 8, "stfd": 8}


def epilogue_style(insns) -> Optional[str]:
    """'late': the stack pointer is restored first and the return address read after it."""
    seen = set()
    for k, x in enumerate(insns):
        if x.mn != "mtlr":
            continue
        for j in range(k - 1, max(-1, k - 40), -1):
            y = insns[j]
            if y.mn == "lwz" and y.ops[0] == x.ops[0]:
                m = re.match(r"(-?\w+)\(r1\)$", y.ops[1])
                if m:
                    back = any(z.mn == "addi" and z.ops[:2] == ["r1", "r1"] for z in insns[max(0, j - 8):j])
                    seen.add("late" if back and int(m.group(1), 0) == 4 else "early")
                break
    return seen.pop() if len(seen) == 1 else None


class Walls:
    def __init__(self, splits_path: Path):
        self.splits_path, self.chunk_order = splits_path, Counter()
        self.ctx = ctx = TP.Ctx(splits_path)
        self.res = TP.solve(ctx)
        self.m = ctx.m
        self.lits = {l.addr: l for l in ctx.an.lits.values()}
        self.rank = [0] * (ctx.n + 1)
        for i in range(ctx.n):
            self.rank[i + 1] = self.rank[i] + (not ctx.is_pad[i])
        # what the older tools know
        self.cov, self.old_splits = TC.evidence(ctx, self.res)
        self.pins = TC.known_pins(ctx, self.res)
        self.sure = sorted(k for k, (a, b) in self.pins.items() if a == b and 0 < k < ctx.n)
        self._refs()
        self._records()
        self.sect: Dict[str, List[Obj]] = {}
        for sec in (".rodata", ".data", ".bss", ".sdata", ".sbss"):
            self.sect[sec] = self._objects(sec)
        group_links, chunk_splits = self.data_groups()
        self.splits: List[Split] = self.holes() + self.record_splits() + self.style_splits() + chunk_splits
        more_links, more_splits = self.more_evidence()
        self.splits += more_splits
        links = (group_links + more_links + self.record_links() + self.spans() + self.inversions() + self.callbacks() + self.classes())
        self.links = [l for l in links if l.lo < l.hi]
        self.dropped = [l for l in self.links if self.crosses(l.lo, l.hi)]
        self.splits += self.unused_runs()

    def dist(self, a: int, b: int) -> int:
        return self.rank[b] - self.rank[a]

    # -- references ----------------------------------------------------------
    def _refs(self):
        ctx, m = self.ctx, self.m
        self.users: Dict[int, set] = defaultdict(set)       # object -> functions that name it
        self.acc: Dict[int, list] = defaultdict(list)       # object -> (offset, width or None)
        self.touch: Dict[int, list] = defaultdict(list)     # address -> code addresses
        self.calls: Dict[int, set] = defaultdict(set)
        self.handed: Dict[int, set] = defaultdict(set)
        index = {nm: i for i, nm in enumerate(ctx.names)}
        for i, a in enumerate(ctx.addrs):
            for ac in m.access[a]:
                if ac.mode == "call":
                    continue
                o = m.obj_at(ac.addr)
                if o is None or o.section == ".text":
                    continue
                self.users[o.addr].add(i)
                self.acc[o.addr].append((ac.addr - o.addr, None if ac.mode == "addr" else WIDTH.get(ac.mn)))
                self.touch[ac.addr].append(ac.pc)
            for ins in ctx.fn[a].insns:
                if ins.mn in ("bl", "b") and ins.ops:
                    t = index.get(ins.ops[0].strip('"'))
                    if t is not None and t != i:
                        self.calls[t].add(i)
                    continue
                for op in ins.ops[1:]:
                    mm = re.match(r"^([^@\s()]+)\+(0x\w+)@sda21", op)      # second half of a 64-bit value
                    if mm:
                        b = asm_symbol_addr(mm.group(1), m.sym_addr)
                        if b is not None:
                            self.touch[b + int(mm.group(2), 0)].append(ins.addr)
                    mm = ASM_REF_RE.match(op)
                    if mm and mm.group("rel") in ("l", "sda21"):
                        t = index.get(mm.group("sym").strip('"'))
                        if t is not None and t != i:
                            self.handed[t].add(i)
        self.data_refs: Dict[int, set] = defaultdict(set)   # object -> objects that point to it
        for o in m.objs:
            if o.section in (".data", ".rodata", ".sdata", ".sdata2"):
                for a in range((o.addr + 3) & ~3, m.obj_end(o) - 3, 4):
                    w = m.dol.u32(a)
                    t = m.obj_at(w) if w and w >= TB.CTORS_START else None
                    if t is not None and t.addr != o.addr:
                        self.data_refs[t.addr].add(o.addr)

    # -- classes ---------------------------------------------------------------
    def _records(self):
        """rec[v]: type records reachable from vtable v; own[v]: functions in this vtable alone."""
        ctx, m, u32 = self.ctx, self.m, self.m.dol.u32

        def text(p):
            return m.dol.read(p, 80).split(b"\0")[0].decode("ascii", "replace")

        self.rec: Dict[int, Dict[int, str]] = {}
        self.cls: Dict[int, str] = {}
        for v in ctx.vt:
            first, out, todo = u32(v), {}, [u32(v)]
            while todo:
                x = todo.pop()
                o = m.obj_at(x) if x else None
                if o is None or x in out or o.section not in (".sdata", ".data"):
                    continue
                name = u32(x)
                if not name or m.obj_at(name) is None:
                    continue
                out[x] = text(name)
                e = u32(x + 4)
                if e and m.obj_at(e) is not None and m.obj_at(e).section == ".data":
                    for _ in range(20):
                        p = u32(e)
                        q = m.obj_at(p) if p else None
                        if q is None or q.section != ".sdata":
                            break
                        todo.append(p)
                        e += 8
            if first in out:
                self.rec[v], self.cls[v] = out, out[first]
        self.own = {v: [i for i in ctx.own[v] if not ctx.is_dtor[i]] for v in self.rec}
        self.by_rec: Dict[int, List[int]] = defaultdict(list)
        self.copies: Dict[str, set] = defaultdict(set)
        for v, recs in sorted(self.rec.items()):
            for x, name in recs.items():
                self.by_rec[x].append(v)
                self.copies[name].add(x)
        # the class that brings a function in: the topmost of the classes whose vtables hold it
        self.home: Dict[int, str] = {}
        for i, vs in ctx.in_vt.items():
            if not vs or any(v not in self.cls for v in vs):
                continue
            names = {self.cls[v] for v in vs}
            top = [n for n in names if all(n == self.cls[v] or n in self.rec[v].values() for v in vs)]
            if len(top) == 1:
                self.home[i] = top[0]
        self.members: Dict[str, List[int]] = defaultdict(list)
        for i in sorted(self.home):
            self.members[self.home[i]].append(i)

    # -- objects of a section in order --------------------------------------------
    def users_of(self, o) -> List[int]:
        return list(self.lits[o.addr].users) if o.addr in self.lits else sorted(self.users.get(o.addr, ()))

    def _objects(self, sec: str) -> List[Obj]:
        objs = []
        for o in sorted((o for o in self.m.objs if o.section == sec), key=lambda o: o.addr):
            u = self.users_of(o)
            lit = o.addr in self.lits
            if u and not o.name.startswith("__vt__") and (lit or not self.data_refs.get(o.addr)):
                objs.append(Obj(o.addr, u, lit, False, o.name))
        out = []
        for i, x in enumerate(objs):
            if not x.exact:
                near = set(range(max(0, i - 10), min(len(objs), i + 11)))
                near |= set([j for j in range(i - 1, -1, -1) if objs[j].exact][:4])
                near |= set([j for j in range(i + 1, len(objs)) if objs[j].exact][:4])
                near.discard(i)
                if any(self.dist(hi.users[-1], lo.users[0]) > OUT_OF_PLACE
                       for lo, hi in ((objs[j], x) if j < i else (x, objs[j]) for j in near)):
                    continue
            out.append(x)
        return out

    def class_objects(self, sec: str) -> List[Obj]:
        if sec == ".data":
            return [Obj(v, own, False, True, self.ctx.vt_name[v]) for v, own in self.own.items() if own]
        if sec == ".sdata":
            out = []
            for x, vs in self.by_rec.items():
                u = sorted({i for v in vs for i in self.own[v]})
                if u and self.m.obj_at(x).section == ".sdata":
                    out.append(Obj(x, u, False, True, "type record"))
            return out
        return []

    # -- H -----------------------------------------------------------------------
    def end_of(self, o) -> Optional[Tuple[int, str]]:
        """(address behind the last byte the object certainly has, what it is)"""
        m, e = self.m, self.m.obj_end(o)
        data = b"" if o.section in (".bss", ".sbss") else m.dol.read(o.addr, e - o.addr)
        if o.section == ".sdata" and ("_TypeRecord" in o.name or o.name.startswith("__RTTI__")):
            return o.addr + 8, "record"
        mm = re.search(r"size:0x(\w+)", o.attrs)
        size = int(mm.group(1), 16) if mm else 0
        if data and size >= 8 and size % 4 == 0 and not o.name.startswith("__vt") and \
                all(TB.TEXT_START <= int.from_bytes(data[x:x + 4], "big") < TB.TEXT_END for x in range(0, size, 4)):
            return o.addr + size, "jump table"
        lit = self.lits.get(o.addr)
        if lit is not None and lit.kind == "string":
            return o.addr + data.find(b"\0") + 1, "string"
        ac = self.acc.get(o.addr)
        if not ac or any(w is None for _, w in ac):
            return None
        end = max(off + w for off, w in ac)
        return None if any(data[end:]) else (o.addr + end, "variable")

    def is_64bit(self, x: int) -> bool:
        """The words at x and x+4 are named by the same functions, or loaded or stored side by side."""
        p, q = self.touch.get(x, ()), self.touch.get(x + 4, ())
        if p and {bisect.bisect_right(self.ctx.addrs, a) for a in p} == {bisect.bisect_right(self.ctx.addrs, a) for a in q}:
            return True
        side = sum(1 for a in p if any(abs(a - b) <= 12 for b in q))
        return bool(p and q) and side >= 0.75 * len(p)

    def hole_places(self, holes=True):
        """(section, object before, object after) at every 8-byte border with a hole (or, as the
        control, without one)."""
        for sec in (".sbss", ".sdata", ".data"):
            objs = sorted((o for o in self.m.objs if o.section == sec), key=lambda o: o.addr)
            for a, b in zip(objs, objs[1:]):
                end = self.end_of(a) if b.addr % 8 == 0 else None
                if b.addr % 8:
                    continue
                pad = b.addr - ((end[0] + 3) & ~3) if end else 0
                is_hole = pad >= 4
                if is_hole and sec == ".data":
                    is_hole = end[1] in ("jump table", "string")
                elif is_hole:
                    ac = self.acc.get(b.addr, ())
                    big = self.m.obj_end(b) - b.addr >= 8 and b.addr not in self.lits and \
                        any(w is None for _, w in ac) and "_TypeRecord" not in b.name and not b.name.startswith("__RTTI__")
                    is_hole = not (big or self.is_64bit(b.addr) or any(w == 8 for _, w in ac)
                                   or any(self.touch.get(x) for x in range((end[0] + 3) & ~3, b.addr)))
                if is_hole == holes:
                    yield sec, a, b

    def holes(self, holes=True) -> List[Split]:
        out: List[Split] = []
        self.hole_conflicts = []
        for sec, a, b in self.hole_places(holes):
            objs = self.sect[sec]
            j = bisect.bisect_left(objs, (b.addr,))
            below, above = objs[max(0, j - 60):j], objs[j:j + 60]
            if not below or not above:
                continue
            lo = max(x.users[-1] if x.exact else x.users[0] for x in below)
            hi = min(x.users[0] if x.exact else x.users[-1] for x in above)
            why = f"hole in {sec} between {a.name} ({hx(a.addr)}) and {b.name} ({hx(b.addr)})"
            (out if lo < hi else self.hole_conflicts).append(Split(lo, hi, "H", why))
        return out

    # -- T, t --------------------------------------------------------------------
    def record_splits(self) -> List[Split]:
        out: Dict[Tuple[int, int], Split] = {}
        for name, xs in self.copies.items():
            xs = sorted(xs)
            for x, y in zip(xs, xs[1:]):
                for a in self.by_rec[x]:
                    for b in self.by_rec[y]:
                        if self.own[a] and self.own[b]:
                            lo, hi = self.own[a][0], self.own[b][-1]
                            out.setdefault((lo, hi), Split(lo, hi, "T", f"type record of {name} at {hx(x)} and {hx(y)}, for "
                                                           f"{self.cls[a]} and {self.cls[b]}"))
        return [s for s in out.values() if s.lo < s.hi]

    def record_links(self) -> List[Link]:
        out = []
        for x, vs in self.by_rec.items():
            vs = [v for v in vs if self.own[v]]
            for a, b in zip(vs, vs[1:]):
                p, q = sorted((self.own[a], self.own[b]))
                if p[-1] < q[0]:
                    out.append(Link(p[-1], q[0], "t", f"{self.cls[a]} and {self.cls[b]} use the type record at {hx(x)}"))
        return out

    # -- G, C ----------------------------------------------------------------------
    def data_groups(self) -> Tuple[List[Link], List[Split]]:
        import tu_data_ranges as TD
        root, ctx = TD.ROOT, self.ctx
        model = TD.Model(root / "orig/GLME01/sys/main.dol", root / "config/GLME01/symbols.txt", self.splits_path, root / "build/GLME01/asm")
        found = TD.gather(model, "GLMJ01", False)
        groups, copies = found.groups, model.headers
        starts = sorted(set(copies.starts) | set(found.cuts))        # copies, and padding that differs between the builds
        lo, hi = model.sec_range[".data"]

        def part(a: int) -> Optional[int]:
            return bisect.bisect_right(starts, a) - 1 if lo <= a < hi else None

        index = {a: i for i, a in enumerate(ctx.addrs)}
        same: Dict[int, List[int]] = defaultdict(list)
        splits, last = [], None
        for f in model.funcs:
            if f.addr not in groups.p or f.addr not in index:
                continue
            i = index[f.addr]
            same[groups.find(f.addr)].append(i)
            parts = {part(a) for a in groups.group(f.addr) if a in model.obj_index} - {None}
            if len(parts) != 1:
                continue
            k = parts.pop()
            # the last piece is library data, which has no copies
            if last is not None and last[1] != k and 0 <= last[1] < len(starts) - 1 and k >= 0:
                splits.append(Split(last[0], i, "C", f"a file's data starts between theirs, at {hx(starts[max(k, last[1])])}"))
                self.chunk_order[k > last[1]] += 1
            last = (i, k)
        return [Link(min(v), max(v), "G", "their data is one file's") for v in same.values()], splits

    def more_evidence(self) -> Tuple[List[Link], List[Split]]:
        """The kinds of tu_more.py, scored there."""
        import tu_more as TM
        more = TM.More(self.ctx, self.splits_path)
        links = []
        for k in TM.LINK_KINDS:         # by stretches: for some kinds one link alone is not enough
            a = None
            for gap, spanned in enumerate(more.cov[k] + [False]):
                if spanned and a is None:
                    a = gap - 1
                elif not spanned and a is not None:
                    links.append(Link(a, gap - 1, k, f"kind {k} of tu_more.py"))
                    a = None
        return (links,
                [Split(a, b, k, why) for k in TM.SPLIT_KINDS for a, b, why in more.splits[k] if a < b])

    # -- U ---------------------------------------------------------------------------
    def tails(self):
        """(first function of the file or later, __sinit, end of the proven tail) of every __sinit; the end of
        the tail follows from links alone."""
        ctx = self.ctx
        cov = self.link_cov()
        index = {a: i for i, a in enumerate(ctx.addrs)}
        inits = sorted(index[a] for a in self._sinit_addrs() if a in index)
        for before, s in zip([-1] + inits, inits):
            e = s
            while e + 1 < ctx.n and cov[e + 1]:
                e += 1
            yield before + 1, s, e

    def link_cov(self) -> List[bool]:
        cov = list(self.cov)
        for l in self.links:
            if l not in self._dropped():
                cov[l.lo + 1:l.hi + 1] = [True] * (l.hi - l.lo)
        return cov

    def used_by(self, t: int, lo: int, hi: int) -> bool:
        """A table holds function t, or one of the functions lo..hi names it."""
        return bool(self.ctx.data_refs.get(t)) or any(lo <= x <= hi and x != t for x in self.calls[t] | self.handed[t])

    def unused_runs(self) -> List[Split]:
        ctx, out = self.ctx, []
        for lo, s, e in self.tails():
            run: List[int] = []
            t = e + 1
            while t < ctx.n and len(run) < UNUSED_RUN and t not in ctx.ctor_of and ctx.addrs[t] not in self._sinit_addrs():
                if not ctx.is_pad[t]:
                    if self.used_by(t, lo, t):
                        run = []
                    else:
                        run.append(t)
                t += 1
            if len(run) == UNUSED_RUN:
                out.append(Split(e, run[0], "U", f"{', '.join(ctx.names[x] for x in run)} are not used by the file of {ctx.names[s]}"))
        return out

    # -- E -------------------------------------------------------------------------
    def style_splits(self) -> List[Split]:
        self.runs: List[list] = []
        for i, a in enumerate(self.ctx.addrs):
            s = epilogue_style(self.ctx.fn[a].insns)
            if s is None:
                continue
            if self.runs and self.runs[-1][0] == s:
                self.runs[-1][2] = i
                self.runs[-1][3] += 1
            else:
                self.runs.append([s, i, i, 1])
        return [Split(p[2], q[1], "E", f"stack frame style '{p[0]}' up to {hx(self.ctx.addrs[p[2]])}, '{q[0]}' from "
                      f"{hx(self.ctx.addrs[q[1]])}") for p, q in zip(self.runs, self.runs[1:])]

    # -- V -------------------------------------------------------------------------
    def spans(self, limit=None) -> List[Link]:
        out = []
        for sec, objs in self.sect.items():
            for x in objs:
                if x.exact or len(x.users) < 2:
                    continue
                lib = self.ctx.addrs[x.users[0]] >= LIBRARIES
                if self.dist(x.users[0], x.users[-1]) <= (limit if limit is not None else SPAN[sec][lib]):
                    out.append(Link(x.users[0], x.users[-1], "V", f"all use {x.name} ({sec} {hx(x.addr)})"))
        return out

    # -- I -------------------------------------------------------------------------
    def inversions(self, reach=None, class_reach=None, rodata=False) -> List[Link]:
        reach = INVERSION_REACH if reach is None else reach
        class_reach = CLASS_INVERSION_REACH if class_reach is None else class_reach
        out: Dict[Tuple[int, int], Link] = {}
        for sec, plain in self.sect.items():
            if sec == ".rodata" and not rodata:
                continue
            extra = self.class_objects(sec)
            new = {x.addr for x in extra}
            objs = sorted([x for x in plain if x.addr not in new] + extra)
            for i, x in enumerate(objs):
                for y in objs[i + 1:]:
                    if x.exact and y.exact or x.users[0] <= y.users[-1]:
                        continue        # two literals: kind O of tu_pins.py
                    top = class_reach if (x.cls or y.cls) and (x.cls or x.exact) and (y.cls or y.exact) else reach
                    if self.dist(min(x.users[0], y.users[0]), max(x.users[-1], y.users[-1])) > top:
                        continue
                    lo, hi = y.users[0] if y.exact else y.users[-1], x.users[-1] if x.exact else x.users[0]
                    out.setdefault((lo, hi), Link(lo, hi, "I", f"{x.name} ({sec} {hx(x.addr)}) lies below {y.name} "
                                                  f"({hx(y.addr)}) but is used after it"))
        return list(out.values())

    # -- B -------------------------------------------------------------------------
    def callbacks(self, reach=None) -> List[Link]:
        reach = CALLBACK_REACH if reach is None else reach
        ctx = self.ctx
        sinit = {i for i, a in enumerate(ctx.addrs) if a in self._sinit_addrs()}
        out = []
        for i in range(ctx.n):
            by = self.handed.get(i)
            if not by or self.calls.get(i) or ctx.data_refs.get(i) or by & sinit or ctx.is_dtor[i] or i in ctx.ctor_of \
                    or re.search(r"Ctor|Dtor|__ct__|__dt__", ctx.names[i]):
                continue
            lo, hi = min(by | {i}), max(by | {i})
            if self.dist(lo, hi) <= reach:
                out.append(Link(lo, hi, "B", f"{ctx.names[i]} is a callback that only "
                                f"{', '.join(ctx.names[x] for x in sorted(by)[:3])} hands over"))
        return out

    def _sinit_addrs(self) -> set:
        if not hasattr(self, "_sinit"):
            u32 = self.m.dol.u32
            self._sinit = {u32(a) for a in range(TB.CTORS_START, TB.CTORS_END, 4)}
        return self._sinit

    # -- K -------------------------------------------------------------------------
    def classes(self, reach=CLASS_REACH, near=DTOR_REACH) -> List[Link]:
        ctx, out = self.ctx, []
        for name, mem in self.members.items():
            plain = [i for i in mem if not ctx.is_dtor[i]]
            for a, b in zip(plain, plain[1:]):
                if self.dist(a, b) <= reach:
                    out.append(Link(a, b, "K", f"members of {name}"))
            for d in mem:
                if ctx.is_dtor[d]:
                    out += [Link(min(d, x), max(d, x), "K", f"destructor and member of {name}")
                            for x in plain if 0 < self.dist(min(d, x), max(d, x)) <= near]
        for table in (ctx.ctor_of, ctx.dtor_of):
            for i, v in table.items():
                mem = [x for x in self.members.get(self.cls.get(v), ()) if x != i]
                if i in self.home or not mem:
                    continue
                x = min(mem, key=lambda x: abs(x - i))
                if self.dist(min(i, x), max(i, x)) <= near:
                    out.append(Link(min(i, x), max(i, x), "K", f"constructor or destructor and member of {self.cls[v]}"))
        return out

    # -- known boundaries ------------------------------------------------------------
    def crosses(self, lo: int, hi: int) -> Optional[int]:
        """A known boundary that a link from lo to hi spans, else None."""
        i = bisect.bisect_right(self.sure, lo)
        if i < len(self.sure) and self.sure[i] <= hi:
            return self.sure[i]
        return next((b for a, b in self.old_splits if a >= lo and b <= hi), None)

    def solve(self, links=None, splits=None):
        """(gaps that links span, all splits, stretches, pieces between them)"""
        ctx = self.ctx
        cov = list(self.cov)
        for l in self.links if links is None else links:
            if l not in self._dropped():
                cov[l.lo + 1:l.hi + 1] = [True] * (l.hi - l.lo)
        allsp = sorted(set(self.old_splits) | {(s.lo, s.hi) for s in (self.splits if splits is None else splits)})
        edges = sorted(self.pins)
        pick, pieces = [], []
        for a, b in zip(edges, edges[1:]):
            got = TC.choose(TC.stretches_between(a, b, allsp, cov), lambda s: ctx.gap_addr(s[1]) - ctx.gap_addr(s[0]))
            pick += got
            walls = [self.pins[a]] + got + [self.pins[b]]
            pieces += [(x, y) for x, y in zip(walls, walls[1:]) if x[1] < y[0]]
        return cov, allsp, pick, pieces

    def exact_starts(self) -> List[int]:
        """Gaps that are file starts beyond doubt: of all the places a split allows, links rule out the others.
        An end read from a `__sinit` is not in here by itself: copies of inline functions may follow it."""
        cov, splits, _, _ = self._solution()
        out = set()
        for lo, hi in splits:
            left = [k for k in range(lo + 1, hi + 1) if not cov[k]]
            if len(left) == 1:
                out.add(left[0])
        return sorted(out)

    def _solution(self):
        if not hasattr(self, "_sol"):
            self._sol = self.solve()
        return self._sol

    def _dropped(self):
        if not hasattr(self, "_drop"):
            self._drop = set(self.dropped)
        return self._drop


# -- self-test ---------------------------------------------------------------------------

def link_score(w: Walls, links: List[Link]) -> Tuple[int, List[Link], float]:
    """Number of links, those that span a known boundary, and the share that would when moved by 5-60 functions."""
    rnd, moved, hit = random.Random(1), 0, 0
    for l in links:
        for _ in range(5):
            d = rnd.choice((-1, 1)) * rnd.randint(5, 60)
            if 0 <= l.lo + d and l.hi + d < w.ctx.n:
                moved += 1
                hit += w.crosses(l.lo + d, l.hi + d) is not None
    return len(links), [l for l in links if w.crosses(l.lo, l.hi) is not None], hit / max(1, moved)


def split_score(w: Walls, splits: List[Split]) -> Counter:
    c: Counter = Counter()
    for s in splits:
        if any(s.lo < k <= s.hi for k in w.sure):
            c["holds a known boundary"] += 1
        elif any(s.lo <= a and b <= s.hi for a, b in w.old_splits):
            c["holds a known stretch"] += 1
        elif any(not w.cov[k] for k in range(s.lo + 1, s.hi + 1)):
            c["new"] += 1
        else:
            c["WRONG: inside one file"] += 1
    return c


def selftest(w: Walls) -> List[str]:
    ctx, addr = w.ctx, w.ctx.gap_addr
    out = [f"{len(w.sure)} known boundaries and {len(w.old_splits)} known splits to test against", "",
           "Links. A link that spans a known boundary is wrong, or the boundary is. The control moves every",
           "link by 5 to 60 functions and shows how often chance alone would hit a known boundary.", ""]
    names = {"G": "data group", "t": "shared type record", "V": "span of a variable", "I": "inversion", "B": "callback", "K": "class"}
    for kind, text in names.items():
        n, bad, ctl = link_score(w, [l for l in w.links if l.kind == kind])
        out.append(f"  {kind}  {text:20} {n:5} links, {len(bad)} wrong, control {100 * ctl:.0f}%")
        for l in bad:
            out.append(f"       {hx(ctx.addrs[l.lo])}..{hx(ctx.addrs[l.hi])} spans {hx(addr(w.crosses(l.lo, l.hi)))}: {l.why}")
    independent = [(s.lo, s.hi) for s in w.splits if s.kind in "TEC"]

    def wrong(l: Link, known) -> bool:
        i = bisect.bisect_right(known, l.lo)
        return i < len(known) and known[i] <= l.hi

    def tables(reach: int):
        """(name, limit in use, links up to this reach)"""
        spans = w.spans(reach)
        for sec in SPAN:
            for lib, region in enumerate(("game", "libraries")):
                yield (f"V  {sec:8} {region}", SPAN[sec][lib],
                       [(l, w.dist(l.lo, l.hi)) for l in spans if f"({sec} " in l.why and (ctx.addrs[l.lo] >= LIBRARIES) == bool(lib)])
        yield "B", CALLBACK_REACH, [(l, w.dist(l.lo, l.hi)) for l in w.callbacks(reach)]

    out += ["", "Smallest distance at which a kind makes a mistake (against known boundaries, known splits and",
            "the splits of kinds T and E), the limit in use, and the number of links within it:"]
    inv = {}
    for name, both in (("I  variables", 0), ("I  classes and literals", 1)):
        first = {}
        for reach in range(2, 121, 2 if not both else 5):
            for l in w.inversions(-1 if both else reach, reach if both else -1):
                first.setdefault(l, reach)
        inv[name] = (CLASS_INVERSION_REACH if both else INVERSION_REACH, list(first.items()))
    rows = [(n, lim, L) for n, lim, L in tables(10 ** 6)] + [(n, lim, L) for n, (lim, L) in inv.items()]
    for name, limit, L in rows:
        bad = sorted(d for l, d in L if w.crosses(l.lo, l.hi) is not None or any(l.lo <= a and b <= l.hi for a, b in independent))
        out.append(f"  {name:26} {bad[0] if bad else 'none':>5}   limit {limit:3}   {sum(1 for _, d in L if d <= limit):4} links")
    rnd = random.Random(7)
    out += ["", "The same limits chosen without looking: 200 times, the first mistake at a random half of the known",
            "boundaries sets the limit (half of it, or 60 without a mistake), and the other half is the test:"]
    for name, _limit, L in rows:
        hits = used = runs_bad = 0
        spots = [(l, d, {k for k in w.sure[bisect.bisect_right(w.sure, l.lo):bisect.bisect_right(w.sure, l.hi)]}) for l, d in L]
        for _ in range(200):
            half = set(rnd.sample(w.sure, len(w.sure) // 2))
            lim = min([d // 2 for _l, d, ks in spots if ks & half] + [60])
            got = [ks - half for _l, d, ks in spots if d <= lim]
            used += len(got)
            n = sum(1 for ks in got if ks)
            hits += n
            runs_bad += n > 0
        out.append(f"  {name:26} {hits / 200:6.2f} mistakes in {used / 200:6.1f} links on average; {runs_bad / 2:.0f}% of the runs have one")
    out += ["", "Splits. A split is wrong when links prove that all functions in it are in one file."]
    for kind, text in (("H", "holes"), ("T", "type records"), ("E", "stack frame style"),
                       ("C", "header copies"), ("U", "unused runs")):
        c = split_score(w, [s for s in w.splits if s.kind == kind])
        out.append(f"  {kind}  {text}: {sum(c.values())}: " + ", ".join(f"{v} {k}" for k, v in sorted(c.items())))
    out.append(f"  C  order: {w.chunk_order[True]} go up as they must, {w.chunk_order[False]} go DOWN")
    runs: Counter = Counter()
    total = 0
    for lo, s, e in w.tails():
        k = best = 0
        for t in range(s + 1, e + 1):
            if not ctx.is_pad[t]:
                total += 1
                k = 0 if w.used_by(t, lo, e) else k + 1
                best = max(best, k)
        runs[best] += 1
    out.append(f"  U  {total} functions after a __sinit are proven to be in its file by other links. Longest run that the file does not "
               f"use: " + ", ".join(f"{k} ({v} files)" for k, v in sorted(runs.items())) + f"; limit {UNUSED_RUN}")
    conf = list(w.hole_conflicts)
    for s in conf:
        out.append(f"     not usable, the users on both sides are out of order: {s.why}")
    ctl = w.holes(False)
    c = split_score(w, ctl)
    out.append(f"  control, 8-byte borders without a hole: {len(ctl) + len(w.hole_conflicts)}: "
               + ", ".join(f"{v} {k}" for k, v in sorted(c.items())) + f", {len(w.hole_conflicts)} not usable")
    w.hole_conflicts = conf
    out.append("  stack frame style, runs: " + ", ".join(f"{s} {hx(ctx.addrs[a])}..{hx(ctx.addrs[b])} ({n} functions)"
                                                          for s, a, b, n in w.runs))
    cov, allsp, _pick, _p = w.solve()
    bad = [s for s in allsp if all(cov[k] for k in range(s[0] + 1, s[1] + 1))]
    out += ["", f"All kinds together: {len(allsp)} splits, {len(bad)} of them contradicted by the links"]
    for a, b in bad:
        out.append(f"     {hx(ctx.addrs[a])}..{hx(ctx.addrs[b])}: " + "; ".join(
            f"{x.kind} {x.why}" for x in w.splits + w.links if (x.lo, x.hi) == (a, b) or (isinstance(x, Link) and x.lo < b and x.hi > a and x not in w._dropped()))[:900])
    # hide each boundary that is sure from the older evidence
    c = Counter()
    edges = sorted(w.pins)
    sure = [k for k in sorted(ctx.sure_boundaries()) if k in w.pins and 0 < k < ctx.n]
    for k in sure:
        j = edges.index(k)
        lo, hi = edges[j - 1], edges[j + 1]
        pick = TC.choose(TC.stretches_between(lo, hi, allsp, cov), lambda s: addr(s[1]) - addr(s[0]))
        if cov[k] and any(lo <= a < k <= b < hi for a, b in allsp):
            c["ruled out by a link (a wrong edge)"] += 1
        elif (k, k) in pick:
            c["found exactly"] += 1
        elif any(s[0] <= k <= s[1] for s in pick):
            c["inside a stretch"] += 1
        elif pick:
            c["missed, another boundary beside it found"] += 1
        else:
            c["missed"] += 1
    # hide two neighbours at once: is the second one still seen when the first one could explain it?
    pairs: Counter = Counter()
    for j in range(1, len(edges) - 2):
        a, b = edges[j], edges[j + 1]
        if a not in sure or b not in sure:
            continue
        pick = TC.choose(TC.stretches_between(edges[j - 1], edges[j + 2], allsp, cov), lambda s: addr(s[1]) - addr(s[0]))
        seen = sum(any(s[0] <= k <= s[1] for s in pick) for k in (a, b))
        pairs[("neither is", "one is", "both are")[seen]] += 1
    pair_text = ", ".join(f"{k} found {v}" for k, v in pairs.most_common())
    out.append(f"Each of {sum(pairs.values())} pairs of neighbours hidden together: {pair_text}")
    out.append(f"Each of {len(sure)} sure boundaries hidden: " + ", ".join(f"{v} {k}" for k, v in c.most_common()))
    return out


# -- writing ------------------------------------------------------------------------------

def ranges(w: Walls, lo: int, hi: int):
    """(start, end, exact start, exact end) of every unit between lo and hi, applied units cut where a boundary is proven."""
    ctx, addr = w.ctx, w.ctx.gap_addr
    _cov, _s, _pick, pieces = w._solution()
    alone = sorted({ctx.gap_of(f) for f in {w.m.dol.u32(a) or 0 for a in range(TB.DTORS_START, TB.DTORS_END, 4)} if f})
    out = []
    for x, y in pieces:
        i, j = x[1], y[0]
        for k in [k for k in alone if i <= k < j]:      # see tu_cores.py
            if i < k:
                out.append((i, k, x[0] == x[1] and i == x[1], False))
            i = k + 1
        if i < j:
            out.append((i, j, x[0] == x[1] == i, y[0] == y[1]))
    return [r for r in out if lo <= addr(r[0]) < hi]


def evidence_text(w: Walls, k: int, start: bool) -> str:
    """Why there is a wall at gap k, the start or the end of a unit."""
    cov, _s, pick, _p = w._solution()
    if k in w.pins:
        return "boundary known from the older evidence"
    wall = next((s for s in pick if s[1 if start else 0] == k), None)
    if wall is None:
        return "global destructor list, kept apart (tu_cores.py)"

    def fits(s):
        free = [q for q in range(s[0] + 1, s[1] + 1) if not cov[q]]
        return free and wall[0] <= free[0] and free[-1] <= wall[1]

    here = sorted((s for s in w.splits if fits(s)), key=lambda s: s.hi - s.lo)
    text = f"{here[0].kind}: {here[0].why}" if here else "older evidence"
    side = k + 1 if start else k - 1        # the gap next to the wall, inside the unit
    kinds = sorted({l.kind for l in w.links if l not in w._dropped() and l.lo < side <= l.hi and not w.cov[side]})
    return text + (f"; narrowed by links {'/'.join(kinds)}" if kinds else "")


def rebuild(w: Walls, path: Path, lo: int, hi: int):
    ctx, addr = w.ctx, w.ctx.gap_addr
    header, blocks = TP.read_blocks(path)
    keep, old = [], {}
    for b in blocks:
        r = TP.sec_ranges(b[1])
        t = r.get(".text")
        if t is None:
            if ".init" not in r:
                keep.append(b)
        elif lo <= t[0] < hi and b[0].startswith("auto/"):
            old[t[:2]] = b
        else:
            keep.append(b)
    taken = [TP.sec_ranges(b[1])[".sdata2"][:2] for b in keep if ".sdata2" in TP.sec_ranges(b[1])]
    ct_taken = [TP.sec_ranges(b[1])[".ctors"][:2] for b in keep if ".ctors" in TP.sec_ranges(b[1])]
    fixed = list(ctx.an.existing) + [TP.sec_ranges(b[1])[".text"][:2] for b in keep if ".text" in TP.sec_ranges(b[1])]
    todo = []
    for i, j, xs, ys in ranges(w, lo, hi):
        s, e = addr(i), addr(j)
        if any(a < e and s < b for a, b in fixed):
            continue
        todo.append((i, j, s, e, xs and ys))
    new, changed = [], []
    for i, j, s, e, exact in todo:              # unchanged units keep every line
        if (s, e) in old:
            new.append(old[(s, e)])
            r = TP.sec_ranges(old[(s, e)][1])
            taken += [r[".sdata2"][:2]] if ".sdata2" in r else []
            ct_taken += [r[".ctors"][:2]] if ".ctors" in r else []
    for i, j, s, e, exact in todo:
        if (s, e) in old:
            continue
        named = next((b[0] for (a, _b), b in old.items() if a == s and not re.match(r"auto/(tu|core)_", b[0])), None)
        name = named or f"auto/{'tu' if exact else 'core'}_{hx(s)}.cpp:"
        lines = [TP.fmt_line(".text", s, e)]
        ct = TP.ctors_of(ctx, s, e)
        if ct and not any(a < ct[1] and ct[0] < b for a, b in ct_taken):
            lines.append(TP.fmt_line(".ctors", *ct))
        sd = TP.sdata2_of(ctx, i, j, taken)
        if sd:
            lines.append(TP.fmt_line(".sdata2", *sd))
            taken.append(sd)
        new.append((name, lines))
        changed.append((name, lines, i, j))
    TC.close_slivers(ctx, [(n, l) for n, l, _i, _j in changed], taken)
    return header, keep, new, changed, old


def write(w: Walls, path: Path, header, blocks):
    order = [ln.split()[0] for ln in header[0][1]]

    def key(b):
        r = TP.sec_ranges(b[1])
        return r[".text"][0] if ".text" in r else r[".init"][0] if ".init" in r else 0

    out = [header[0][0]] + header[0][1] + [""]
    for name, lines in sorted(blocks, key=key):
        out += [name] + sorted(lines, key=lambda ln: order.index(ln.split()[0])) + [""]
    path.write_text("\n".join(out))


def init_blocks(asm_dir: Path = TB.ASM_DIR):
    """Units for .init. The style of the stack frames changes once inside it (kind E); what lies on
    each side of the functions between the last one of the first style and the first one of the
    second style is certain."""
    funcs = sorted((f for f in iter_functions(asm_dir) if f.insns and INIT_START <= f.addr < INIT_END), key=lambda f: f.addr)
    styled = [(k, epilogue_style(f.insns)) for k, f in enumerate(funcs)]
    styled = [(k, s) for k, s in styled if s]
    cut = [(p, q) for (p, s), (q, t) in zip(styled, styled[1:]) if s != t]
    if len(cut) != 1:
        return []
    p, q = cut[0]
    out = []
    for s, e in ((INIT_START, funcs[p + 1].addr), (funcs[q].addr, INIT_END)):
        out.append((f"auto/core_{hx(s)}.cpp:", [TP.fmt_line(".init", s, e)]))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--splits", type=Path, default=TP.SPLITS)
    ap.add_argument("--from", dest="lo", type=lambda x: int(x, 16), default=TB.TEXT_START)
    ap.add_argument("--to", dest="hi", type=lambda x: int(x, 16), default=TB.TEXT_END)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--why", type=lambda x: int(x, 16))
    ap.add_argument("--tsv", type=Path)
    ap.add_argument("--starts", type=Path, help="write the file starts that a split proves exactly here, for tu_data_ranges.py")
    ap.add_argument("--no-init", action="store_true", help="leave .init alone")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--out", type=Path, help="with --apply: write here instead of --splits")
    args = ap.parse_args()
    w = Walls(args.splits)
    ctx, addr = w.ctx, w.ctx.gap_addr
    if args.selftest:
        print("\n".join(selftest(w)))
        return
    if args.why:
        k = bisect.bisect_right(ctx.addrs, args.why) - 1
        for l in sorted((l for l in w.links if l.lo < k + 3 and l.hi > k - 3), key=lambda l: l.lo):
            print(f"link  {l.kind} {hx(ctx.addrs[l.lo])}..{hx(ctx.addrs[l.hi])} {l.why}" + (" (dropped)" if l in w._dropped() else ""))
        for s in sorted((s for s in w.splits if s.lo < k + 3 and s.hi > k - 3), key=lambda s: s.hi - s.lo)[:20]:
            print(f"split {s.kind} {hx(ctx.addrs[s.lo])}..{hx(addr(s.hi))} {s.why}")
        return
    if args.starts:
        args.starts.write_text("".join(f"{hx(ctx.addrs[k])}\n" for k in w.exact_starts() if k < ctx.n))
    header, keep, new, changed, old = rebuild(w, args.splits, args.lo, args.hi)
    init = [] if args.no_init else init_blocks()
    rows = []
    for name, lines, i, j in changed:
        ev = f"start: {evidence_text(w, i, True)} | end: {evidence_text(w, j, False)}"
        rows += [(name.rstrip(":"), sec, r[0], r[1], ev if sec == ".text" else "follows .text")
                 for sec, r in TP.sec_ranges(lines).items()]
    for name, lines in init:
        rows += [(name.rstrip(":"), sec, r[0], r[1], "E: stack frame style; section start or linker tables")
                 for sec, r in TP.sec_ranges(lines).items()]
    if args.tsv:
        args.tsv.write_text("unit\tsection\tstart\tend\tevidence\n" + "".join(
            f"{u}\t{s}\t{hx(a)}\t{hx(b)}\t{e}\n" for u, s, a, b, e in rows))
    done = sorted(TP.sec_ranges(b[1])[".text"][:2] for b in keep + new if ".text" in TP.sec_ranges(b[1]))
    done = sorted(done + list(ctx.an.existing))
    p, open_bytes = args.lo, 0
    for s, e in done + [(args.hi, args.hi)]:
        if s > p and s >= args.lo and p < args.hi:
            open_bytes += s - p
            print(f"undecided {hx(p)}-{hx(s)} {s - p:6} bytes, "
                  f"{w.rank[bisect.bisect_left(ctx.addrs, s)] - w.rank[bisect.bisect_left(ctx.addrs, p)]:3} functions")
        p = max(p, e)
    print(f"{len(new)} units from {hx(args.lo)} on, {len(changed)} of them new or changed; {open_bytes} bytes undecided")
    if args.apply:
        write(w, args.out or args.splits, header, keep + new + init)
        print("\n".join(TP.check_sdata2(ctx, keep + new)))


if __name__ == "__main__":
    main()
