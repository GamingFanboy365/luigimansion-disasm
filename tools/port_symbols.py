#!/usr/bin/env python3
"""Port symbol names from one build of the game to another.

Both builds must have been split by dtk (`python3 configure.py --version X`,
`ninja`), so that build/<version>/asm is current. The only inputs are the two
executables, their dtk assembly and their symbols.txt files.

Functions
  Every instruction is reduced to its mnemonic and operands, with symbol
  references masked and branch targets made relative. Two functions with the
  same reduced text are an exact candidate. Candidates are aligned in link
  order (functions keep their order between builds of the same source):
    1. exact text that occurs once in each build, longest increasing run;
    2. exact text, in order, inside the gaps between those;
    3. what is left inside a gap is aligned by similarity (kind "similar").

Check
  Two exactly matched functions refer to matching things at the same
  instruction. Each such pair of references is a vote for "symbol a is symbol
  b". The votes are not used by the function alignment, so they test it: a
  matched function whose votes mostly point elsewhere is dropped and listed.

Rewritten functions
  A function whose code changed too much is matched (kind "role") only when it
  fills the same table slots, or is the one unmatched callee of the same callers.

Data
  An object is ported (name, start and size) when the votes for it agree, or when it lies between two
  such objects at the same distance from both and its bytes are the same
  (addresses are compared by what they point to); in .bss, where there are no bytes, the equal distance has
  to do. dtk's own guesses that fall inside a ported object are removed.

Splits (--splits)
  A range of a source file is ported when the symbols at both of its edges
  were matched. Where they were not, a range of the same unit and section that the
  target file already has stays, unless it holds something that lies elsewhere in
  the source build, or a ported range is in its way. Units keep
  the name they have in the source build, so the same file has the same name in
  every version.

    python3 tools/port_symbols.py --from GLME01 --to GLMJ01 --report
    python3 tools/port_symbols.py --from GLME01 --to GLMJ01 --apply
"""

import argparse
import bisect
import difflib
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from asmparse import iter_functions  # noqa: E402
from dol import Dol  # noqa: E402
from symtab import ASM_REF_RE, SymbolTable, asm_symbol_addr, is_auto  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SIMILAR_MIN = 0.70
BRANCH_RE = re.compile(r"\.L_([0-9A-F]{8})")


class Build:
    def __init__(self, version: str, root: Path = ROOT):
        self.version = version
        self.table = SymbolTable(root / f"config/{version}/symbols.txt")
        self.addr_of = {s.name: s.addr for s in self.table.symbols}
        self.dol = Dol(root / f"orig/{version}/sys/main.dol")
        self.funcs = sorted((f for f in iter_functions(root / f"build/{version}/asm") if f.insns),
                            key=lambda f: f.addr)
        self.at = {f.addr: f for f in self.funcs}
        self.exact = {}
        self.refs = {}
        for f in self.funcs:
            toks, refs = [], []
            for n, i in enumerate(f.insns):
                ops = []
                for op in i.ops:
                    m = BRANCH_RE.fullmatch(op)
                    if m:
                        op = f"L{(int(m[1], 16) - i.addr) // 4}"
                    else:
                        m = ASM_REF_RE.match(op)
                        r = self.lookup(m["sym"] if m else op)
                        if r is not None:
                            refs.append((n, r))
                            op = f"@{m['rel']}({m['reg']})" if m else "@"
                    ops.append(op)
                toks.append(f"{i.mn} {', '.join(ops)}")
            self.exact[f.addr] = tuple(toks)
            self.refs[f.addr] = refs
        self.objects = sorted((s.addr, s.size, s) for s in self.table.symbols
                              if s.type == "object" and s.section not in (".text", ".init"))
        self.obj_at = {a: s for a, _, s in self.objects}

    def lookup(self, text: str):
        if text.startswith(".L_") or re.fullmatch(r"-?(0x[0-9a-f]+|\d+)(\(r\d+\))?|c?r\d+|f\d+", text):
            return None
        base, off = text.strip('"'), 0
        m = re.match(r"^(.*?)\"?\s*([+-])\s*(0x[0-9a-fA-F]+|\d+)$", base)
        if m:
            base, off = m[1], int(m[3], 0) * (-1 if m[2] == "-" else 1)
        a = self.addr_of.get(base)
        if a is None:
            a = asm_symbol_addr(base, self.addr_of)
        return None if a is None else a + off


