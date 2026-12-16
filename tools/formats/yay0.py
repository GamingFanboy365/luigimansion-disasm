#!/usr/bin/env python3
"""Yay0 (.szp) decompression.

Layout (big-endian):
  0x00 "Yay0"
  0x04 u32 decompressed size
  0x08 u32 offset of the link (back-reference) table
  0x0C u32 offset of the literal byte stream
  0x10 u32 flag words, MSB first: 1 = copy one literal byte,
       0 = back-reference from the link table:
         v = u16; distance = (v & 0xFFF) + 1; count = v >> 12
         count = (literal byte + 0x12) if count == 0 else count + 2

Usage: yay0.py IN [OUT]   (OUT defaults to IN with .szp -> .arc)
"""

import struct
import sys
from pathlib import Path


def is_yay0(data: bytes) -> bool:
    return data[:4] == b"Yay0"


def decompress(data: bytes) -> bytes:
    if not is_yay0(data):
        raise ValueError("not Yay0 data")
    size, link_off, chunk_off = struct.unpack(">III", data[4:16])
    out = bytearray()
    flag_off = 16
    bits = 0
    flags = 0
    while len(out) < size:
        if bits == 0:
            flags = struct.unpack_from(">I", data, flag_off)[0]
            flag_off += 4
            bits = 32
        if flags & 0x80000000:
            out.append(data[chunk_off])
            chunk_off += 1
        else:
            v = struct.unpack_from(">H", data, link_off)[0]
            link_off += 2
            dist = (v & 0xFFF) + 1
            count = v >> 12
            if count == 0:
                count = data[chunk_off] + 0x12
                chunk_off += 1
            else:
                count += 2
            start = len(out) - dist
            for i in range(count):  # may overlap, so copy byte by byte
                out.append(out[start + i])
        flags = (flags << 1) & 0xFFFFFFFF
        bits -= 1
    return bytes(out[:size])


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    src = Path(sys.argv[1])
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else src.with_suffix(".arc")
    dst.write_bytes(decompress(src.read_bytes()))
    print(f"{src} -> {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
