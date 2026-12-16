#!/usr/bin/env python3
"""RARC archive (.arc, .mdl, and .szp after Yay0) reader and extractor.

Layout (big-endian):
  Header, 0x20 bytes:
    0x00 "RARC"
    0x04 u32 file size
    0x08 u32 header size (0x20)
    0x0C u32 file data offset, relative to 0x20
    0x10 u32 file data size, 0x14/0x18 MRAM/ARAM preload sizes, 0x1C pad
  Info block at 0x20 (offsets relative to 0x20):
    0x00 u32 directory count     0x04 u32 directory table offset
    0x08 u32 entry count         0x0C u32 entry table offset
    0x10 u32 string table size   0x14 u32 string table offset
    0x18 u16 next file id        0x1A u8  ids synced with entry index
  Directory, 0x10 bytes:
    0x00 char[4] type (first directory is "ROOT")
    0x04 u32 name offset, 0x08 u16 name hash, 0x0A u16 entry count,
    0x0C u32 first entry index
  Entry, 0x14 bytes:
    0x00 u16 file id (0xFFFF for directories), 0x02 u16 name hash
    0x04 u8  flags (0x01 file, 0x02 directory, 0x04 compressed,
              0x10 preload to MRAM, 0x20 ARAM, 0x80 Yaz0 vs Yay0)
    0x05 u8  pad, 0x06 u16 name offset
    0x08 u32 data offset (relative to file data) or directory index
    0x0C u32 size, 0x10 u32 pad

Usage:
  rarc.py list FILE
  rarc.py extract FILE OUTDIR
FILE may also be Yay0-compressed (.szp); it is decompressed first.
"""

import argparse
import struct
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterator, List, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import yay0  # noqa: E402


@dataclass
class Entry:
    id: int
    hash: int
    flags: int
    name: str
    offset: int
    size: int

    @property
    def is_dir(self) -> bool:
        return bool(self.flags & 0x02)


@dataclass
class Directory:
    type: str
    name: str
    hash: int
    entries: List[Entry]


def name_hash(name: str) -> int:
    h = 0
    for c in name.encode("ascii"):
        h = (h * 3 + c) & 0xFFFF
    return h


class Rarc:
    def __init__(self, data: bytes):
        if yay0.is_yay0(data):
            data = yay0.decompress(data)
        if data[:4] != b"RARC":
            raise ValueError("not a RARC archive")
        self.data = data
        _, self.file_size, hdr_size, data_off, data_size = struct.unpack(">4sIIII", data[:20])
        self.data_base = 0x20 + data_off
        ndirs, dir_off, nent, ent_off, str_size, str_off = struct.unpack(">6I", data[0x20:0x38])
        strings = data[0x20 + str_off:0x20 + str_off + str_size]

        def string(off: int) -> str:
            end = strings.index(b"\0", off)
            return strings[off:end].decode("shift_jis", errors="replace")

        self.entries: List[Entry] = []
        for i in range(nent):
            o = 0x20 + ent_off + i * 0x14
            fid, h, flags, _pad, noff, doff, size = struct.unpack(">HHBBHII", data[o:o + 0x10])
            self.entries.append(Entry(fid, h, flags, string(noff), doff, size))
        self.dirs: List[Directory] = []
        for i in range(ndirs):
            o = 0x20 + dir_off + i * 0x10
            typ, noff, h, count, first = struct.unpack(">4sIHHI", data[o:o + 0x10])
            self.dirs.append(Directory(typ.decode("ascii", errors="replace"), string(noff), h,
                                       self.entries[first:first + count]))

    def walk(self, d: int = 0, prefix: str = "") -> Iterator[Tuple[str, Entry]]:
        directory = self.dirs[d]
        base = f"{prefix}{directory.name}/"
        for e in directory.entries:
            if e.is_dir:
                if e.name in (".", ".."):
                    continue
                yield from self.walk(e.offset, base)
            else:
                yield base + e.name, e

    def read(self, e: Entry) -> bytes:
        return self.data[self.data_base + e.offset:self.data_base + e.offset + e.size]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sp = sub.add_parser("list")
    sp.add_argument("file", type=Path)
    sp = sub.add_parser("extract")
    sp.add_argument("file", type=Path)
    sp.add_argument("out", type=Path)
    args = ap.parse_args()
    arc = Rarc(args.file.read_bytes())
    for path, e in arc.walk():
        if args.cmd == "list":
            print(f"{e.size:10d}  {e.flags:02X}  {path}")
        else:
            dst = args.out / path
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(arc.read(e))
    return 0


if __name__ == "__main__":
    import signal
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(main())