def lis(pairs):
    """Longest run of (i, j) increasing in both; pairs sorted by i."""
    tails, idx, prev = [], [], [None] * len(pairs)
    for k, (_, j) in enumerate(pairs):
        p = bisect.bisect_left(tails, j)
        if p == len(tails):
            tails.append(j)
            idx.append(k)
        else:
            tails[p] = j
            idx[p] = k
        prev[k] = idx[p - 1] if p else None
    out, k = [], idx[-1] if idx else None
    while k is not None:
        out.append(pairs[k])
        k = prev[k]
    return out[::-1]


def similarity(a, b):
    if not a or not b or min(len(a), len(b)) / max(len(a), len(b)) < 0.5:
        return 0.0
    ma, mb = [t.split(" ", 1)[0] for t in a], [t.split(" ", 1)[0] for t in b]
    return 0.5 * (difflib.SequenceMatcher(None, ma, mb, False).ratio()
                  + difflib.SequenceMatcher(None, a, b, False).ratio())


def align(A: Build, B: Build):
    ta, tb = [A.exact[f.addr] for f in A.funcs], [B.exact[f.addr] for f in B.funcs]
    ca, cb = Counter(ta), Counter(tb)
    pos_b = {t: j for j, t in enumerate(tb) if cb[t] == 1}
    uniq = [(i, pos_b[t]) for i, t in enumerate(ta) if ca[t] == 1 and t in pos_b]
    anchors = lis(uniq)
    match = {i: (j, "exact") for i, j in anchors}
    moved = sorted(set(uniq) - set(anchors))
    ids = {}
    ia = [ids.setdefault(t, len(ids)) for t in ta]
    ib = [ids.setdefault(t, len(ids)) for t in tb]

    def fill(bounds, step):
        for (i0, j0), (i1, j1) in zip(bounds, bounds[1:]):
            if i1 - i0 > 1 and j1 - j0 > 1:
                step(i0 + 1, i1, j0 + 1, j1)

    def exact_step(i0, i1, j0, j1):
        for m in difflib.SequenceMatcher(None, ia[i0:i1], ib[j0:j1], False).get_matching_blocks():
            for k in range(m.size):
                match[i0 + m.a + k] = (j0 + m.b + k, "exact")

    def similar_step(i0, i1, j0, j1):
        n, m = i1 - i0, j1 - j0
        if n * m > 40000:
            return
        s = [[similarity(ta[i0 + x], tb[j0 + y]) for y in range(m)] for x in range(n)]
        best = [[0.0] * (m + 1) for _ in range(n + 1)]
        for x in range(n - 1, -1, -1):
            for y in range(m - 1, -1, -1):
                v = s[x][y] if s[x][y] >= SIMILAR_MIN else -1
                best[x][y] = max(best[x + 1][y], best[x][y + 1], best[x + 1][y + 1] + v)
        x = y = 0
        while x < n and y < m:
            if s[x][y] >= SIMILAR_MIN and best[x][y] == best[x + 1][y + 1] + s[x][y]:
                match[i0 + x] = (j0 + y, "similar")
                x, y = x + 1, y + 1
            elif best[x][y] == best[x + 1][y]:
                x += 1
            else:
                y += 1

    def bounds():
        return [(-1, -1)] + sorted((i, j) for i, (j, _) in match.items()) + [(len(ta), len(tb))]

    fill(bounds(), exact_step)
    fill(bounds(), similar_step)
    pairs = {A.funcs[i].addr: (B.funcs[j].addr, k) for i, (j, k) in match.items()}
    return pairs, [(A.funcs[i].addr, B.funcs[j].addr) for i, j in moved if i not in match]


def vote(A: Build, B: Build, pairs):
    votes = defaultdict(Counter)
    for a, (b, kind) in pairs.items():
        if kind != "exact":
            continue
        for (na, ra), (nb, rb) in zip(A.refs[a], B.refs[b]):
            if na == nb:
                votes[ra][rb] += 1
    return votes


