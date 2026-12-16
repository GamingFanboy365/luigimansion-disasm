#!/usr/bin/env python3
"""Turn Dolphin JIT perf maps into a list of functions the game executed.

Dolphin writes `perf-<pid>.map` when Core.PerfMapDir is set. Each JIT block
is one line, `<host addr> <size> JIT_PPC_<guest address>`, with the guest
address physical (0x0xxxxxxx). This script maps those blocks onto the
functions in symbols.txt.

Recording (Dolphin is run as an ordinary program; none of its code or data
is used here):

    dolphin-emu-nogui -p headless -v Null -C Dolphin.Core.PerfMapDir=/tmp/perf \\
        -e "Luigi's Mansion (USA).rvz"

    python3 tools/coverage.py /tmp/perf/perf-*.map -o build/GLME01/coverage.txt

The output lists every executed function: its address, name and the number
of distinct blocks hit. `--unnamed` lists only auto-named ones.
"""

import argparse
import bisect
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from symtab import SymbolTable  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BLOCK_RE = re.compile(r"\sJIT_PPC_(?:.*_)?([0-9a-fA-F]{8})$")
REGIONS = [
    (0x80003100, "init"),
    (0x80005760, "game"),
    (0x8019C000, "JAudio/JSystem"),
    (0x801D9F7C, "Dolphin SDK"),
    (0x80200094, "runtime/MSL"),
    (0x8020675C, "MetroTRK"),
    (0x8020BAAC, "end"),
]


def region(addr: int) -> str:
    names = [n for a, n in REGIONS if a <= addr]
    return names[-1] if names else "low"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("maps", nargs="+", type=Path)
    ap.add_argument("--version", default="GLME01")
    ap.add_argument("-o", "--output", type=Path)
    ap.add_argument("--unnamed", action="store_true", help="list only auto-named functions")
    args = ap.parse_args()

    blocks = set()
    for m in args.maps:
        for line in m.read_text().splitlines():
            hit = BLOCK_RE.search(line)
            if hit:
                blocks.add(int(hit.group(1), 16) | 0x80000000)

    st = SymbolTable(ROOT / f"config/{args.version}/symbols.txt")
    funcs = sorted((s for s in st.symbols if s.type == "function" and s.size), key=lambda s: s.addr)
    starts = [s.addr for s in funcs]
    hits = Counter()
    for b in blocks:
        i = bisect.bisect_right(starts, b) - 1
        if i >= 0 and b < funcs[i].addr + funcs[i].size:
            hits[i] += 1

    lines = []
    per_region = Counter()
    for i in sorted(hits):
        s = funcs[i]
        per_region[region(s.addr)] += 1
        if args.unnamed and not s.name.startswith("fn_"):
            continue
        lines.append(f"{s.addr:08X} {hits[i]:4d} {s.name}")
    text = "\n".join(lines) + "\n"
    if args.output:
        args.output.write_text(text)
    else:
        sys.stdout.write(text)

    total = Counter(region(s.addr) for s in funcs)
    print(f"{len(blocks)} blocks, {len(hits)} of {len(funcs)} functions executed", file=sys.stderr)
    for _, name in REGIONS[:-1]:
        if total[name]:
            print(f"  {name:15s} {per_region[name]:5d} / {total[name]:5d}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
