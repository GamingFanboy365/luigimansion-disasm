#!/usr/bin/env python3
"""Evidence for file boundaries inside the data sections, used by tu_data_ranges.py.

1. Header copies (kind H). Nearly every source file of the game includes one
   header with constants that the compiler copies into the file, used or not.
   The copy is the first thing in the file's .data: six floats 1.0 (0x18
   bytes), in many files followed by 1.0 0.95 0.9 0.85 1.0 0.9 0.75 0.3
   (0x38 bytes together). USA has 281 copies, Japan 280. So a copy marks the
   start of a file's .data, and two objects with the start of a copy between
   them are in different files. The piece from one copy to the next is a
   `chunk`: one file with a copy, and perhaps files without one after it.
   The library files at the end of .data have no copies.

2. Alignment (link kind A). The linker starts every file's part of .rodata,
   .data, .bss and .sdata on an 8-byte boundary. An object that does not lie
   on one is therefore not the first of its file: it is in the same file as
   the object before it. .sbss is left out, one file there starts on a
   4-byte boundary. The other build gives the same proof for its own
   addresses.

3. Class tables (kind C). See add_class_rule().

4. Padding that differs between the builds. See padding_starts().

5. Files that show only data. A chunk that holds nothing of an applied unit
   and is one file by its own links is written to splits.txt as
   `auto/data_<start of .data>.cpp`. See data_units().

Usage:
    python3 tools/tu_headers.py                 # chunks, their owners, what is left
    python3 tools/tu_headers.py --selftest      # score every rule on known units
    python3 tools/tu_headers.py --text FILE.tsv # .text boundaries that follow from the copies
    --build GLMJ01 looks at the other build
"""

import argparse
import bisect
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterator, Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))

SIX = bytes.fromhex("3f800000" * 6)
FOURTEEN = SIX + bytes.fromhex("3f8000003f7333333f6666663f59999a3f8000003f6666663f4000003e99999a")
GLUE_SECTIONS = (".rodata", ".data", ".bss", ".sdata")
CLOSE_SECTIONS = (".rodata", ".data", ".bss", ".sdata", ".sbss", ".sdata2")


def hx(a: int) -> str:
    return f"{a:08X}"


# -- header copies -------------------------------------------------------------
def find_headers(dol, start: int, end: int) -> List[int]:
    """Addresses of the header copies in .data."""
    data, out, i = dol.read(start, end - start), [], 0
    while True:
        i = data.find(SIX, i)
        if i < 0:
            return out
        if (start + i) % 8 == 0:
            out.append(start + i)
            i += len(FOURTEEN if data.startswith(FOURTEEN, i) else SIX)
        else:
            i += 4


class Headers:
    def __init__(self, model):
        self.m = model
        lo, hi = model.sec_range[".data"]
        self.starts = find_headers(model.dol, lo, hi)
        self.hidden = [h for h in self.starts if h not in model.obj_index]      # no symbol starts there
        self.end = hi

    def chunk(self, addr: int) -> Optional[int]:
        """Number of the chunk that holds a .data address; -1 before the first copy, None outside .data."""
        lo, hi = self.m.sec_range[".data"]
        return bisect.bisect_right(self.starts, addr) - 1 if lo <= addr < hi else None

    def bounds(self, k: int) -> Tuple[int, int]:
        return self.starts[k], self.starts[k + 1] if k + 1 < len(self.starts) else self.end


def header_claims(model):
    """Raw claims of kind H: code that uses the copy itself. The copy is private to its file."""
    hs = set(model.headers.starts)
    out = []
    for f in model.funcs:
        r = model.region_of(f.addr)
        if r is None:
            continue
        q = "?" if f.addr in model.unproven else ""
        for b in {a.base for a in model.access[f.addr] if a.mode != "call"} & hs & set(model.obj_index):
            out.append((b, "H" + q, r, f"{f.name}: uses the file's own header copy"))
    return out


