#!/usr/bin/env python3
"""Add the certain part of every undecided source file to splits.txt.

tools/tu_boundaries.py and tools/tu_pins.py prove that a file boundary exists
inside a stretch of functions, but often cannot say where in that stretch. Such
files were left out of splits.txt altogether. Their middle is not in doubt,
though: the functions between two such stretches lie between the two boundaries
wherever those are. That middle is the file's *core*.

A core is a lower bound. The real file also holds some of the functions next to
it, and those stay unassigned. As with every other unit, a core may turn out to
be more than one file when nothing inside it forces a split. Cores are named
`auto/core_<start>.cpp`, so that they cannot be taken for units with both ends
placed (`auto/tu_<start>.cpp`).

How a stretch is found. Every split of tu_pins.py (kinds L, P, Z and A) says
that a boundary sits in one of the gaps between two functions. Gaps that a link
(kinds L, O, P, PO, C, CW and the tail rule) spans are taken away, because the
functions on both sides are in one file. What is left, from the first possible
gap to the last, is the stretch. Of all stretches between two known boundaries
the tool keeps the largest set in which no two overlap (each then holds a
boundary of its own), and among those sets the one that leaves the least code
undecided.

Usage:
    python3 tools/tu_cores.py                 # list the cores
    python3 tools/tu_cores.py --selftest      # score the method on known units
    python3 tools/tu_cores.py --apply         # write them to config/GLME01/splits.txt
After --apply run `python3 configure.py && ninja`, then
`python3 tools/tu_data_ranges.py --apply` for the data sections, and build again.
"""

import argparse
import bisect
import sys
from pathlib import Path
from typing import Dict, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tu_boundaries as TB  # noqa: E402
import tu_pins as TP  # noqa: E402

hx = TP.hx
Stretch = Tuple[int, int]     # first and last gap a boundary can sit in
LINKS = TP.TIER1_LINKS + TP.CLASS_LINKS


def choose(stretches: List[Stretch], width) -> List[Stretch]:
    """The largest set of stretches that do not overlap; among equals the narrowest."""
    pool = sorted(set(stretches), key=lambda s: (s[1], -s[0]))
    small = [s for s in pool if not any(o != s and s[0] <= o[0] and o[1] <= s[1] for o in pool)]
    small.sort(key=lambda s: s[1])
    ends = [s[1] for s in small]
    best: List[Tuple[int, int, List[Stretch]]] = [(0, 0, [])]
    for i, s in enumerate(small):
        n, w, picked = best[bisect.bisect_left(ends, s[0], 0, i)]
        take = (n + 1, w - width(s), picked + [s])
        best.append(max(best[i], take, key=lambda b: b[:2]))
    return best[-1][2]


def stretches_between(a: int, b: int, splits, cov) -> List[Stretch]:
    out = []
    for lo, hi in splits:
        if lo < a or hi >= b:
            continue        # a known boundary may already account for it
        gaps = [k for k in range(lo + 1, hi + 1) if not cov[k]]
        if gaps:
            out.append((gaps[0], gaps[-1]))
    return out


def cores(ctx, pins: Dict[int, Stretch], cov, splits) -> List[Tuple[int, int]]:
    """Function index ranges [i, j). `pins`: known boundary -> the gaps it can sit in."""
    addr = ctx.gap_addr
    edges = sorted(pins)
    out = []
    for a, b in zip(edges, edges[1:]):
        pick = choose(stretches_between(a, b, splits, cov), lambda s: addr(s[1]) - addr(s[0]))
        walls = [pins[a]] + pick + [pins[b]]
        out += [(x[1], y[0]) for x, y in zip(walls, walls[1:]) if x[1] < y[0]]
    return out


def evidence(ctx, res):
    """Gaps that links span (with the tails that tu_pins.py moved), and all splits."""
    links = [l for k in LINKS for l in ctx.links.get(k, ())]
    links += [TP.Link(m["old"] - 1, m["new"] - 1, "T", "tail") for m in res.moves if m["new"] > m["old"]]
    splits = sorted({(s.lo, s.hi) for k in TP.SPLIT_KINDS for s in ctx.splits.get(k, ())})
    return TP.covered(links, ctx.n), splits


def known_pins(ctx, res) -> Dict[int, Stretch]:
    """Known boundaries. One that is only placed with medium confidence keeps its candidates,
    unless it is the edge of a unit that splits.txt already has."""
    pins = {0: (0, 0), ctx.n: (ctx.n, ctx.n)}
    unsure = {k: (min(r), max(r)) for k, _n, r, state in res.medium if state in ("open", "disputed") and r}
    for k in res.pins:
        pins[k] = unsure.get(k, (k, k)) if k not in ctx.unit_edges else (k, k)
    return pins


