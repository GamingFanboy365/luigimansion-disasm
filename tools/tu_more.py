#!/usr/bin/env python3
"""More evidence for file boundaries in .text, and the cores that follow from it.

tools/tu_boundaries.py, tools/tu_pins.py and tools/tu_cores.py place the source
files of main.dol from `__sinit` functions, literals and pooled addressing. Some
stretches between two cores stayed undecided. This tool adds further kinds of
evidence, tests each of them on the boundaries that are already certain, and
builds the cores of tu_cores.py again with the old and the new kinds together.

"Function k" is the k-th function of .text, "gap k" the place before it. A link
says that all functions from a to b are in one file, a split says that at least
one boundary lies between function a and function b.

Links

  DT  functions that nothing but one and the same data table refers to (a jump
      or callback table, not a vtable), neighbours in it at most 16 functions
      apart
  DU  the only function that uses such a table, with the nearest function in it
  CG  a function with three or more callers that all lie within 16 functions of
      it, with no reference to it from data
  VB  a .bss variable whose users all lie within 24 functions
  VM  a place that two or more variables span whose users lie within 8 functions,
      or three or more whose users lie within 16. One variable is not enough:
      see REJECTED in the self-test
  OV  the order rule (O of tu_pins.py) with vtables, their RTTI records and
      class-name strings (link groups of tools/tu_data_ranges.py) and with
      function tables as objects, next to the literals: when an object of a
      later function lies below an object of an earlier one, all the functions
      between the two are in one file
  POV the pool rule (PO of tu_pins.py) for the same objects: the base of pooled
      addressing is the start of its file's part of the section, so an object at
      or above it that belongs to an earlier function is in that same file

Splits

  PBL a string literal below a pool base is in an earlier file than the code that
      uses the base
  PBV the same for the objects of a vtable
  PBT the same for a function table
  DR  a file has each class-name string only once, so two copies of one are in
      two files

A vtable counts for the functions that are in no other vtable; destructors,
thunks and class templates are left out (the compiler puts the weak ones into the
first file that needs them), and so are vtables whose functions are more than 20
(DR: 60) functions apart. A table counts for the functions that are in no other
data, when there are at least two of them.

Usage:
    python3 tools/tu_more.py --selftest     # score every kind
    python3 tools/tu_more.py --report       # the stretches that stay undecided, with their evidence
    python3 tools/tu_more.py                # list the cores that change
    python3 tools/tu_more.py --write FILE   # write a splits file with the new cores
    python3 tools/tu_more.py --apply        # the same into config/GLME01/splits.txt
    --range START END                       # use the new evidence only inside these addresses
    --without CG,VB,VM                      # leave kinds out
    --tsv FILE                              # the ranges of the changed cores

DT, DU, OV, POV and the splits follow from how the compiler and the linker lay out a
file. CG, VB and VM are habits of the source ("a helper's callers sit together") that
hold in every tested place; their limits were chosen on the same binary that tests them.
Cores outside the range, and all cores the new evidence does not touch, keep their
lines. Data-section lines of a changed core are not written; run
tools/tu_data_ranges.py afterwards, as after tools/tu_cores.py.
"""

import argparse
import bisect
import random
import sys
from collections import defaultdict
from pathlib import Path
from typing import Dict, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tu_boundaries as TB  # noqa: E402
import tu_cores as TC  # noqa: E402
import tu_data_ranges as TD  # noqa: E402
import tu_pins as TP  # noqa: E402

hx = TP.hx
Ev = Tuple[int, int, str]     # functions a < b and the reason
DATA = (".data", ".sdata", ".rodata")
VARS = (".sbss", ".sdata", ".bss", ".data", ".rodata")
LINK_KINDS = ("DT", "DU", "CG", "VB", "VM", "OV", "POV")
SPLIT_KINDS = ("PBL", "PBV", "PBT", "DR")
LAST_GAME = 0x8019BE00


def spanned(links, n: int, least: int = 1) -> List[bool]:
    """For every gap: do at least `least` links span it?"""
    d = [0] * (n + 2)
    for a, b, _ in links:
        if a < b:
            d[a + 1] += 1
            d[b + 1] -= 1
    out, x = [], 0
    for k in range(n + 1):
        x += d[k]
        out.append(x >= least)
    return out


