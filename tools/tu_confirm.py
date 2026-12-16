#!/usr/bin/env python3
"""Test extra evidence for uncertain translation-unit boundaries.

tools/tu_boundaries.py places some boundaries only within a small window of
functions (shown as `(first..last)`): the literal pools allow any gap in it.
This tool scores the window functions with evidence tu_boundaries.py does
not use, and can self-test that evidence on boundaries that are already sure.

  strong  a non-literal variable (.data/.rodata/.sdata/.bss/.sbss; vtables
          and RTTI excluded) that the function uses and that only functions
          surely in one neighbour otherwise use; or, for a variable used only
          inside the window, an address inside one neighbour's block of such
          variables.
  weak    calls: the function calls, or is called by, functions in only one
          neighbour.

RESULT OF THE SELF-TEST (`--validate K`): neither kind is reliable. Hiding
each sure high-confidence boundary in a window of K functions per side,
the strong evidence pinned the wrong gap about as often as the right one
(K=2: 6 right, 4 wrong; K=4: 4 right, 2 wrong), and adding calls excluded the
true gap at 20-30 boundaries. Globals defined in one file are often used only
by the next one, which defeats "only one side uses it". So the verdicts below
are not used to move boundaries; the tool is kept to test better evidence
against the same self-test.

For every window it lists the gaps consistent with the strong votes, then
with strong and weak votes, and reports:

  pinned(strong)   exactly one gap fits the variable evidence
  pinned(weak)     one gap fits once calls are added
  unresolved(n)    n gaps still fit
  conflict(strong) the variable evidence contradicts itself

Usage:
  python3 tools/tu_boundaries.py --json -o build/GLME01/tu_boundaries.json
  python3 tools/tu_confirm.py build/GLME01/tu_boundaries.json [--all] [--detail]
  python3 tools/tu_confirm.py build/GLME01/tu_boundaries.json --validate 4

By default only windows next to a medium-confidence TU are listed.
"""

import argparse
import bisect
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from xrefs import XRefs  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

SECTIONS = (
    (0x8020BE00, 0x80218100, ".rodata"),
    (0x80218100, 0x803968E0, ".data"),
    (0x803968E0, 0x804CFF60, ".bss"),
    (0x804CFF60, 0x804D7FE0, ".sdata"),
    (0x804D7FE0, 0x804D9880, ".sbss"),
    (0x804D9880, 0x804DD940, ".sdata2"),
)


def section(addr: int):
    for lo, hi, name in SECTIONS:
        if lo <= addr < hi:
            return name
    return None


