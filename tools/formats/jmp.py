#!/usr/bin/env python3
"""JMP parameter tables (map/jmp/*, map/path/*) reader.

Luigi's Mansion stores placement and parameter tables (characterinfo,
furnitureinfo, roominfo, enemy paths, ...) in a small typed table format.

Layout (big-endian):
  0x00 u32 entry count
  0x04 u32 field count
  0x08 u32 offset of the first entry (= 0x10 + 12 * field count)
  0x0C u32 entry size
  0x10 field descriptors, 12 bytes each:
       u32 name hash, u32 bit mask, u16 offset in entry, u8 shift, u8 type
         type 0: integer, value = (word & mask) >> shift
         type 1: string, 32 bytes, Shift-JIS, NUL padded
         type 2: float
  entries follow, `entry size` bytes each.

Field names are stored only as hashes. The hash, confirmed against field
names that appear as strings in main.dol, is

    h = 0
    for byte in name: h = ((h << 8) + byte) % 33554393

Known names live in tools/formats/jmp_names.txt (one per line); unknown
fields print as `0xHASH`. Add names there as they are identified.

Usage:
  jmp.py dump FILE [--csv]
  jmp.py names DIR...         # list field hashes seen, with known names
"""

import argparse
import csv
import struct
import sys
from pathlib import Path
from typing import Dict, List, Tuple

NAMES_FILE = Path(__file__).resolve().parent / "jmp_names.txt"
MODULUS = 33554393


def jmp_hash(name: str) -> int:
    """Field-name hash, exactly as main.dol computes it (fn_800BCD5C).

    Each step is done in 32-bit registers: the shifted value wraps at 2**32
    before the modulo, and bytes are sign-extended (extsb). A plain
    arbitrary-precision version gives wrong hashes for longer names.
    """
    h = 0
    for b in name.encode("shift_jis"):
        if b > 0x7F:
            b -= 0x100
        h = ((h << 8) + b) & 0xFFFFFFFF
        h %= MODULUS
    return h


def load_names() -> Dict[int, str]:
    names = {}
    if NAMES_FILE.exists():
        for line in NAMES_FILE.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                names[jmp_hash(line)] = line
    return names


class Field:
    def __init__(self, hash_: int, mask: int, offset: int, shift: int, type_: int, names: Dict[int, str]):
        self.hash = hash_
        self.mask = mask
        self.offset = offset
        self.shift = shift
        self.type = type_
        self.name = names.get(hash_, f"0x{hash_:07X}")


def is_jmp(data: bytes) -> bool:
    if len(data) < 16:
        return False
    n, nf, doff, esz = struct.unpack(">4I", data[:16])
    return 0 < nf < 256 and doff == 16 + nf * 12 and doff + n * esz <= len(data)


def parse(data: bytes, names: Dict[int, str] = None) -> Tuple[List[Field], List[Dict[str, object]]]:
    if names is None:
        names = load_names()
    n, nf, doff, esz = struct.unpack(">4I", data[:16])
    fields = [Field(*struct.unpack_from(">IIHBB", data, 16 + i * 12), names) for i in range(nf)]
    rows = []
    for e in range(n):
        base = doff + e * esz
        row = {}
        for f in fields:
            o = base + f.offset
            if f.type == 1:
                row[f.name] = data[o:o + 32].split(b"\0")[0].decode("shift_jis", errors="replace")
            elif f.type == 2:
                row[f.name] = struct.unpack_from(">f", data, o)[0]
            else:
                row[f.name] = (struct.unpack_from(">I", data, o)[0] & f.mask) >> f.shift
        rows.append(row)
    return fields, rows


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sp = sub.add_parser("dump")
    sp.add_argument("file", type=Path)
    sp.add_argument("--csv", action="store_true")
    sp = sub.add_parser("names")
    sp.add_argument("dirs", type=Path, nargs="+")
    args = ap.parse_args()
    names = load_names()
    if args.cmd == "dump":
        fields, rows = parse(args.file.read_bytes(), names)
        if args.csv:
            w = csv.DictWriter(sys.stdout, [f.name for f in fields])
            w.writeheader()
            w.writerows(rows)
        else:
            for f in fields:
                kind = {0: "int", 1: "str", 2: "float"}.get(f.type, f"?{f.type}")
                print(f"# {f.name:24s} {kind:5s} off=0x{f.offset:02X} mask=0x{f.mask:08X} shift={f.shift}")
            for i, r in enumerate(rows):
                print(i, r)
    else:
        seen: Dict[int, set] = {}
        for d in args.dirs:
            for f in d.rglob("*"):
                if f.is_file() and is_jmp(data := f.read_bytes()):
                    for fld in parse(data, names)[0]:
                        seen.setdefault(fld.hash, set()).add(f.name)
        known = sum(1 for h in seen if h in names)
        print(f"{len(seen)} field hashes, {known} named ({100 * known / max(1, len(seen)):.1f}%)")
        for h, files in sorted(seen.items(), key=lambda kv: names.get(kv[0], "~")):
            print(f"0x{h:07X}  {names.get(h, '?'):24s} {', '.join(sorted(files))[:80]}")
    return 0


if __name__ == "__main__":
    import signal
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(main())