class More:
    def __init__(self, ctx, splits: Path, skip=()):
        self.c, self.m, self.skip = ctx, ctx.m, skip
        c, m = ctx, ctx.m
        # game code only, up to its last certain boundary: the runtime library lies behind it
        self.end = max(k for k in c.sure_boundaries() if c.gap_addr(k) <= LAST_GAME)
        self.group = {a: ms for ms in TD.Links(m).groups().values() for a in ms}
        self.users: Dict[int, set] = defaultdict(set)
        for i, a in enumerate(c.addrs):
            for ac in m.access[a]:
                if ac.mode != "call":
                    o = m.obj_at(ac.addr)
                    if o:
                        self.users[o.addr].add(i)
        self.owned = []     # (section, start, end, .text start, .text end) of every unit's data ranges
        for _name, lines in TP.read_blocks(splits)[1]:
            r = TP.sec_ranges(lines)
            if ".text" in r:
                self.owned += [(s, v[0], v[1]) + tuple(r[".text"][:2]) for s, v in r.items() if s != ".text"]
        self.literals = [("literal", l.section, l.addr, l.users[0], l.users[-1], l.kind) for l in c.an.lits.values()]
        self.vtables = self.vtable_objects(20)
        self.tables = self.function_tables(400, 2)
        self.cov: Dict[str, List[bool]] = {}
        self.links: Dict[str, List[Ev]] = {}
        self.splits: Dict[str, List[Ev]] = {}
        self.bad: Dict[str, list] = defaultdict(list)
        self.collect()

    # -- objects -------------------------------------------------------------

    def plain(self, o) -> bool:
        return not o.name.startswith(("__vt__", "__RTTI")) and o.addr not in self.c.an.lits

    def table_functions(self, o) -> List[int]:
        c, m = self.c, self.m
        fs = {c.index[w] for a in range((o.addr + 3) & ~3, m.obj_end(o) - 3, 4)
              for w in [m.dol.u32(a)] if w in c.index}
        return sorted(f for f in fs if len(c.data_refs[f]) == 1 and f not in c.in_vt)

    def function_tables(self, span: int, least: int):
        out = []
        for o in self.m.objs:
            if o.section in DATA and self.plain(o):
                fs = self.table_functions(o)
                if len(fs) >= least and fs[-1] - fs[0] <= span and fs[-1] < self.end:
                    out.append(("table", o.section, o.addr, fs[0], fs[-1], o.name))
        return out

    def vtable_owners(self, span: int, templates: bool = False) -> Dict[int, List[int]]:
        c, out = self.c, {}
        for v, own in c.own.items():
            own = [i for i in own if i not in c.thunks and not c.is_dtor[i]]
            if own and own[-1] - own[0] <= span and (templates or "<" not in c.vt_name[v]):
                out[v] = own
        return out

    def vtable_objects(self, span: int):
        out = []
        for v, own in self.vtable_owners(span).items():
            for a in self.group.get(v, [v]):
                o = self.m.obj_at(a)
                if o.section in DATA:
                    out.append(("vtable", o.section, a, own[0], own[-1], f"{self.c.vt_name[v]} {o.name}"))
        return out

    def order_ok(self, o, lo: int, hi: int) -> bool:
        """Can variable o belong to a file that holds functions lo..hi, given the data ranges known so far?"""
        a, b = self.c.addrs[lo], self.c.gap_addr(hi + 1)
        for sec, s, e, ts, te in self.owned:
            if sec == o.section and ((te <= a and s > o.addr) or (ts >= b and e <= o.addr)
                                     or (s <= o.addr < e and (te <= a or ts >= b))):
                return False
        return True

    # -- links ---------------------------------------------------------------

    def variables(self, reach: int, sections=VARS, check: bool = True) -> List[Ev]:
        out = []
        for a, us in self.users.items():
            o, us = self.m.obj_at(a), sorted(us)
            if o.section in sections and self.plain(o) and len(us) > 1 and us[-1] - us[0] <= reach \
                    and us[-1] < self.end and (not check or self.order_ok(o, us[0], us[-1])):
                out.append((us[0], us[-1], f"variable {o.name}"))
        return out

    def call_groups(self, reach: int, least: int) -> List[Ev]:
        c, out = self.c, []
        for t in range(self.end):
            rs = c.code_refs.get(t, ())
            if t in c.thunks or t in c.in_vt or c.data_refs.get(t) or len(rs) < least:
                continue
            a, b = min(min(rs), t), max(max(rs), t)
            if b - a <= reach and b < self.end:
                out.append((a, b, f"callers of {c.names[t]}"))
        return out

    def table_links(self, reach: int = 16):
        dt, du = [], []
        for o in self.m.objs:
            if o.section not in DATA or not self.plain(o):
                continue
            fs = self.table_functions(o)
            dt += [(a, b, f"table {o.name}") for a, b in zip(fs, fs[1:]) if b - a <= reach]
            us = sorted(self.users.get(o.addr, ()))
            if fs and len(us) == 1:
                n = min(fs, key=lambda f: abs(f - us[0]))
                if 0 < abs(n - us[0]) <= reach:
                    du.append((min(n, us[0]), max(n, us[0]), f"user of table {o.name}"))
        return dt, du

    @staticmethod
    def by_section(items):
        by = defaultdict(list)
        for it in items:
            by[it[1]].append(it)
        return by

    def order_links(self, items) -> List[Ev]:
        out = []
        for ls in self.by_section(items).values():
            first, w = 1 << 30, None
            for it in sorted(ls, key=lambda x: -x[2]):
                if first < it[4]:
                    out.append((first, it[4], f"{it[0]} {it[5]} {hx(it[2])} lies below {w[0]} {w[5]} {hx(w[2])}"))
                if it[3] < first:
                    first, w = it[3], it
        return out

    def base_links(self, items) -> List[Ev]:
        out, by = [], self.by_section(items)
        for (sec, b), us in self.c.good_bases.items():
            for it in by[sec]:
                if it[2] >= b and it[3] < us[0]:
                    out.append((it[3], us[0], f"{it[0]} {it[5]} {hx(it[2])} at or above base {sec} {hx(b)}"))
                if it[2] < b and it[4] > us[-1]:
                    out.append((us[-1], it[4], f"{it[0]} {it[5]} {hx(it[2])} below base {sec} {hx(b)}"))
        return out

    # -- splits --------------------------------------------------------------

    def base_splits(self, items):
        out, bad, by = [], [], self.by_section(items)
        for (sec, b), us in self.c.good_bases.items():
            below = [it for it in by[sec] if it[2] < b]
            bad += [(it[5], b) for it in below if it[4] >= us[0]]
            below = [it for it in below if it[4] < us[0]]
            if below:
                it = max(below, key=lambda x: x[4])
                out.append((it[4], us[0], f"{it[0]} {it[5]} {hx(it[2])} below base {sec} {hx(b)}"))
        return out, bad

    def twin_names(self, span: int = 60):
        copies = defaultdict(dict)
        for v, own in self.vtable_owners(span).items():
            for a in self.group.get(v, [v]):
                o = self.m.obj_at(a)
                s = self.m.dol.cstring(a) if o.section in DATA and "data:string" in o.attrs else None
                if s:
                    e = copies[o.section, s].setdefault(a, [1 << 30, -1])
                    e[0], e[1] = min(e[0], own[0]), max(e[1], own[-1])
        out, bad = [], []
        for (_sec, s), d in copies.items():
            ls = sorted(d.items())
            for (a1, (_, h1)), (a2, (l2, _)) in zip(ls, ls[1:]):
                if h1 < l2:
                    out.append((h1, l2, f"class name {s!r} at {hx(a1)} and {hx(a2)}"))
                else:
                    bad.append((s, a2))
        return out, bad

    def collect(self):
        n, L = self.c.n, self.links
        L["DT"], L["DU"] = self.table_links()
        L["CG"] = self.call_groups(16, 3)
        L["VB"] = self.variables(24, (".bss",))
        objs = self.literals + self.vtables + self.tables
        L["OV"] = self.order_links(objs)
        L["POV"] = self.base_links(self.vtables + self.tables)
        for k, ls in L.items():
            self.cov[k] = spanned(ls, n)
        L["VM"] = self.variables(16)
        self.cov["VM"] = [a or b for a, b in zip(spanned(self.variables(8), n, 2), spanned(L["VM"], n, 3))]
        for k, items in (("PBL", self.literals), ("PBV", self.vtables), ("PBT", self.tables)):
            self.splits[k], self.bad[k] = self.base_splits(items)
        self.splits["DR"], self.bad["DR"] = self.twin_names()

    def evidence(self, res, lo: int = 0, hi: int = 1 << 32):
        """tu_cores.evidence() with the new kinds; those only for functions inside lo..hi."""
        c = self.c
        links = [k for k in LINK_KINDS if k not in self.skip]
        splits = [k for k in SPLIT_KINDS if k not in self.skip]
        cov, sp = TC.evidence(c, res)
        a, b = bisect.bisect_left(c.addrs, lo), bisect.bisect_left(c.addrs, hi)
        cov = [x or (a < k < b and any(self.cov[s][k] for s in links)) for k, x in enumerate(cov)]
        sp = set(sp) | {(x, y) for s in splits for x, y, _ in self.splits[s] if a <= x and y < b}
        return cov, sorted(sp)