def add_header_rule(model, lay) -> Dict[str, int]:
    """Kind H for copies that no code uses. The copy goes to the unit of the object right
    after it when that unit is known and directly follows, in .text, the unit of the last
    known .data object before the copy. Without the second condition the copy could be all
    the data of a file between the two, followed by a file without a copy."""
    stats = Counter()
    known = sorted(a for a, x in lay.anchors.items() if x.obj.section == ".data")
    H = model.headers
    for h in H.starts:
        if h not in model.obj_index or h in lay.anchors:
            continue
        nxt = model.next_obj(model.objs[model.obj_index[h]])
        i = bisect.bisect_left(known, h)
        if nxt is None or H.chunk(nxt.addr) != H.chunk(h) or nxt.addr not in lay.anchors:
            stats["next object not known"] += 1
        elif i and lay.anchors[nxt.addr].region - lay.anchors[known[i - 1]].region > 1:
            stats["another file could lie between"] += 1
        else:
            model.raw[(h, "H")].append((lay.anchors[nxt.addr].region, "no other file fits before the next object"))
            stats["claimed"] += 1
    return dict(stats)


def header_test(model, lay) -> List[str]:
    """Rule 1 on what other evidence places."""
    H = model.headers
    first: Dict[int, List[int]] = defaultdict(list)
    for a, x in sorted(lay.anchors.items()):
        if x.obj.section == ".data" and x.kinds - {"H"}:
            first[H.chunk(a)].append(x.region)
    direct: Dict[int, set] = defaultdict(set)
    for b, k, r, _ in header_claims(model):
        if k == "H":
            direct[b].add(r)
    c = Counter()
    for k, h in enumerate(H.starts):
        if h in direct:
            if not first.get(k):
                c["no other object known"] += 1
            else:
                c["right" if direct[h] == {first[k][0]} else "WRONG"] += 1
    al = sum(1 for h in H.starts if h % 8 == 0)
    return [f"copies {len(H.starts)}, on 8-byte boundaries {al}, inside another symbol {len(H.hidden)}",
            f"copies used by code: unit of the user is the unit of the first known object after the copy: "
            f"right {c['right']}, WRONG {c['WRONG']}, no other object known {c['no other object known']}"]


# -- alignment -------------------------------------------------------------------
def glue_pairs(model, other=None) -> List[Tuple[int, int, str]]:
    """(object before, object, 'A') for objects that cannot be the first of a file.
    other: {object address: address in the other build}, plus the other build's object list."""
    out = []
    back = {}
    if other:
        back = {b: a for a, b in other.map.items()}
    for x, y in zip(model.objs, model.objs[1:]):
        if x.section != y.section or y.section not in GLUE_SECTIONS:
            continue
        if y.addr % 8:
            out.append((x.addr, y.addr, "A"))
        elif other and y.addr in other.map and other.map[y.addr] % 8:
            p = other.before(other.map[y.addr])
            if p is not None and back.get(p) == x.addr:
                out.append((x.addr, y.addr, "A"))
    return out


class Other:
    """The other build of the game: where its copies of our objects lie."""

    def __init__(self, src: str, dst: str):
        from port_symbols import Build, align, port_data, vote
        self.a, self.b = a, b = Build(src), Build(dst)
        pairs = align(a, b)[0]
        self.map = {k: v[0] for k, v in port_data(a, b, pairs, vote(a, b, pairs))[0].items()}
        self.addrs = sorted(o[0] for o in b.objects)
        # objects whose contents differ are not paired: take the name when both builds have it
        names = {o[2].name: o[0] for o in b.objects if not o[2].name.startswith("lbl_")}
        used = set(self.map.values())
        for addr, _, sym in a.objects:
            if addr not in self.map and names.get(sym.name, 0) and names[sym.name] not in used:
                self.map[addr] = names[sym.name]

    def before(self, addr: int) -> Optional[int]:
        i = bisect.bisect_left(self.addrs, addr) - 1
        return self.addrs[i] if i >= 0 else None


