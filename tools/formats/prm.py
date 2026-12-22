#!/usr/bin/env python3
"""Decode the game's parameter files (.prm).

usage: prm.py FILE.prm [...]            print the entries
       prm.py --check DIR               parse every .prm below DIR and check it
       prm.py --table DIR NAME [...]    one row per file, one column per parameter

Layout, as read by Param_ParseEntries (0x800BA5F0), big endian:

    u32 count
    count x { u16 hash, u16 length, char name[length], u32 size, u8 value[size] }

The hash is the low half of the JMP name hash of `name`. The game looks an entry
up by hash and name among the parameters an object has registered; an entry it
does not know is skipped by its size. The file does not say what type a value
has. The type shown here is a guess from the bits: a 4-byte value is printed as
a float when it is a plausible one and as an integer otherwise.
"""
import struct
import sys
from pathlib import Path
from typing import List, NamedTuple, Union

sys.path.insert(0, str(Path(__file__).resolve().parent))
from jmp import jmp_hash  # noqa: E402


class Entry(NamedTuple):
    hash: int
    name: str
    raw: bytes

    @property
    def value(self) -> Union[int, float, str]:
        if len(self.raw) != 4:
            return int.from_bytes(self.raw, "big") if len(self.raw) in (1, 2) else self.raw.hex()
        i, f = struct.unpack(">i", self.raw)[0], struct.unpack(">f", self.raw)[0]
        if i and 1e-6 < abs(f) < 1e9 and abs(i) > 0xFFFFFF:
            return float("%.7g" % f)
        return i


def parse(data: bytes) -> List[Entry]:
    count = struct.unpack_from(">I", data)[0]
    pos, out = 4, []
    for _ in range(count):
        h, n = struct.unpack_from(">HH", data, pos)
        name = data[pos + 4:pos + 4 + n].decode("shift_jis")
        pos += 4 + n
        size = struct.unpack_from(">I", data, pos)[0]
        raw = data[pos + 4:pos + 4 + size]
        if len(raw) != size:
            raise ValueError("entry %r runs past the end of the file" % name)
        pos += 4 + size
        out.append(Entry(h, name, raw))
    if any(data[pos:]):
        raise ValueError("%d bytes after the last entry" % (len(data) - pos))
    return out


def check(folder: Path) -> int:
    files = sorted(folder.rglob("*.prm"))
    bad = entries = 0
    sizes = {}
    for f in files:
        try:
            es = parse(f.read_bytes())
        except (ValueError, struct.error) as e:
            print("FAIL %s: %s" % (f, e))
            bad += 1
            continue
        for e in es:
            entries += 1
            sizes[len(e.raw)] = sizes.get(len(e.raw), 0) + 1
            if jmp_hash(e.name) & 0xFFFF != e.hash:
                print("FAIL %s: hash of %r is %04X, stored %04X" % (f, e.name, jmp_hash(e.name) & 0xFFFF, e.hash))
                bad += 1
    print("%d files, %d entries, value sizes %s, %d problems" % (len(files), entries, sizes, bad))
    return 1 if bad or not files else 0


def table(folder: Path, names: List[str]) -> None:
    print("\t".join(["file"] + names))
    for f in sorted(folder.rglob("*.prm")):
        d = {e.name: e.value for e in parse(f.read_bytes())}
        if any(n in d for n in names):
            print("\t".join([f.stem] + [str(d.get(n, "-")) for n in names]))


def main(argv: List[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    if argv[1] == "--check" and len(argv) == 3:
        return check(Path(argv[2]))
    if argv[1] == "--table" and len(argv) > 3:
        table(Path(argv[2]), argv[3:])
        return 0
    for p in argv[1:]:
        print(p)
        for e in parse(Path(p).read_bytes()):
            print("  %-20s %s" % (e.name, e.value))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