# -- self-test -----------------------------------------------------------------

def selftest(M: More, res) -> List[str]:
    c, end = M.c, M.end
    old = spanned([(l.lo, l.hi, "") for k in TP.TIER1_LINKS for l in c.links[k]], c.n)
    sure = [k for k in sorted(c.sure_boundaries()) if k <= end]
    openg = [k for k in range(1, end) if not old[k]]
    out = [f"certain boundaries (after a __sinit): {len(sure)}; gaps in game code that no old link spans: {len(openg)}"]
    # smallest places that old splits prove, without a certain boundary inside
    sp = set()
    for k in TP.SPLIT_KINDS:
        for s in c.splits.get(k, ()):
            g = [x for x in range(s.lo + 1, s.hi + 1) if not old[x]]
            if g and g[-1] < end:
                sp.add((g[0], g[-1]))
    sp = [s for s in sp if not any(o != s and s[0] <= o[0] and o[1] <= s[1] for o in sp)
          and not any(s[0] <= k <= s[1] for k in sure)]
    known = sorted((set(c.unit_edges) | set(sure)) - {0, c.n})

    def link_row(name, cov, n):
        hit = [k for k in sure if cov[k]]
        spanned_splits = [s for s in sp if all(cov[k] or old[k] for k in range(s[0], s[1] + 1))]
        share = sum(1 for k in openg if cov[k]) / len(openg)
        # chance for the splits: the same coverage pattern moved along .text
        rnd, tot = random.Random(1), 0
        for _ in range(20):
            d = rnd.randrange(50, end - 50)
            tot += sum(1 for s in sp if all(cov[1 + (k + d) % (end - 1)] or old[k] for k in range(s[0], s[1] + 1)))
        med = [hx(c.gap_addr(k)) for k in known if cov[k] and k not in sure and k < end]
        return (f"  {name:22} {n:5} links, {share:4.0%} of the open gaps; certain boundaries spanned {len(hit)} "
                f"(by chance {share * len(sure):.1f}); proven splits spanned {len(spanned_splits)} of {len(sp)} "
                f"(by chance {tot / 20:.1f})" + (f"; less certain unit edges spanned: {' '.join(med)}" if med else ""))

    out += ["", "links that are used"]
    for k in LINK_KINDS:
        out.append(link_row(k, M.cov[k], len(M.links[k])))
    allc = [any(M.cov[k][i] for k in LINK_KINDS) for i in range(c.n + 1)]
    out.append(link_row("all together", allc, sum(len(M.links[k]) for k in LINK_KINDS)))
    out += ["", "the variable kinds without the check against the known data ranges"]
    out.append(link_row("VB unchecked", spanned(M.variables(24, (".bss",), False), c.n), len(M.variables(24, (".bss",), False))))
    out.append(link_row("VM 2 within 8", spanned(M.variables(8, VARS, False), c.n, 2), len(M.variables(8, VARS, False))))
    out.append(link_row("VM 3 within 16", spanned(M.variables(16, VARS, False), c.n, 3), len(M.variables(16, VARS, False))))
    out += ["", "the same kinds with a longer reach than is used: how much room the limits have"]
    for r in (32, 48, 64):
        out.append(link_row(f"VB within {r}", spanned(M.variables(r, (".bss",)), c.n), len(M.variables(r, (".bss",)))))
    for r in (24, 32):
        out.append(link_row(f"VM 3 within {r}", spanned(M.variables(r), c.n, 3), len(M.variables(r))))
    for r in (24, 32, 48):
        out.append(link_row(f"CG within {r}", spanned(M.call_groups(r, 3), c.n), len(M.call_groups(r, 3))))
    out += ["", "REJECTED links (not used, listed so that nobody has to try them again)"]
    for r in (8, 16):
        out.append(link_row(f"one variable, {r}", spanned(M.variables(r), c.n), len(M.variables(r))))
    out.append(link_row("two variables, 12", spanned(M.variables(12), c.n, 2), len(M.variables(12))))
    for n in (1, 2):
        out.append(link_row(f"{n} or more callers, 16", spanned(M.call_groups(16, n), c.n), len(M.call_groups(16, n))))

    def split_row(name, ls, bad):
        con = [x for x in ls if all(old[k] for k in range(x[0] + 1, x[1] + 1))]
        both = [x for x in ls if all(old[k] or allc[k] for k in range(x[0] + 1, x[1] + 1))]
        hit = [x for x in ls if any(x[0] < k <= x[1] for k in known)]
        rnd, ch = random.Random(1), 0
        for _ in range(20):
            for x in ls:
                w = x[1] - x[0]
                s = rnd.randrange(0, end - w)
                ch += all(old[k] for k in range(s + 1, s + w + 1))
        return (f"  {name:4} {len(ls):4} splits, {len(bad)} in impossible order; inside code that old links prove to be one "
                f"file {len(con)} (by chance {ch / 20:.1f}), with the new links {len(both)}; {len(hit)} hold a known boundary")

    out += ["", "splits that are used"]
    for k in SPLIT_KINDS:
        out.append(split_row(k, M.splits[k], M.bad[k]))
    short = {k: [x for x in M.splits[k] if x[1] - x[0] <= 60] for k in SPLIT_KINDS}
    out += ["  the same, only splits of at most 60 functions"]
    for k in SPLIT_KINDS:
        out.append(split_row(k, short[k], []))

    out += ["", "each certain boundary hidden, and its two neighbours kept (test of tools/tu_cores.py)"]
    return out + hidden(M, res)