class Contents:
    """Compares objects of the two builds. Words that hold addresses are
    compared by what they point to, so a table of pointers only matches the
    table with the same targets."""

    def __init__(self, A: Build, B: Build, pairs, data):
        self.A, self.B, self.pairs, self.data = A, B, pairs, data
        self.starts = sorted(A.at)

    def target_ok(self, x: int, y: int):
        """True/False if the pair of addresses is known to match or not, else None."""
        if x in self.data:
            return self.data[x][0] == y
        k = bisect.bisect_right(self.starts, x) - 1
        if k < 0:
            return None
        f = self.starts[k]
        if x >= f + self.A.at[f].size or f not in self.pairs:
            return None
        g, kind = self.pairs[f]
        if kind == "exact" or x == f:
            return y - g == x - f
        return g <= y < g + self.B.at[g].size

    def same(self, a: int, b: int, size: int):
        """None if there are no bytes; False if different; else the number of
        words or bytes that say something (0 means only zeros or unknown pointers)."""
        ra, rb = self.A.dol.read(a, size), self.B.dol.read(b, size)
        if ra is None and rb is None:
            return None
        if ra is None or rb is None:
            return False
        if ra == rb:
            return size - ra.count(0)
        if (a | b) & 3:
            return False
        n = 0
        for o in range(0, size, 4):
            wa, wb = ra[o:o + 4], rb[o:o + 4]
            if wa == wb:
                n += any(wa)
                continue
            x, y = int.from_bytes(wa, "big"), int.from_bytes(wb, "big")
            if len(wa) < 4 or not (self.A.dol.is_mapped(x) and self.B.dol.is_mapped(y)):
                return False
            ok = self.target_ok(x, y)
            if ok is False:
                return False
            n += ok is True
        return n


def port_data(A: Build, B: Build, pairs, votes):
    data, split = {}, []
    fa = set(A.at)
    for a, c in votes.items():
        if a in fa or a not in A.obj_at:
            continue
        (b, n), total = c.most_common(1)[0], sum(c.values())
        if n == total or (n >= 3 and n / total >= 0.9):
            data[a] = (b, "votes")
        else:
            split.append((a, c.most_common(3)))
    # one target must not be claimed twice
    back = Counter(b for b, _ in data.values())
    data = {a: v for a, v in data.items() if back[v[0]] == 1}
    # order inside a section must be kept
    secs = defaultdict(list)
    for a in sorted(data):
        secs[A.obj_at[a].section].append((a, data[a][0]))
    kept, dropped = {}, []
    for lst in secs.values():
        good = set(lis(lst))
        for p in lst:
            if p in good:
                kept[p[0]] = (p[1], "votes")
            else:
                dropped.append(p)
    cont = Contents(A, B, pairs, dict(kept))
    by_sec = defaultdict(list)
    for a, size, s in A.objects:
        by_sec[s.section].append((a, size))
    for sec, objs in by_sec.items():
        anchors = [a for a, _ in objs if a in kept]
        for a, size in objs:
            if a in kept or not size:
                continue
            k = bisect.bisect_left(anchors, a)
            if k == 0 or k == len(anchors):
                continue
            lo, hi = anchors[k - 1], anchors[k]
            d = kept[lo][0] - lo
            if kept[hi][0] - hi != d:
                # the gap changed size: accept a unique content match near an end
                cands = [x for x in (d, kept[hi][0] - hi) if kept[lo][0] < a + x < kept[hi][0]]
                hits = [x for x in cands if size >= 8 and cont.same(a, a + x, size)]
                if len(hits) == 1:
                    kept[a] = (a + hits[0], "bytes")
                continue
            n = cont.same(a, a + d, size)
            t = B.obj_at.get(a + d)
            if A.obj_at[a].name.startswith("jumptable_") and (t is None or t.size != size):
                continue  # dtk finds jump tables from the code; trust its extent
            if n is not False:
                kept[a] = (a + d, "bytes" if n is not None else "gap")
    back = Counter(b for b, _ in kept.values())
    return {a: v for a, v in kept.items() if back[v[0]] == 1}, dropped, split


def new_name(name: str, addr: int):
    """Name for the target: keep real names, re-address auto names."""
    m = re.match(r"^(fn|lbl|jumptable|gap_\d+)_[0-9A-Fa-f]{8}(_\w+)?$", name)
    return f"{m[1]}_{addr:08X}{m[2] or ''}" if m else name