def validate(tus, h, funcs, evidence, fits, k: int) -> int:
    """Hide each sure boundary in a 2k-function window and see what the evidence says."""
    stats = {"pinned right": 0, "pinned wrong": 0, "narrowed": 0, "no help": 0, "conflict": 0}
    wrong = []
    for i, t in enumerate(tus[:-1]):
        nxt = tus[i + 1]
        if t.get("end_range") or t["confidence"] != "high" or nxt["confidence"] != "high":
            continue
        b = h(t["end"])
        a_fns, b_fns = funcs(h(t["start"]), b), funcs(b, h(nxt["end"]))
        if len(a_fns) <= k or len(b_fns) <= k:
            continue
        win = a_fns[-k:] + b_fns[:k]
        side_a, side_b = set(a_fns[:-k]), set(b_fns[k:])
        strong, weak, _ = evidence(side_a, side_b, win)
        gaps = win + [b_fns[k]]
        for label, votes in (("strong", strong), ("all", {**weak, **strong})):
            ok = fits(gaps, votes)
            if label == "strong":
                if not ok:
                    stats["conflict"] += 1
                    wrong.append(f"{t['end']} strong votes contradict each other")
                elif b not in ok:
                    stats["pinned wrong"] += 1
                    wrong.append(f"{t['end']} strong evidence excludes the true gap: {[f'{g:08X}' for g in ok]}")
                elif len(ok) == 1:
                    stats["pinned right"] += 1
                elif len(ok) < len(gaps):
                    stats["narrowed"] += 1
                else:
                    stats["no help"] += 1
            elif ok and b not in ok:
                wrong.append(f"{t['end']} weak+strong evidence excludes the true gap")
    print(f"self-test, window {k}+{k}:", ", ".join(f"{n} {v}" for n, v in stats.items()))
    print("\n".join(wrong) if wrong else "no contradictions")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("json", type=Path, help="output of tu_boundaries.py --json")
    ap.add_argument("--all", action="store_true", help="check every window, not only medium ones")
    ap.add_argument("--detail", action="store_true", help="print the votes per window function")
    ap.add_argument("--validate", type=int, metavar="K", default=0,
                    help="self-test: hide each sure (high, unwindowed) boundary inside a window of K functions "
                         "on each side and check the evidence never points the wrong way")
    args = ap.parse_args()

    tus = json.loads(args.json.read_text())["tus"]
    x = XRefs.load()
    addrs = sorted(x.functions)
    # vtables and RTTI are referenced by inlined constructors in other files,
    # so their users say nothing about ownership: leave them out.
    shared = []
    sym_re = re.compile(r"^(__vt__|__RTTI__)\S* = \.\w+:0x([0-9A-Fa-f]+); //.*size:0x([0-9A-Fa-f]+)")
    for line in (ROOT / "config/GLME01/symbols.txt").read_text().splitlines():
        m = sym_re.match(line)
        if m:
            shared.append((int(m.group(2), 16), int(m.group(2), 16) + int(m.group(3), 16)))
    shared.sort()
    starts = [a for a, _ in shared]

    def is_shared(d: int) -> bool:
        i = bisect.bisect_right(starts, d) - 1
        return i >= 0 and d < shared[i][1]

    readers: Dict[int, Set[int]] = {}
    for f, ds in x.data_refs.items():
        for d in ds:
            readers.setdefault(d, set()).add(f)

    def h(s: str) -> int:
        return int(s, 16)

    def funcs(lo: int, hi: int) -> List[int]:
        return addrs[bisect.bisect_left(addrs, lo):bisect.bisect_left(addrs, hi)]

    def neighbours(f: int) -> Set[int]:
        return set(x.calls.get(f, ())) | set(x.callers.get(f, ()))

    def private_spans(side: Set[int]) -> Dict[str, Tuple[int, int]]:
        """Address span, per section, of variables only `side` uses."""
        spans: Dict[str, List[int]] = {}
        for f in side:
            for d in x.data_refs.get(f, ()):
                sec = section(d)
                if sec in (None, ".sdata2") or is_shared(d) or not readers[d] <= side:
                    continue
                spans.setdefault(sec, []).append(d)
        return {k: (min(v), max(v)) for k, v in spans.items()}

    def evidence(side_a: Set[int], side_b: Set[int], win: List[int]):
        strong: Dict[int, str] = {}
        weak: Dict[int, str] = {}
        notes = []
        pa, pb = private_spans(side_a), private_spans(side_b)
        for f in win:
            votes = set()
            for d in x.data_refs.get(f, ()):
                sec = section(d)
                if sec in (None, ".sdata2") or is_shared(d):
                    continue
                others = readers[d] - {f}
                if others and others <= side_a:
                    votes.add("A")
                elif others and others <= side_b:
                    votes.add("B")
                elif not (others - set(win)):
                    # used only inside the window: place it by address, inside a
                    # neighbour's block of file-owned data in the same section
                    if sec in pa and pa[sec][0] <= d <= pa[sec][1]:
                        votes.add("A")
                    elif sec in pb and pb[sec][0] <= d <= pb[sec][1]:
                        votes.add("B")
            if len(votes) == 1:
                strong[f] = votes.pop()
            n = neighbours(f)
            ca, cb = len(n & side_a), len(n & side_b)
            if ca and not cb:
                weak[f] = "A"
            elif cb and not ca:
                weak[f] = "B"
            notes.append(f"    {f:08X} {x.functions[f].name:24s} var {strong.get(f, '-')} "
                         f"calls A {ca} B {cb}")
        return strong, weak, notes

    def fits(gaps: List[int], votes: Dict[int, str]) -> List[int]:
        return [g for g in gaps if all((f < g) == (v == "A") for f, v in votes.items())]

    if args.validate:
        return validate(tus, h, funcs, evidence, fits, args.validate)

    counts: Dict[str, int] = {}
    for k, t in enumerate(tus[:-1]):
        r, nxt = t.get("end_range"), tus[k + 1]
        if not r or not (args.all or "medium" in (t["confidence"], nxt["confidence"])):
            continue
        lo, hi = h(r[0]), h(r[1])
        a_lo = h(t["start_range"][1]) if t.get("start_range") else h(t["start"])
        b_hi = h(nxt["end_range"][0]) if nxt.get("end_range") else h(nxt["end"])
        side_a, side_b, win = set(funcs(a_lo, lo)), set(funcs(hi, b_hi)), funcs(lo, hi)

        strong, weak, notes = evidence(side_a, side_b, win)

        gaps = win + [hi]

        s_ok, w_ok = fits(gaps, strong), fits(gaps, {**weak, **strong})
        if not s_ok:
            verdict, best = "conflict(strong)", None
        elif len(s_ok) == 1:
            verdict, best = "pinned(strong)", s_ok[0]
        elif len(w_ok) == 1:
            verdict, best = "pinned(weak)", w_ok[0]
        else:
            verdict, best = f"unresolved({len(w_ok or s_ok)})", None
        counts[verdict.split("(")[0]] = counts.get(verdict.split("(")[0], 0) + 1
        moved = " MOVE" if best is not None and best != h(t["end"]) else ""
        print(f"{t['start']}|{nxt['start']}  window {r[0]}..{r[1]} ({len(win)} fn)  "
              f"proposed {t['end']}  {verdict}" + (f" -> {best:08X}{moved}" if best else ""))
        if args.detail:
            print("\n".join(notes))
    print("summary:", ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