def hidden(M: More, res) -> List[str]:
    ctx, addr = M.c, M.c.gap_addr
    pins = TC.known_pins(ctx, res)
    edges = sorted(pins)
    cov0, sp0 = TC.evidence(ctx, res)
    cov, sp = M.evidence(res)
    rows = {n: dict.fromkeys(("an undecided stretch holds it", "only another boundary found, a core runs across it",
                              "nothing found, a core runs across it", "ruled out by a link"), 0) for n in ("old", "new")}
    size = {"old": 0, "new": 0}
    grown = 0
    for k in sorted(ctx.sure_boundaries()):
        j = edges.index(k) if k in pins else 0
        if j in (0, len(edges) - 1):
            continue
        win = {x: pins[x] for x in (edges[j - 1], edges[j + 1])}
        before, after = chosen(ctx, win, cov0, sp0), chosen(ctx, win, cov, sp)
        kept = widen(before, after, cov)
        for name, cv, ss in (("old", cov0, before), ("new", cov, kept)):
            q = [s for s in ss if s[0] <= k <= s[1]]
            key = 3 if cv[k] else 0 if q else 1 if ss else 2
            rows[name][list(rows[name])[key]] += 1
            size[name] += sum(addr(s[1]) - addr(s[0]) for s in q)
        grown += any(s[0] <= k <= s[1] for s in before) and not any(s[0] <= k <= s[1] for s in kept)
    return [f"  {n} kinds: " + ", ".join(f"{a} {b}" for a, b in rows[n].items())
            + f"; code left undecided around it {size[n]} bytes in all" for n in rows] + [
            f"  a core grew over the hidden boundary because of the new kinds: {grown}"]