def apply_symbols(A: Build, B: Build, pairs, data):
    done = Counter()
    src = {s.addr: s for s in A.table.symbols if s.type in ("function", "object")}
    repeated = {n for n, c in Counter(s.name for s in A.table.symbols).items() if c > 1}
    syms = {}  # address -> list of symbols of the target
    for s in B.table.symbols:
        syms.setdefault(s.addr, []).append(s)
    names = B.table.names()

    def rename(t, name):
        # compiler-generated @N names say nothing across builds
        if is_auto(name) or not is_auto(t.name) or (name in names and name not in repeated):
            return
        t.name = name
        names.add(name)
        done[t.type] += 1

    for a, (b, _) in pairs.items():
        for t in syms.get(b, []):
            if t.type == "function" and a in src:
                rename(t, src[a].name)
    spans, cont = [], Contents(A, B, pairs, data)
    for a, (b, _) in sorted(data.items()):
        s, size = src[a], src[a].size
        if s.name.startswith("jumptable_"):
            continue
        raw = B.dol.read(b, 8)
        if raw and raw[:4] == b"RARC":
            size = int.from_bytes(raw[4:8], "big")  # archives carry their own size
        elif cont.same(a, b, size) is False and a + size in data and not is_auto(s.name) \
                and data[a + size][0] > b:
            size = data[a + size][0] - b  # changed contents, but the object after it is known
        elif cont.same(a, b, size) is False:
            for t in syms.get(b, []):  # changed contents: keep the target's own extent
                if t.type == "object":
                    rename(t, s.name)
            continue
        attrs = re.sub(r"size:0x[0-9A-Fa-f]+", f"size:0x{size:X}", s.attrs)
        spans.append((b, size, s, attrs))
    # no two ported objects may overlap
    spans.sort()
    ok = [x for x, y in zip(spans, spans[1:] + [(1 << 32, 0, None, "")]) if x[0] + x[1] <= y[0]]
    done["overlapping"] = len(spans) - len(ok)
    starts = [x[0] for x in ok]
    for addr in list(syms):
        k = bisect.bisect_right(starts, addr) - 1
        if k >= 0 and starts[k] < addr < starts[k] + ok[k][1]:
            keep = [t for t in syms[addr] if not is_auto(t.name) or t.type == "label"]
            done["inner guesses removed"] += len(syms[addr]) - len(keep)
            syms[addr] = keep
    for b, size, s, attrs in ok:
        old = [t for t in syms.get(b, []) if t.type == "object"]
        name = new_name(s.name, b)
        if is_auto(s.name) and old:
            name = old[0].name
        elif not is_auto(s.name) and not (old and old[0].name == name):
            if name in names and name not in repeated:
                name = old[0].name if old else f"lbl_{b:08X}"
            else:
                done["object"] += 1
        names.add(name)
        t = type(s)(0, name, s.section, b, attrs)
        syms[b] = [x for x in syms.get(b, []) if x.type != "object"] + [t]
    # an auto symbol in front must not run into a ported object
    flat = sorted((t for v in syms.values() for t in v), key=lambda t: t.addr)
    prev = None
    for t in flat:
        if prev and t.type == "object" and prev.section == t.section and prev.addr + prev.size > t.addr > prev.addr:
            prev.attrs = re.sub(r"size:0x[0-9A-Fa-f]+", f"size:0x{t.addr - prev.addr:X}", prev.attrs)
            done["guesses shortened"] += 1
        if t.type == "object":
            prev = t
    B.table.path.write_text("\n".join(t.line() for t in flat) + "\n")
    return dict(done)


UNIT_RE = re.compile(r"^(\S.*):$")
RANGE_RE = re.compile(r"^\s+(\S+)\s+start:0x([0-9A-Fa-f]+) end:0x([0-9A-Fa-f]+)(.*)$")


