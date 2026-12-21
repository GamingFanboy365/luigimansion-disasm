#!/usr/bin/env python3
"""Find file boundaries in the data sections by comparing two builds.

Inside one source file the compiler fixes the distance between two objects.
The linker only chooses the padding between files. So if two neighbouring
objects are the same in both builds but lie at different distances, a file
boundary (or an object that exists in one build only) lies between them.

Objects are paired by tools/port_symbols.py. A step is listed when the
distance between two consecutive paired objects differs. It is

  proof    when the first object is unchanged and nothing but padding lies
           between the two objects in either build, and the step is at least
           8 bytes. Smaller steps can come from a variable that grew inside
           its alignment padding.
  -        otherwise (the first object itself changed, or the step is small)

Usage:
    python3 tools/version_gaps.py [--from GLME01] [--to GLMJ01] [--all]
"""

import argparse
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from port_symbols import Build, Contents, align, port_data, vote  # noqa: E402

SECTIONS = (".rodata", ".data", ".bss", ".sdata", ".sbss", ".sdata2")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--from", dest="src", default="GLME01")
    ap.add_argument("--to", dest="dst", default="GLMJ01")
    ap.add_argument("--all", action="store_true", help="also list the steps that prove nothing")
    args = ap.parse_args()
    a, b = Build(args.src), Build(args.dst)
    pairs = align(a, b)[0]
    data = port_data(a, b, pairs, vote(a, b, pairs))[0]
    contents = Contents(a, b, pairs, data)
    size_b = {addr: size for addr, size, _ in b.objects}
    by_sec = defaultdict(list)
    for addr, size, sym in a.objects:
        by_sec[sym.section].append((addr, size, sym))
    for sec in SECTIONS:
        prev = None
        for addr, size, sym in by_sec[sec]:
            if addr not in data:
                prev = None
                continue
            other, how = data[addr]
            if prev and addr - other != prev[0] - prev[1]:
                pa, pb, psize, pname, same = prev
                step = (addr - pa) - (other - pb)
                pad = max(addr - pa - psize, other - pb - size_b.get(pb, 0))
                proof = same and abs(step) >= 8 and pad < 32
                if proof or args.all:
                    print(f"{'proof' if proof else '-':6}{sec:8} {pa:08X} {pname} | {addr:08X} {sym.name}"
                          f"  (distance differs by {step:+d})")
            same = contents.same(addr, other, size) is not False and how != "gap" and size_b.get(other) == size
            prev = (addr, other, size, sym.name, same)


if __name__ == "__main__":
    main()