# -- cores ---------------------------------------------------------------------

def chosen(ctx, pins, cov, splits):
    edges, out = sorted(pins), []
    for a, b in zip(edges, edges[1:]):
        out += TC.choose(TC.stretches_between(a, b, splits, cov), lambda s: ctx.gap_addr(s[1]) - ctx.gap_addr(s[0]))
    return out


def widen(before, after, cov):
    """Undecided stretches that are safe to use. Of two nested splits tu_cores.py keeps the narrow one,
    and the core next to it then runs over places the wide one had left open. Here a core may take
    functions of an old stretch only as far as links reach from its edge, so an old stretch only loses
    gaps that are spanned. What lies between two new stretches in one old stretch becomes a core when
    links make it one block. A stretch in no old one is a newly found boundary and is kept as it is."""
    out = [s for s in after if not any(x[0] <= s[1] and s[0] <= x[1] for x in before)]
    # an old stretch and all new ones it touches, taken together
    groups: List[list] = []
    for lo, hi, new in sorted([(a, b, False) for a, b in before] + [(a, b, True) for a, b in after if (a, b) not in out]):
        if groups and lo <= groups[-1][1]:
            groups[-1][1] = max(groups[-1][1], hi)
        else:
            groups.append([lo, hi, []])
        if new:
            groups[-1][2].append((lo, hi))
    for lo, hi, parts in groups:
        if not parts:
            out.append((lo, hi))        # cannot happen while old splits stay in the list
            continue
        free = [k for k in range(lo, hi + 1) if not cov[k]]
        parts = [list(p) for p in sorted(parts)]
        parts[0][0], parts[-1][1] = min(free), max(free)
        done = [parts[0]]
        for p in parts[1:]:
            if all(cov[k] for k in range(done[-1][1] + 1, p[0])):
                done.append(p)
            else:
                done[-1][1] = p[1]
        out += [tuple(p) for p in done]
    return sorted(out)