def selftest(ctx, res) -> List[str]:
    """Hide each sure boundary in turn. The stretch chosen instead must still hold it
    or, when nothing is chosen, the core runs across it (it is then several files)."""
    cov, splits = evidence(ctx, res)
    pins = known_pins(ctx, res)
    edges = sorted(pins)
    addr = ctx.gap_addr
    c = {"holds": 0, "beside": 0, "none": 0, "wrong": 0}
    notes = []
    for k in sorted(ctx.sure_boundaries()):
        if k not in pins:
            continue
        j = edges.index(k)
        if j in (0, len(edges) - 1):
            continue
        lo, hi = edges[j - 1], edges[j + 1]
        pick = choose(stretches_between(lo, hi, splits, cov), lambda s: addr(s[1]) - addr(s[0]))
        # a split that needs this boundary and no other, with the boundary itself ruled out
        if cov[k] and any(lo <= a < k <= b < hi for a, b in splits):
            c["wrong"] += 1
            notes.append(f"  ruled out by a link: {hx(addr(k))}")
        elif any(s[0] <= k <= s[1] for s in pick):
            c["holds"] += 1
        elif pick:
            c["beside"] += 1
        else:
            c["none"] += 1
    return ["each sure boundary hidden, and its two neighbours kept:",
            f"  a chosen stretch holds it: {c['holds']}",
            f"  only stretches that prove another boundary were chosen, so a core runs across it: {c['beside']}",
            f"  nothing found, so a core runs across it: {c['none']}",
            f"  a link rules out the true boundary (a wrong core edge): {c['wrong']}"] + notes


def close_slivers(ctx, new, taken):
    """Fewer than 8 bytes between a core's constants and the next range cannot be emitted on
    their own. When nothing uses them they are given to the core, which comes first in link
    order; when something does, the core goes without its constants."""
    used = sorted(l.addr for l in ctx.an.lits.values() if l.section == ".sdata2")
    starts = sorted(s for s, _ in taken)
    for name, lines in new:
        for i, ln in enumerate(lines):
            if ln.split()[0] != ".sdata2":
                continue
            s, e, _ = TP.sec_ranges([ln])[".sdata2"]
            j = bisect.bisect_left(starts, e)
            if j == len(starts) or not 0 < starts[j] - e < 8:
                continue
            n = starts[j]
            k = bisect.bisect_left(used, e)
            if k < len(used) and used[k] < n:
                print(f"{name} no .sdata2 range: the {n - e} bytes at {hx(e)} belong to other code")
                lines[i] = ""
            else:
                lines[i] = TP.fmt_line(".sdata2", s, n)
        lines[:] = [ln for ln in lines if ln]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--splits", type=Path, default=TP.SPLITS)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--apply", action="store_true", help="write the cores to the splits file")
    args = ap.parse_args()

    ctx = TP.Ctx(args.splits)
    res = TP.solve(ctx)
    if args.selftest:
        print("\n".join(selftest(ctx, res)))
        return
    header, blocks = TP.read_blocks(args.splits)
    blocks = [b for b in blocks if not b[0].startswith("auto/core_")]
    rngs = [TP.sec_ranges(b[1]) for b in blocks]
    taken = [r[".text"][:2] for r in rngs if ".text" in r]
    taken += list(ctx.an.existing)      # units that dtk splits out by itself
    sd_taken = [r[".sdata2"][:2] for r in rngs if ".sdata2" in r]
    ct_taken = [r[".ctors"][:2] for r in rngs if ".ctors" in r]
    cov, splits = evidence(ctx, res)
    new, total, one = [], 0, 0
    # __destroy_global_chain is listed in .dtors behind an entry of __init_cpp_exceptions.cpp,
    # but its code comes first. dtk can only order that when the function is a piece of its own.
    alone = [ctx.gap_of(f) for f in {ctx.m.dol.u32(a) or 0 for a in range(TB.DTORS_START, TB.DTORS_END, 4)} if f]
    pieces = []
    for i, j in cores(ctx, known_pins(ctx, res), cov, splits):
        for k in sorted(k for k in alone if i <= k < j):
            pieces += [(i, k)] if i < k else []
            i = k + 1
        pieces += [(i, j)] if i < j else []
    for i, j in pieces:
        s, e = ctx.gap_addr(i), ctx.gap_addr(j)
        if any(x < e and s < y for x, y in taken):
            continue
        lines = [TP.fmt_line(".text", s, e)]
        ct = TP.ctors_of(ctx, s, e)
        if ct and not any(x < ct[1] and ct[0] < y for x, y in ct_taken):
            lines.append(TP.fmt_line(".ctors", *ct))
        sd = TP.sdata2_of(ctx, i, j, sd_taken)
        if sd:
            lines.append(TP.fmt_line(".sdata2", *sd))
            sd_taken.append(sd)
        single = all(cov[k] for k in range(i + 1, j))
        one += single
        total += e - s
        new.append((f"auto/core_{hx(s)}.cpp:", lines))
        print(f"{hx(s)}-{hx(e)} {j - i:4} functions{'  one file for certain' if single else ''}"
              f"{'  .sdata2' if sd else ''}{'  .ctors' if ct else ''}")
    cut = [ln for ln in TP.link_crossings(ctx) if ln.startswith("  L:")]
    if cut:
        raise SystemExit("a file known to be one is cut in two; build from a list without cores first:\n" + "\n".join(cut))
    close_slivers(ctx, new, sd_taken)
    print(f"{len(new)} cores, {total:#x} bytes of .text, {one} certainly one file")
    if args.apply:
        order = [ln.split()[0] for ln in header[0][1]]
        kept = blocks + new

        def key(b):
            r = TP.sec_ranges(b[1])
            return r[".text"][0] if ".text" in r else (r[".init"][0] if ".init" in r else 0)

        kept.sort(key=key)
        out = [header[0][0]] + header[0][1] + [""]
        for name, lines in kept:
            out += [name] + sorted(lines, key=lambda ln: order.index(ln.split()[0])) + [""]
        args.splits.write_text("\n".join(out))
        print("\n".join(TP.check_sdata2(ctx, kept)))


if __name__ == "__main__":
    main()