def port_splits(A: Build, B: Build, pairs, data):
    """Ported .text ranges need both edges; the other sections follow the unit."""
    where = {a: b for a, (b, _) in {**pairs, **data}.items()}
    ends, done = {}, Counter()
    partners = {b: a for a, b in where.items()}
    for s in A.table.symbols:
        if s.addr in where and s.size:
            t = B.at[where[s.addr]].size if s.addr in pairs else s.size
            ends[s.addr + s.size] = where[s.addr] + t
    ctor = {A.dol.u32(a): a for a in ctor_slots(A)}
    ctor_b = {B.dol.u32(b): b for b in ctor_slots(B)}
    slot = {a: ctor_b[where[f]] for f, a in ctor.items() if where.get(f) in ctor_b}
    # the short .dtors list names one function twice, so its entries pair up by position
    da, db = ctor_slots(A, "_dtors"), ctor_slots(B, "_dtors")
    same = len(da) == len(db) and all(where.get(A.dol.u32(a)) == B.dol.u32(b) for a, b in zip(da, db))
    dtor = dict(zip(da, db)) if same else {}

    def edge(sec, start, end):
        if sec == ".dtors":
            return (dtor[start], dtor[start] + 4) if start in dtor and end == start + 4 else None
        if sec == ".ctors":
            return (slot[start], slot[start] + 4) if start in slot and end == start + 4 else None
        b0 = where.get(start)
        b1 = where.get(end, ends.get(end))
        if b0 is None or b1 is None or b0 >= b1:
            return None
        if sec in (".rodata", ".data", ".sdata") and b1 - b0 != end - start:
            # an object only the target has may belong to another file
            new = [o for o in B.objects if b0 <= o[0] < b1 and o[0] not in partners]
            if new:
                done[f"{sec} with objects only the target has"] += 1
                return None
        return b0, b1

    out, unit = [], None
    text = (root_of(A) / f"config/{A.version}/splits.txt").read_text().splitlines()
    units = []
    for line in text:
        m = UNIT_RE.match(line)
        if m and m[1] != "Sections":
            unit = (m[1], [])
            units.append(unit)
        m = RANGE_RE.match(line)
        if m and unit:
            unit[1].append((m[1], int(m[2], 16), int(m[3], 16), m[4]))
    # what the target file has, for ranges whose edges were not matched
    old, cur = {}, None
    for line in (root_of(B) / f"config/{B.version}/splits.txt").read_text().splitlines():
        m = UNIT_RE.match(line)
        cur = m[1] if m else cur
        m = RANGE_RE.match(line)
        if m and cur not in (None, "Sections"):
            old[cur, m[1]] = (int(m[2], 16), int(m[3], 16)), m[4]
    ported = {(name, sec): edge(sec, start, end) for name, ranges in units for sec, start, end, _ in ranges}
    done.clear()
    free = defaultdict(list)
    for (_, sec), e in ported.items():
        if e is not None:
            free[sec].append(e)
    used = defaultdict(list)
    for name, ranges in units:
        got = []
        for sec, start, end, rest in ranges:
            e = edge(sec, start, end)
            if sec == ".text" and e is None:
                got = None
                break
            if e is None and sec not in (".text", ".ctors", ".dtors") and (name, sec) in old \
                    and not any(x < old[name, sec][0][1] and old[name, sec][0][0] < y for x, y in free[sec]):
                (x, y), al = old[name, sec]
                if all(start <= partners.get(o[0], start) < end for o in B.objects if x <= o[0] < y):
                    e, rest = (x, y), al
                    done["kept from the target file"] += 1
            if e is None or any(x < e[1] and e[0] < y for x, y in used[sec]):
                done[f"{sec} dropped"] += 1
                continue
            got.append((sec, *e, rest))
        if not got:
            done["units dropped"] += 1
            continue
        done["units"] += 1
        out.append(f"\n{name}:")
        for sec, x, y, rest in got:
            used[sec].append((x, y))
            out.append(f"\t{sec:<11} start:0x{x:08X} end:0x{y:08X}{rest}")
    path = root_of(B) / f"config/{B.version}/splits.txt"
    head = path.read_text().split("\n\n", 1)[0].rstrip()
    path.write_text(head + "\n" + "\n".join(out) + "\n")
    return dict(done)


def ctor_slots(build: Build, table="_ctors"):
    a = build.addr_of.get(table)
    out = []
    while a is not None and build.dol.u32(a):
        out.append(a)
        a += 4
    return out


def root_of(build: Build) -> Path:
    return build.table.path.parents[2]