def cores_between(pins, walls) -> List[Tuple[int, int]]:
    ws = sorted(set(pins.values()) | set(walls))
    return [(x[1], y[0]) for x, y in zip(ws, ws[1:]) if x[1] < y[0]]


def new_blocks(ctx, res, walls, path: Path):
    """Blocks of the splits file with the cores between the stretches `walls`.
    Returns (header, blocks, changed cores, removed cores). A core with an unchanged range keeps its lines."""
    header, blocks = TP.read_blocks(path)
    old = {TP.sec_ranges(b[1])[".text"][:2]: b for b in blocks if b[0].startswith("auto/core_")}
    keep = [b for b in blocks if not b[0].startswith("auto/core_")]
    rngs = [TP.sec_ranges(b[1]) for b in keep]
    taken = [r[".text"][:2] for r in rngs if ".text" in r] + list(ctx.an.existing)
    alone = [ctx.gap_of(f) for f in {ctx.m.dol.u32(a) or 0 for a in range(TB.DTORS_START, TB.DTORS_END, 4)} if f]
    want = []
    for i, j in cores_between(TC.known_pins(ctx, res), walls):
        for k in sorted(k for k in alone if i <= k < j):
            want += [(i, k)] if i < k else []
            i = k + 1
        want += [(i, j)] if i < j else []
    want = [(i, j) for i, j in want
            if not any(x < ctx.gap_addr(j) and ctx.gap_addr(i) < y for x, y in taken)]
    ranges = {(ctx.gap_addr(i), ctx.gap_addr(j)): (i, j) for i, j in want}
    out = keep + [b for r, b in old.items() if r in ranges]
    rngs = [TP.sec_ranges(b[1]) for b in out]
    sd_taken = [r[".sdata2"][:2] for r in rngs if ".sdata2" in r]
    ct_taken = [r[".ctors"][:2] for r in rngs if ".ctors" in r]
    changed = []
    for (s, e), (i, j) in sorted(ranges.items()):
        if (s, e) in old:
            continue
        lines = [TP.fmt_line(".text", s, e)]
        ct = TP.ctors_of(ctx, s, e)
        if ct and not any(x < ct[1] and ct[0] < y for x, y in ct_taken):
            lines.append(TP.fmt_line(".ctors", *ct))
        sd = TP.sdata2_of(ctx, i, j, sd_taken)
        if sd:
            lines.append(TP.fmt_line(".sdata2", *sd))
            sd_taken.append(sd)
        changed.append((f"auto/core_{hx(s)}.cpp:", lines))
    TC.close_slivers(ctx, changed, sd_taken)
    return header, out + changed, changed, [(r, b) for r, b in old.items() if r not in ranges]


def write(header, blocks, dst: Path):
    order = [ln.split()[0] for ln in header[0][1]]

    def key(b):
        r = TP.sec_ranges(b[1])
        return r[".text"][0] if ".text" in r else (r[".init"][0] if ".init" in r else 0)

    out = [header[0][0]] + header[0][1] + [""]
    for name, lines in sorted(blocks, key=key):
        out += [name] + sorted(lines, key=lambda ln: order.index(ln.split()[0])) + [""]
    dst.write_text("\n".join(out))


