#!/usr/bin/env python3
"""Second opinion on uncertain translation-unit boundaries.

tools/tu_boundaries.py places some boundaries only within a small window of
functions (shown as `(first..last)`): the literal pools allow any gap in it.
This tool looks at the window functions with evidence tu_boundaries.py does
not use:

  strong  a non-literal variable (.data/.rodata/.sdata/.bss/.sbss) that the
          function uses and that is otherwise used only by functions surely
          in one neighbour. Such a variable is in practice that file's own
          (static or file-owned) data.
  weak    calls: the function calls, or is called by, functions in only one
          neighbour.

For every window it lists the gaps consistent with the strong votes, then
with strong and weak votes, and reports:

  pinned(strong)   exactly one gap fits the variable evidence
  pinned(weak)     one gap fits once calls are added
  unresolved(n)    n gaps still fit
  conflict(strong) the variable evidence contradicts itself

Usage:
  python3 tools/tu_boundaries.py --json -o build/GLME01/tu_boundaries.json
  python3 tools/tu_confirm.py build/GLME01/tu_boundaries.json [--all] [--detail]

By default only windows next to a medium-confidence TU are listed.
"""

import argparse
import bisect
import json
import sys
from pathlib import Path
from typing import Dict, List, Set

sys.path.insert(0, str(Path(__file__).resolve().parent))
from xrefs import XRefs  # noqa: E402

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


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("json", type=Path, help="output of tu_boundaries.py --json")
    ap.add_argument("--all", action="store_true", help="check every window, not only medium ones")
    ap.add_argument("--detail", action="store_true", help="print the votes per window function")
    args = ap.parse_args()

    tus = json.loads(args.json.read_text())["tus"]
    x = XRefs.load()
    addrs = sorted(x.functions)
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

    counts: Dict[str, int] = {}
    for k, t in enumerate(tus[:-1]):
        r, nxt = t.get("end_range"), tus[k + 1]
        if not r or not (args.all or "medium" in (t["confidence"], nxt["confidence"])):
            continue
        lo, hi = h(r[0]), h(r[1])
        a_lo = h(t["start_range"][1]) if t.get("start_range") else h(t["start"])
        b_hi = h(nxt["end_range"][0]) if nxt.get("end_range") else h(nxt["end"])
        side_a, side_b, win = set(funcs(a_lo, lo)), set(funcs(hi, b_hi)), funcs(lo, hi)

        strong: Dict[int, str] = {}
        weak: Dict[int, str] = {}
        notes = []
        for f in win:
            votes = set()
            for d in x.data_refs.get(f, ()):
                if section(d) in (None, ".sdata2"):
                    continue
                others = readers[d] - {f}
                if others and others <= side_a:
                    votes.add("A")
                elif others and others <= side_b:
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

        gaps = win + [hi]

        def fits(votes: Dict[int, str]) -> List[int]:
            return [g for g in gaps if all((f < g) == (v == "A") for f, v in votes.items())]

        s_ok, w_ok = fits(strong), fits({**weak, **strong})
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
