#!/usr/bin/env python3
"""Read the disc banner `opening.bnr` that the console menu shows.

Layout, found in the two files (USA and Japan, 6,496 bytes each):

    0x0000  "BNR1", then 28 zero bytes
    0x0020  picture, 96 x 32, RGB5A3 in 4 x 4 blocks (0x1800 bytes)
    0x1820  short title, short maker line (0x20 bytes each)
    0x1860  title, maker line (0x40 bytes each)
    0x18E0  description, two lines (0x80 bytes)

Usage:
    bnr.py info FILE [--encoding shift_jis]
    bnr.py png FILE OUT.png
"""

import argparse
import struct
import sys
from pathlib import Path

WIDTH, HEIGHT, PICTURE = 96, 32, 0x20
FIELDS = (
    ("short title", 0x1820, 0x20),
    ("short maker", 0x1840, 0x20),
    ("title", 0x1860, 0x40),
    ("maker", 0x18A0, 0x40),
    ("description", 0x18E0, 0x80),
)
SIZE = 0x1960


def check(data: bytes) -> None:
    if data[:4] != b"BNR1" or len(data) != SIZE:
        raise ValueError("not a BNR1 banner of 0x1960 bytes")


def texts(data: bytes, encoding: str = "shift_jis") -> dict:
    check(data)
    return {
        name: data[at : at + size].split(b"\0")[0].decode(encoding, "replace")
        for name, at, size in FIELDS
    }


def pixel(value: int) -> bytes:
    """RGB5A3: 5 bits per colour, or 4 bits per colour with 3 bits of alpha."""
    if value & 0x8000:
        parts = [(value >> shift & 31) for shift in (10, 5, 0)]
        return bytes([p << 3 | p >> 2 for p in parts] + [255])
    alpha = value >> 12 & 7
    parts = [(value >> shift & 15) * 17 for shift in (8, 4, 0)]
    return bytes(parts + [alpha << 5 | alpha << 2 | alpha >> 1])


def picture(data: bytes) -> bytes:
    """The banner picture as rows of RGBA pixels."""
    check(data)
    out = bytearray(WIDTH * HEIGHT * 4)
    at = PICTURE
    for block_y in range(0, HEIGHT, 4):
        for block_x in range(0, WIDTH, 4):
            for value_index in range(16):
                (value,) = struct.unpack_from(">H", data, at)
                at += 2
                x, y = block_x + value_index % 4, block_y + value_index // 4
                to = (y * WIDTH + x) * 4
                out[to : to + 4] = pixel(value)
    return bytes(out)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    info = commands.add_parser("info", help="print the texts")
    info.add_argument("file", type=Path)
    info.add_argument("--encoding", default="shift_jis")
    png = commands.add_parser("png", help="save the picture")
    png.add_argument("file", type=Path)
    png.add_argument("out", type=Path)
    args = parser.parse_args()
    data = args.file.read_bytes()
    if args.command == "info":
        for name, text in texts(data, args.encoding).items():
            print(f"{name}: {text!r}")
    else:
        from PIL import Image

        Image.frombytes("RGBA", (WIDTH, HEIGHT), picture(data)).save(args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