def same_role(A: Build, B: Build, pairs, data):
    """Rewritten functions: matched when they fill the same slots.

    Every pointer to the function in a matched table must sit at the same
    offset as a pointer to one single unmatched function of the target. With
    no such pointer, every caller must be matched and call exactly one
    unmatched function in each build."""
    taken = {b for b, _ in pairs.values()}
    slots = defaultdict(set)
    for a, (b, _) in data.items():
        size = A.obj_at[a].size
        ra, rb = A.dol.read(a, size), B.dol.read(b, size)
        if a & 3 or not ra or not rb:
            continue
        for o in range(0, size - 3, 4):
            x, y = int.from_bytes(ra[o:o + 4], "big"), int.from_bytes(rb[o:o + 4], "big")
            if x in A.at and x not in pairs:
                slots[x].add(y)
    callers, callees_b = defaultdict(set), {}
    for f, refs in A.refs.items():
        for _, r in refs:
            if r in A.at and r not in pairs:
                callers[r].add(f)
    for f, refs in B.refs.items():
        callees_b[f] = {r for _, r in refs if r in B.at and r not in taken}
    found = {}
    for a in A.at:
        if a in pairs:
            continue
        if slots.get(a):
            cand = slots[a]
        elif callers[a] and all(f in pairs for f in callers[a]):
            if any(sum(f in callers[g] for g in callers) != 1 for f in callers[a]):
                continue
            sets = [callees_b[pairs[f][0]] for f in callers[a]]
            if any(len(x) != 1 for x in sets):
                continue
            cand = set().union(*sets)
        else:
            continue
        if len(cand) == 1 and next(iter(cand)) in B.at and not cand & taken:
            found[a] = (next(iter(cand)), "role")
    back = Counter(b for b, _ in found.values())
    return {a: v for a, v in found.items() if back[v[0]] == 1}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from", dest="src", required=True)
    ap.add_argument("--to", dest="dst", required=True)
    ap.add_argument("--report", action="store_true", help="list unmatched, changed and rejected functions")
    ap.add_argument("--tsv", type=Path, help="write every match: section, from, to, kind, name")
    ap.add_argument("--apply", action="store_true", help="write names and object boundaries to the target's symbols.txt")
    ap.add_argument("--splits", action="store_true", help="add the source build's units to the target's splits.txt")
    args = ap.parse_args()
    A, B = Build(args.src), Build(args.dst)
    pairs, moved = align(A, B)
    votes = vote(A, B, pairs)

    good = bad = 0
    rejected = []
    for a in list(pairs):
        c = votes.get(a)
        if not c:
            continue
        ok, total = c[pairs[a][0]], sum(c.values())
        good += ok
        bad += total - ok
        if ok * 2 < total:
            rejected.append((a, pairs[a], c.most_common(2)))
            del pairs[a]
    # a rejected match may only have been outvoted by another rejected one
    votes = vote(A, B, pairs)
    for r in list(rejected):
        a, (b, kind), _ = r
        if votes.get(a) and set(votes[a]) == {b}:
            pairs[a] = (b, kind)
            rejected.remove(r)
    votes = vote(A, B, pairs)
    # functions the order alignment missed, but every reference agrees on
    taken = {b for b, _ in pairs.values()}
    by_votes = 0
    for a, c in votes.items():
        if a in A.at and a not in pairs and len(c) == 1:
            b = next(iter(c))
            if b in B.at and b not in taken and similarity(A.exact[a], B.exact[b]) >= 0.5:
                pairs[a] = (b, "votes")
                taken.add(b)
                by_votes += 1
    data, dropped, split = port_data(A, B, pairs, vote(A, B, pairs))
    pairs.update(same_role(A, B, pairs, data))

    kinds = Counter(k for _, k in pairs.values())
    print(f"functions: {len(A.funcs)} in {A.version}, {len(B.funcs)} in {B.version}; matched {len(pairs)} {dict(kinds)}")
    print(f"reference votes on matched functions: {good} agree, {bad} disagree; {len(rejected)} matches rejected")
    print(f"exact unique functions out of link order: {len(moved)}")
    print(f"objects: {len(A.objects)} in {A.version}, {len(B.objects)} in {B.version}; "
          f"matched {len(data)} {dict(Counter(k for _, k in data.values()))}; "
          f"{len(split)} with split votes, {len(dropped)} out of order")

    names = {s.addr: s for s in A.table.symbols}
    if args.tsv:
        with args.tsv.open("w") as fh:
            for a, (b, k) in sorted({**pairs, **data}.items()):
                s = names.get(a)
                fh.write(f"{s.section if s else '?'}\t{a:08X}\t{b:08X}\t{k}\t{s.name if s else '?'}\n")
    if args.report:
        mb = {b for b, _ in pairs.values()}
        for title, fs in ((f"only in {A.version}", [f for f in A.funcs if f.addr not in pairs]),
                          (f"only in {B.version}", [f for f in B.funcs if f.addr not in mb])):
            print(f"\n{title}: {len(fs)}")
            for f in fs:
                print(f"  {f.addr:08X} {f.size:#6x} {f.name}")
        print("\nsimilar (changed code):")
        for a, (b, k) in sorted(pairs.items()):
            if k != "exact":
                print(f"  {a:08X} {b:08X} {k} {similarity(A.exact[a], B.exact[b]):.2f} "
                      f"{A.at[a].size:#x}->{B.at[b].size:#x} {A.at[a].name}")
        print("\nrejected:")
        for a, (b, k), c in rejected:
            print(f"  {a:08X} {b:08X} {k} {A.at[a].name} votes {[(hex(x), n) for x, n in c]}")
    if args.apply:
        print("applied", apply_symbols(A, B, pairs, data))
    if args.splits:
        print("splits", port_splits(A, B, pairs, data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
