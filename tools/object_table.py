#!/usr/bin/env python3
"""Dump the game's internal object-type table from main.dol.

`fn_8006A3A4(type)` returns the name of an object type: it indexes a table at
0x8033B590 with 0x1C-byte entries and returns the pointer at entry+0x18. The
player debug overlay (`fn_800B172C`) uses it to print a tally of captured
objects as "%s %d", looping over 0x17D (381) types, so the table has 381
entries.

Entry layout (big-endian u32 words; meaning inferred, see docs/object_table.md):
  +0x00  id     shared by variants of one kind (e.g. topoo1..4 all 0x1D)
  +0x04  group  upper half is a small category number 0..5 (0: player models,
                1: Poltergust/Game Boy Horror parts, 4: props and items; the
                other groups are mixed, so the meaning is not settled)
  +0x08  w2
  +0x0C  w3
  +0x10  variant index within the id, or -1
  +0x14  w5
  +0x18  name   pointer to an ASCII name

Usage:
  python3 tools/object_table.py              # Markdown table to stdout
  python3 tools/object_table.py --tsv
"""

import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from dol import Dol  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TABLE = 0x8033B590
STRIDE = 0x1C
COUNT = 0x17D


def entries(dol: Dol):
    for i in range(COUNT):
        w = struct.unpack(">7I", dol.read(TABLE + i * STRIDE, STRIDE))
        name = dol.cstring(w[6], 64) or ""
        yield i, w, name


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", default="GLME01")
    ap.add_argument("--tsv", action="store_true")
    args = ap.parse_args()
    dol = Dol(ROOT / f"orig/{args.version}/sys/main.dol")

    if args.tsv:
        print("index\tid\tgroup\tw2\tw3\tvariant\tw5\tname")
    else:
        print("| # | id | group | w2 | w3 | variant | w5 | name |")
        print("|---:|---:|---:|---|---|---:|---|---|")
    for i, w, name in entries(dol):
        variant = "-" if w[4] == 0xFFFFFFFF else str(w[4])
        cols = [str(i), f"0x{w[0]:X}", str(w[1] >> 16), f"0x{w[2]:08X}", f"0x{w[3]:08X}", variant,
                f"0x{w[5]:08X}", name]
        print("\t".join(cols) if args.tsv else "| " + " | ".join(
            c if j != 7 else f"`{c}`" for j, c in enumerate(cols)) + " |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