def plan(M: More, res, lo: int, hi: int):
    """(old stretches, chosen new ones, the ones to use, old coverage, new coverage) with the new kinds in lo..hi"""
    c, pins = M.c, TC.known_pins(M.c, res)
    cov0, sp0 = TC.evidence(c, res)
    cov, sp = M.evidence(res, lo, hi)
    bad = [s for s in sp if all(cov[k] for k in range(s[0] + 1, s[1] + 1))]
    if bad:
        raise SystemExit("links and splits contradict each other: "
                         + ", ".join(f"{hx(c.gap_addr(a + 1))}-{hx(c.gap_addr(b))}" for a, b in bad))
    before, after = chosen(c, pins, cov0, sp0), chosen(c, pins, cov, sp)
    return before, after, widen(before, after, cov), cov0, cov


def grounds(M: More, res, lo: int, hi: int):
    """For the evidence of lo..hi: f(stretch) -> (stretches it replaces, link kinds that narrowed
    it, split kinds that prove it)."""
    c = M.c
    before, _, _, cov0, cov = plan(M, res, lo, hi)
    cuts = []
    for k in TP.SPLIT_KINDS + SPLIT_KINDS:
        ls = [(s.lo, s.hi, s.why) for s in c.splits.get(k, ())] if k not in SPLIT_KINDS else M.splits[k]
        for a, b, w in ls:
            g = [q for q in range(a + 1, b + 1) if not cov[q]]
            if g:
                cuts.append((g[0], g[-1], k, w))

    def f(s):
        was = [x for x in before if x[0] <= s[1] and s[0] <= x[1]]
        a, b = min([x[0] for x in was] + [s[0]]), max([x[1] for x in was] + [s[1]])
        links = [k for k in LINK_KINDS if k not in M.skip and any(M.cov[k][g] and not cov0[g] and cov[g] for g in range(a, b + 1))]
        proof = [(k, w) for x, y, k, w in cuts if s[0] <= x and y <= s[1]]
        return was, links, proof
    return f


def report(M: More, res, lo: int, hi: int) -> List[str]:
    c = M.c
    before, narrow, after, cov0, cov = plan(M, res, lo, hi)
    units = [TP.sec_ranges(b[1])[".text"][:2] for b in TP.read_blocks(TP.SPLITS)[1]
             if ".text" in TP.sec_ranges(b[1]) and not b[0].startswith("auto/core_")]
    addr = c.gap_addr

    def shown(s):
        return lo <= addr(s[0]) < hi and not any(x < addr(s[0]) and addr(s[1]) < y for x, y in units)
    before, after = [s for s in before if shown(s)], [s for s in after if shown(s)]

    def size(ls):
        return sum(addr(s[1]) - addr(s[0]) for s in ls)
    out = [f"undecided stretches {hx(lo)}-{hx(hi)}: before {len(before)}, {size(before)} bytes; "
           f"now {len(after)}, {size(after)} bytes, {sum(s[0] == s[1] for s in after)} exact"]
    ground = grounds(M, res, lo, hi)
    for s in after:
        was, links, proof = ground(s)
        state = "same" if s in was else ("was " + ", ".join(f"{hx(addr(x[0]))}-{hx(addr(x[1]))}" for x in was) if was
                                         else "NEW boundary, inside a former core")
        cand = sum(not cov[k] for k in range(s[0], s[1] + 1))
        out.append(f"{hx(addr(s[0]))}-{hx(addr(s[1]))} {addr(s[1]) - addr(s[0]):5} bytes, {s[1] - s[0]:2} functions, "
                   f"{cand:2} possible places  [{state}]")
        out += [f"      a boundary is certain in {hx(addr(x[0]))}-{hx(addr(x[1]))}, others in the stretch are possible"
                for x in narrow if s != x and s[0] <= x[0] and x[1] <= s[1]]
        out += [f"      boundary proven by {k}: {w}" for k, w in sorted(proof, key=lambda p: p[0] not in SPLIT_KINDS)[:2]]
        if s not in was:
            a, b = min([x[0] for x in was] + [s[0]]), max([x[1] for x in was] + [s[1]])
            for k in links:
                ls = [w for x, y, w in M.links[k] if any(x < g <= y and not cov0[g] for g in range(a, b + 1))]
                out += [f"      narrowed by {k}: {w}" for w in ls[:2]] + ([f"      {k}: and {len(ls) - 2} more"] if len(ls) > 2 else [])
    return out