def glue_test(model, lay) -> List[str]:
    """Neighbouring objects of two different units: does the second one start on 8 bytes?"""
    c: Dict[str, Counter] = defaultdict(Counter)
    bad = []
    for x, y in zip(model.objs, model.objs[1:]):
        if x.section != y.section:
            continue
        a, b = lay.anchors.get(x.addr), lay.anchors.get(y.addr)
        if a is None or b is None:
            continue
        k = ("same unit" if a.region == b.region else "other unit", y.addr % 8 == 0)
        c[x.section][k] += 1
        if k == ("other unit", False):
            bad.append(f"  {x.section} {hx(y.addr)} {y.name} ({model.regions[b.region].label()}) follows {x.name} "
                       f"({model.regions[a.region].label()})")
    out = [f"{'section':9}{'new unit, on 8':>16}{'new unit, NOT on 8':>20}{'same unit, on 8':>17}{'same unit, not on 8':>21}"]
    for sec, d in c.items():
        out.append(f"{sec:9}{d['other unit', True]:>16}{d['other unit', False]:>20}{d['same unit', True]:>17}"
                   f"{d['same unit', False]:>21}" + ("" if sec in GLUE_SECTIONS else "   (not used)"))
    return out + bad


# -- padding between files ---------------------------------------------------------
def fixed_pairs(model, other) -> Iterator[Tuple[int, int, int, int, int]]:
    """Neighbours a, b in one section, a with the same contents in both builds:
    (a, b, distance here, distance in the other build, bytes of a without zeros at the end).
    Zeros at the end don't count, a symbol may include padding. Pointers must lead to the
    same thing; to one that has no pair, or into the middle of one, the contents differ."""
    lo, hi = model.objs[0].addr & 0xFF000000, 0x81800000
    fmap = {}
    mine = {f.name: f.addr for f in model.funcs}
    for f in other.b.funcs:
        if f.name in mine:
            fmap[mine[f.name]] = f.addr

    def same(a, b, n, m):
        x, y = model.dol.read(a, n).rstrip(b"\0"), other.b.dol.read(b, m).rstrip(b"\0")
        n = -(-max(len(x), len(y)) // 4) * 4
        x, y = x.ljust(n, b"\0"), y.ljust(n, b"\0")
        for k in range(0, n, 4):
            u, v = int.from_bytes(x[k:k + 4], "big"), int.from_bytes(y[k:k + 4], "big")
            if u != v and not (lo <= u < hi and v in (other.map.get(u), fmap.get(u))):
                return 0
        return n

    for x, y in zip(model.objs, model.objs[1:]):
        if x.section != y.section or x.section not in (".rodata", ".data"):
            continue
        a, b = other.map.get(x.addr), other.map.get(y.addr)
        if a is None or b is None or b <= a or other.before(b) != a:
            continue
        n = same(x.addr, a, y.addr - x.addr, b - a)
        if n:
            yield x.addr, y.addr, y.addr - x.addr, b - a, n


def padding_starts(model, other) -> List[int]:
    """Kind D: .data objects that start a file, because the padding before them differs
    between the builds. Inside an object file every offset is fixed: after the same bytes
    the next object comes at the same distance. Only the linker, which aligns the start of
    each file's part, can put another number of bytes there."""
    return [b for a, b, d, e, _ in fixed_pairs(model, other) if d != e and model.obj_at(b).section == ".data"]


def padding_test(model, lay, other) -> List[str]:
    same, right, wrong, unknown = 0, [], [], []
    for a, b, d, e, n in fixed_pairs(model, other):
        x, y = lay.anchors.get(a), lay.anchors.get(b)
        one_unit = x is not None and y is not None and x.region == y.region
        if d == e:
            same += one_unit
            continue
        line = f"  {hx(b)} {model.obj_at(b).name}: {d - n} and {e - n} bytes of padding after {model.obj_at(a).name}"
        if b in model.headers.starts or x is not None and y is not None and not one_unit:
            right.append(line)
        elif one_unit:
            wrong.append(line)
        else:
            unknown.append(line)
    return [f"neighbours in one unit after the same bytes: same distance {same}, other distance {len(wrong)}",
            f"other distance: known file start (header copy or two units) {len(right)}, WRONG {len(wrong)}, "
            f"not known {len(unknown)}"] + wrong + unknown + ["  known:"] + right


# -- class tables ------------------------------------------------------------------
def chunk_window(model, lay, k: int, skip: Optional[int] = None) -> Tuple[int, int]:
    """Regions that can own data of chunk k, from the known objects of the chunks around it."""
    H = model.headers
    lo, hi = 0, len(model.regions) - 1
    for a in lay.by_sec[".data"]:
        c = H.chunk(a.obj.addr)
        if a.region == skip:
            continue
        if c < k:
            lo = max(lo, a.region)
        elif c > k:
            hi = min(hi, a.region)
    return lo, hi


def class_hints(model, links, v: int, skip=()) -> set:
    """Regions of the code that refers to vtable v and of the functions that occur only in
    vtables of v's chunk."""
    if not hasattr(model, "_vt"):
        users, mem, where = defaultdict(set), defaultdict(set), defaultdict(set)
        vt = set(links.vtables)
        for f in model.funcs:
            for a in model.access[f.addr]:
                if a.mode != "call":
                    o = model.obj_at(a.addr)
                    if o is not None and o.addr in vt:
                        users[o.addr].add(f.addr)
        fa = set(model.func_addrs)
        for x in links.vtables:
            o = model.objs[model.obj_index[x]]
            for a in range(x + 8, x + o.size - 3, 4):
                w = model.dol.u32(a)
                if w in fa:
                    mem[x].add(w)
                    where[w].add(x)
        model._vt = users, mem, where
    users, mem, where = model._vt
    k = model.headers.chunk(v)
    fs = set(users.get(v, ())) | {f for f in mem[v] if all(model.headers.chunk(x) == k for x in where[f])}
    return {model.region_of(f) for f in fs if f not in skip} - {None}


def class_claim(model, links, lay, v: int, skip_region: Optional[int] = None) -> Optional[int]:
    lo, hi = chunk_window(model, lay, model.headers.chunk(v), skip_region)
    rs = {r for r in class_hints(model, links, v) if lo <= r <= hi}
    return next(iter(rs)) if len(rs) == 1 else None


def add_class_rule(model, links, lay) -> Dict[str, int]:
    """Kind C: a vtable that no other rule places. Its file is among the units that link
    order allows (chunk_window()); of the code that refers to the vtable and the functions
    that occur only in vtables of this chunk, all that lies in those units lies in one."""
    stats = Counter()
    for v in links.vtables:
        if v in lay.anchors or model.headers.chunk(v) in (-1, len(model.headers.starts) - 1):
            continue
        r = class_claim(model, links, lay, v)
        if r is None or not model.regions[r].applied:
            stats["no claim"] += 1
            continue
        model.raw[(v, "C")].append((r, "vtable: the only unit in link order with code of the class"))
        stats["claimed"] += 1
    return dict(stats)


def class_test(model, links, lay) -> List[str]:
    c, bad = Counter(), []
    for v in links.vtables:
        a = lay.anchors.get(v)
        if a is None or not a.kinds - {"C", "V"} or model.headers.chunk(v) in (-1, len(model.headers.starts) - 1):
            continue
        r = class_claim(model, links, lay, v, a.region)
        if r is None or not model.regions[r].applied:
            c["no claim"] += 1
        elif r == a.region:
            c["right"] += 1
        elif not model.regions[a.region].applied and abs(a.region - r) == 1:
            c["stretch"] += 1
        else:
            c["WRONG"] += 1
            bad.append(f"  wrong: {hx(v)} {a.obj.name}: {model.regions[r].label()}, known {model.regions[a.region].label()}")
    return [f"right {c['right']}, WRONG {c['WRONG']}, owned by the undecided stretch next to the core {c['stretch']}, "
            f"no claim {c['no claim']}"] + bad


# -- pointers ----------------------------------------------------------------------
def table_pairs(model, links) -> List[Tuple[int, int, str]]:
    """(table, object, 'R') for .data objects that are reached only through pointers in
    .data: no code refers to the object, and everything that points to it lies in its own
    chunk. Objects of other files are pointed to in the same way (scene and map tables),
    but then a header copy lies between."""
    m = model
    code = {o.addr for f in m.funcs for a in m.access[f.addr] if a.mode != "call"
            for o in [m.obj_at(a.addr)] if o is not None}
    refs: Dict[int, set] = defaultdict(set)
    skip = set(links.vtables) | links.records | set(m.switch_tables)
    for o in m.objs:
        if o.section not in (".rodata", ".data", ".sdata") or "data:string" in o.attrs or o.addr in skip:
            continue
        if "noreloc" in o.attrs:
            continue
        for a in range((o.addr + 3) & ~3, o.addr + o.size - 3, 4):
            w = m.dol.u32(a)
            if w in m.obj_index and w != o.addr:
                refs[w].add(o.addr)
    out = []
    for t, rs in refs.items():
        o = m.objs[m.obj_index[t]]
        if o.section != ".data" or t in code or t in skip or "data:string" in o.attrs:
            continue
        if {m.headers.chunk(x) for x in rs} == {m.headers.chunk(t)} and m.headers.chunk(t) >= 0:
            out += [(x, t, "R") for x in sorted(rs)]
    return out


def table_test(model, links, clo) -> List[str]:
    """Kind R against the groups that the other links build: one group, or two groups with
    code of different units."""
    c = Counter()
    for a, b, _ in table_pairs(model, links):
        x, y = clo.find(a), clo.find(b)
        if x == y:
            c["right"] += 1
        else:
            p, q = clo.regions(x), clo.regions(y)
            c["WRONG" if p and q and not p & q else "not known"] += 1
    return [f"right {c['right']}, WRONG {c['WRONG']}, not known {c['not known']}"]


# -- files by links alone --------------------------------------------------------------
class Closure:
    """Objects and functions joined into files: everything two things of one file must
    share, and everything that lies between two things of one file."""

    def __init__(self, model, links, extra=(), hide=()):
        self.m, self.p = model, {}
        m = model
        self.edges: List[Tuple[int, int, str]] = [e for e in list(links.pairs) + list(extra) if e[2] not in hide]
        hs = set(m.headers.starts)
        for f in m.funcs:
            for a in m.access[f.addr]:
                o = m.obj_at(a.addr) if a.mode != "call" else None
                if o is None:
                    continue
                if o.section == ".sdata2":
                    # an address is no load: it can be the end pointer of the array before the constant
                    if o.size in (4, 8) and a.mode != "addr" and a.addr == o.addr and o.name.startswith(("lbl_", "@")):
                        self.edges.append((f.addr, o.addr, "F"))
                elif m.is_literal(o) and o.addr not in m.switch_tables:
                    self.edges.append((f.addr, o.addr, "S"))
                b = m.obj_at(a.base)
                if b is not None and b.addr in m.pool_bases and b is not o and b.section == o.section \
                        and not (a.mode == "addr" and a.addr == m.obj_end(b) and m.next_obj(b) is o):
                    self.edges += [(f.addr, b.addr, "P"), (f.addr, o.addr, "P")]
                if a.base in hs and a.base in m.obj_index:
                    self.edges.append((f.addr, a.base, "H"))
        for (oa, k), lst in m.raw.items():
            if k in ("G", "G?", "I"):
                for _, why in lst:
                    f = m.func_by_name.get(why.split(":")[0])
                    if f is not None:
                        self.edges.append((f.addr, oa, k[0]))
        for t in m.switch_tables:
            o = m.objs[m.obj_index[t]] if t in m.obj_index else None
            for a in range(t, t + o.size, 4) if o is not None else ():
                w = m.dol.u32(a)
                i = bisect.bisect_right(m.func_addrs, w) - 1 if w else -1
                if i >= 0 and w < m.funcs[i].addr + m.funcs[i].size:
                    self.edges.append((m.funcs[i].addr, t, "J"))
        for a, b, k in self.edges:
            if k not in hide:
                self._join(a, b)
        order = [[f.addr for f in m.funcs]] + [[o.addr for o in m.objs if o.section == s] for s in CLOSE_SECTIONS]
        while any([self._fill(lst) for lst in order]):
            pass
        self.members: Dict[int, List[int]] = defaultdict(list)
        for a in list(self.p):
            self.members[self.find(a)].append(a)

    def find(self, a: int) -> int:
        self.p.setdefault(a, a)
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a

    def _join(self, a: int, b: int) -> bool:
        a, b = self.find(a), self.find(b)
        if a != b:
            self.p[max(a, b)] = min(a, b)
        return a != b

    def _fill(self, lst: List[int]) -> bool:
        span: Dict[int, List[int]] = {}
        for i, a in enumerate(lst):
            if a in self.p:
                span.setdefault(self.find(a), [i, i])[1] = i
        changed, reach = False, -1
        for lo, hi in sorted(span.values()):
            for i in range(max(lo, 0 if reach < lo else lo), hi):
                changed |= self._join(lst[i], lst[i + 1])
            reach = max(reach, hi)
        return changed

    def group(self, a: int) -> List[int]:
        return self.members.get(self.find(a), [a]) if a in self.p else [a]

    def regions(self, root: int) -> set:
        return {self.m.region_of(a) for a in self.members[root] if a not in self.m.obj_index} - {None}


def closure_test(model, clo: Closure) -> List[str]:
    """No joined group may hold two header copies, or code of two applied units."""
    hs = set(model.headers.starts)
    copies = Counter(clo.find(h) for h in hs if h in clo.p)
    spans = [sorted(model.regions[r].label() for r in clo.regions(x) if model.regions[r].applied) for x in clo.members]
    spans = [s for s in spans if len(s) > 1]
    first = Counter()
    data: Dict[int, int] = {}
    for a in clo.p:
        o = model.objs[model.obj_index[a]] if a in model.obj_index else None
        if o is not None and o.section == ".data":
            r = clo.find(a)
            data[r] = min(a, data.get(r, a))
    for h in hs:
        if h in clo.p:
            first["yes" if data[clo.find(h)] == h else "NO"] += 1
    return [f"groups {len(clo.members)}, with a header copy {len(copies)}, with TWO copies "
            f"{sum(1 for v in copies.values() if v > 1)}, copy is the group's first .data object: yes {first['yes']}, "
            f"NO {first['NO']}, groups with code of two applied units: {len(spans)}"] + ["  " + " + ".join(s) for s in spans]


class DataUnit:
    def __init__(self, name: str, ranges: Dict[str, Tuple[int, int]], how: str, regions):
        self.name, self.ranges, self.how, self.regions = name, ranges, how, regions

    def line(self) -> str:
        return f"{self.name} ({self.how}): " + ", ".join(f"{k} {hx(a)}-{hx(b)}" for k, (a, b) in self.ranges.items())

    def overlaps(self, other) -> bool:
        return any(sec in other.ranges and other.ranges[sec][0] < e and s < other.ranges[sec][1]
                   for sec, (s, e) in self.ranges.items())


def read_data_units(path: Path) -> List[DataUnit]:
    """The auto/data_* units a splits file has (ported from the other build)."""
    out = []
    for b in path.read_text().split("\n\n"):
        b = b.strip("\n")
        if b.startswith("auto/data_"):
            rg = {m[1]: (int(m[2], 16), int(m[3], 16))
                  for m in re.finditer(r"^\s+(\S+)\s+start:0x(\w+) end:0x(\w+)", b, re.M)}
            out.append(DataUnit(b.split(":")[0], rg, "from the splits file", None))
    return out


def drop_other_chunks(model, lay) -> int:
    """Claims W and N (who uses the variable) on .data that lies in another chunk than the
    data the unit certainly has. The unit's file cannot reach over the copy between them."""
    own: Dict[int, set] = defaultdict(set)
    for a in lay.by_sec[".data"]:
        if a.kinds - {"W", "N"}:
            own[a.region].add(model.headers.chunk(a.obj.addr))
    n = 0
    for a in lay.by_sec[".data"]:
        if not a.kinds - {"W", "N"} and own[a.region] and model.headers.chunk(a.obj.addr) not in own[a.region]:
            for k in a.kinds:
                model.raw.pop((a.obj.addr, k), None)
            n += 1
    return n


def free_of_overlap(model, units, fit) -> Tuple[list, List[str]]:
    """Data units whose ranges touch no unit's range and keep the order of .data everywhere."""
    out, notes = [], []
    for u in units:
        bad = None
        for sec, (s, e) in u.ranges.items():
            if s % 4 or e % 4:
                bad = f"{sec} {hx(s)}-{hx(e)} is not on 4-byte borders"
            for r in fit:
                if r.section == sec and r.start < e and s < r.end:
                    bad = f"{sec} {hx(s)}-{hx(e)} overlaps {model.regions[r.region].name}"
        lo, hi = u.regions[:2] if u.regions else (0, len(model.regions))
        for sec, (s, e) in u.ranges.items():
            if u.regions and sec != ".data" and any(r.section == sec and (r.region > hi and r.start < s or r.region < lo and r.start > s)
                                      for r in fit):
                bad = bad or f"{sec} {hx(s)}-{hx(e)} is out of order"
        if bad:
            notes.append(f"{u.name}: {bad}")
        else:
            out.append(u)
    return out, notes


def block_ranges(block: str) -> Dict[str, int]:
    out = {}
    for line in block.split("\n")[1:]:
        p = line.split()
        if len(p) > 2 and p[1].startswith("start:0x"):
            out[p[0]] = int(p[1][8:], 16)
    return out


def write_data_units(units, path: Path) -> List[str]:
    """Put the units into a splits file, at a place that keeps the order in every section."""
    blocks = [b for b in path.read_text().strip("\n").split("\n\n") if not b.startswith("auto/data_")]
    notes = []
    for u in sorted(units, key=lambda x: x.ranges[".data"][0]):
        after, before = 0, len(blocks)
        for i, b in enumerate(blocks[1:], 1):
            for sec, s in block_ranges(b).items():
                if sec in u.ranges:
                    if s < u.ranges[sec][0]:
                        after = max(after, i)
                    else:
                        before = min(before, i)
        if after >= before:
            notes.append(f"{u.name}: no place keeps the order of all sections")
            continue
        blocks.insert(after + 1, u.name + ":\n" + "\n".join(
            f"\t{sec:<11} start:0x{hx(a)} end:0x{hx(b)}" + (" align:4" if a % 8 else "")
            for sec, (a, b) in u.ranges.items()))
    path.write_text("\n\n".join(blocks) + "\n")
    return notes


def data_units(model, clo: Closure, links, lay, cuts=()) -> Tuple[List[DataUnit], List[str]]:
    """Files of which only the data can be shown. The piece of .data from one start of a
    file (a header copy, or a start found by padding_starts()) to the next is taken when
      - links and alignment join it into one group, so it is one file. A copy that is not
        joined to the rest is left out: it could be the only data of another file,
      - no object in it is placed in an applied unit, and the group holds no code of one,
      - no function of a unit that link order allows here refers to an object in it or
        belongs to a class whose table is in it.
    The group's objects in the other sections come with it."""
    m, H = model, model.headers
    out, notes = [], []
    starts = sorted(set(H.starts) | set(cuts))
    users: Dict[int, set] = defaultdict(set)
    for f in m.funcs:
        for a in m.access[f.addr]:
            if a.mode != "call":
                o = m.obj_at(a.addr)
                if o is not None and o.section == ".data":
                    users[o.addr].add(m.region_of(f.addr))
    data = [o for o in m.objs if o.section == ".data"]
    vtables = set(links.vtables)
    for s, e in zip(starts, starts[1:]):
        objs = [o.addr for o in data if s <= o.addr < e]
        if not objs or objs[0] != s:
            continue
        if any(p[0] == "in" and m.regions[p[1]].applied for p in (lay.locate(".data", a) for a in objs)):
            continue
        alone = len(objs) > 1 and s in H.starts and clo.find(s) != clo.find(objs[1])
        if alone:
            objs = objs[1:]
        roots = {clo.find(a) for a in objs}
        text = {r for x in roots for r in clo.regions(x) if m.regions[r].applied}
        lo, hi = chunk_window(m, lay, H.chunk(s))
        near = {r for a in objs for r in users.get(a, ()) if r is not None and lo <= r <= hi and m.regions[r].applied}
        near |= {r for a in objs if a in vtables for r in class_hints(m, links, a)
                 if lo <= r <= hi and m.regions[r].applied}
        why = None
        if len(objs) == 1 and s in H.starts and objs[0] == s:
            why = "only a header copy"
        elif len(roots) > 1:
            why = f"{len(roots)} pieces not joined by links"
        elif text:
            why = "code of " + ", ".join(m.regions[r].label() for r in sorted(text))
        elif near:
            why = "used by " + ", ".join(m.regions[r].label() for r in sorted(near)) + ", which link order allows"
        name = m.objs[m.obj_index[s]].name
        if why:
            notes.append(f"{hx(s)}-{hx(e)} ({e - s:#x}) {name}: {why}")
            continue
        root = roots.pop()
        ranges = {}
        for sec in CLOSE_SECTIONS[:-1]:
            mem = sorted(a for a in clo.members[root] if a in m.obj_index and m.objs[m.obj_index[a]].section == sec)
            if mem:
                ranges[sec] = (mem[0], m.obj_end(m.objs[m.obj_index[mem[-1]]]))
        ranges.setdefault(".data", (objs[0], e))        # one object without links
        out.append(DataUnit(f"auto/data_{hx(objs[0])}.cpp", ranges,
                            ("after the header copy" if alone else "header copy") if s in H.starts else "padding differs between the builds",
                            (lo, hi, sorted(m.regions[r].label() for r in clo.regions(root)))))
    return out, notes


def text_hints(model, groups, lay) -> List[str]:
    """Functions tied to .data chunks, for .text boundaries: between two functions tied to
    different chunks lies a file boundary."""
    out = ["unit\tlast function of a file\taddress\tchunk\tfirst function of a later file\taddress\tchunk\t"
           "functions between"]
    last = None
    n = len(model.headers.starts) - 1       # the last chunk is library data without copies
    for i, f in enumerate(model.funcs):
        ks = {model.headers.chunk(a) for a in groups.group(f.addr) if a in model.obj_index} - {None}
        if len(ks) != 1:
            continue
        k = ks.pop()
        if last is not None and last[1] != k and 0 <= last[1] < n and 0 <= k:
            j, c, g = last
            out.append("\t".join([model.regions[model.region_of(f.addr)].label()
                                  if model.region_of(f.addr) == model.region_of(g.addr) else "two units",
                                  g.name, hx(g.addr), hx(model.headers.starts[c]), f.name, hx(f.addr),
                                  hx(model.headers.starts[k]), str(i - j - 1)]))
        last = (i, k, f)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--build", default="GLME01")
    ap.add_argument("--selftest", action="store_true", help="score every rule on known units")
    ap.add_argument("--text", type=Path, help="write the .text boundaries that follow from the header copies here")
    args = ap.parse_args()
    import tu_data_ranges as TD
    root = TD.ROOT
    model = TD.Model(root / "orig" / args.build / "sys/main.dol", root / "config" / args.build / "symbols.txt",
                     root / "config" / args.build / "splits.txt", root / "build" / args.build / "asm")
    ev = TD.gather(model, "GLME01" if args.build == "GLMJ01" else "GLMJ01", args.selftest)
    lay = TD.solve(model, TD.HIGH_KINDS, ev.links)[0]
    if args.selftest:
        print("\n".join(ev.tests))
        return
    if args.text:
        args.text.write_text("\n".join(text_hints(model, ev.groups, lay)) + "\n")
    H = model.headers
    units: Dict[int, set] = defaultdict(set)
    for a in lay.by_sec[".data"]:
        units[H.chunk(a.obj.addr)].add(a.region)
    for k, h in enumerate(H.starts):
        lo, hi = H.bounds(k)
        print(f"{hx(lo)}-{hx(hi)}: " + (", ".join(model.regions[r].label() for r in sorted(units[k])) or "no unit"))


if __name__ == "__main__":
    main()