def inside_units(M: More, res, lo: int, hi: int) -> List[str]:
    """Boundaries that the splits prove inside units whose two ends are placed."""
    c, out = M.c, []
    cov, sp = M.evidence(res, lo, hi)
    addr = c.gap_addr
    named = [(x, y, k + ": " + w) for k in SPLIT_KINDS for x, y, w in M.splits[k]]
    for name, lines in TP.read_blocks(TP.SPLITS)[1]:
        r = TP.sec_ranges(lines)
        if ".text" not in r or name.startswith("auto/core_") or not lo <= r[".text"][0] < hi:
            continue
        a, b = c.gap_of(r[".text"][0]), c.gap_of(r[".text"][1])
        pool = []
        for x, y, w in named:
            g = [k for k in range(x + 1, y + 1) if not cov[k]]
            if g and a < g[0] and g[-1] < b:
                pool.append((g[0], g[-1], w))
        for s in TC.choose([p[:2] for p in pool], lambda s: addr(s[1]) - addr(s[0])):
            w = next(p[2] for p in pool if p[:2] == s)
            out.append(f"{name[:-1]} {hx(r['.text'][0])}-{hx(r['.text'][1])}: a boundary "
                       + (f"at {hx(addr(s[0]))}" if s[0] == s[1] else f"in {hx(addr(s[0]))}-{hx(addr(s[1]))}") + f"  ({w})")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--splits", type=Path, default=TP.SPLITS)
    ap.add_argument("--range", nargs=2, type=lambda x: int(x, 16), default=(0x80003100, 1 << 32), metavar=("START", "END"))
    ap.add_argument("--without", default="", metavar="KINDS", help="leave kinds out, for example CG,VB,VM")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--write", type=Path)
    ap.add_argument("--tsv", type=Path)
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    TP.SPLITS = args.splits
    ctx = TP.Ctx(args.splits)
    res = TP.solve(ctx)
    M = More(ctx, args.splits, [k for k in args.without.split(",") if k])
    lo, hi = args.range
    if args.selftest:
        print("\n".join(selftest(M, res)))
        return
    if args.report:
        print("\n".join(report(M, res, lo, hi)))
        print("\nboundaries proven inside units whose two ends are placed (not applied):")
        print("\n".join(inside_units(M, res, lo, hi)))
        return
    final = plan(M, res, lo, hi)[2]
    header, blocks, changed, gone = new_blocks(ctx, res, final, args.splits)
    for (s, e), b in gone:
        print(f"- {b[0][:-1]} {hx(s)}-{hx(e)}")
    ground, rows = grounds(M, res, lo, hi), []

    def edge(k, side):
        s = next((s for s in final if s[side] == k), None)
        if s is None:
            return "edge of a known unit"
        was, links, proof = ground(s)
        if s in was:
            return "as before"
        return "+".join(links + sorted({k for k, _ in proof}, key=(TP.SPLIT_KINDS + SPLIT_KINDS).index))
    for name, lines in changed:
        s, e = TP.sec_ranges(lines)[".text"][:2]
        rows.append((name[:-1], ".text", f"0x{hx(s)}", f"0x{hx(e)}",
                     f"start: {edge(ctx.gap_of(s), 1)}; end: {edge(ctx.gap_of(e), 0)}"))
        print(f"+ {name[:-1]} {hx(s)}-{hx(e)}  {rows[-1][4]}")
    t0 = sum(r[1] - r[0] for r, _ in gone)
    t1 = sum(x[1] - x[0] for _, ls in changed for x in [TP.sec_ranges(ls)[".text"]])
    print(f"{len(gone)} cores replaced by {len(changed)}, {t1 - t0:+} bytes of .text")
    if args.tsv:
        args.tsv.write_text("unit\tsection\tstart\tend\tevidence\n" + "".join("\t".join(r) + "\n" for r in rows))
    dst = args.splits if args.apply else args.write
    if dst:
        write(header, blocks, dst)
        print("\n".join(TP.check_sdata2(ctx, blocks)))


if __name__ == "__main__":
    main()
