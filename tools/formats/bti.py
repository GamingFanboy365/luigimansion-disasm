#!/usr/bin/env python3
"""BTI texture (.bti) reader: header dump and conversion to PNG.

Header (0x20 bytes, big-endian):
  0x00 u8  GX texture format (see gxtexture.FORMAT_NAMES)
  0x01 u8  alpha flag
  0x02 u16 width            0x04 u16 height
  0x06 u8  wrap S           0x07 u8  wrap T
  0x08 u8  palette enabled  0x09 u8  palette format
  0x0A u16 palette entries  0x0C u32 palette offset (from header start)
  0x10 u8  mipmaps enabled  0x11 u8  edge LOD
  0x12 u8  bias clamp       0x13 u8  max anisotropy
  0x14 u8  min filter       0x15 u8  mag filter
  0x16 s8  min LOD          0x17 s8  max LOD
  0x18 u8  image count (mip levels)
  0x19 u8  unknown          0x1A s16 LOD bias
  0x1C u32 image data offset (from header start)

Usage:
  bti.py info FILE...
  bti.py png  FILE OUT.png
"""

import argparse
import struct
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gxtexture  # noqa: E402


@dataclass
class BtiHeader:
    format: int
    alpha: int
    width: int
    height: int
    wrap_s: int
    wrap_t: int
    palette_enabled: int
    palette_format: int
    palette_count: int
    palette_offset: int
    mipmaps: int
    edge_lod: int
    bias_clamp: int
    max_aniso: int
    min_filter: int
    mag_filter: int
    min_lod: int
    max_lod: int
    image_count: int
    unknown: int
    lod_bias: int
    image_offset: int

    @classmethod
    def parse(cls, data: bytes, base: int = 0) -> "BtiHeader":
        return cls(*struct.unpack_from(">BBHHBBBBHIBBBBBBbbBBhI", data, base))


def decode(data: bytes, base: int = 0, level: int = 0):
    """Return (header, rgba bytes, width, height) for one mip level."""
    h = BtiHeader.parse(data, base)
    w, ht = h.width, h.height
    off = base + (h.image_offset or 0x20)  # 0: right after the header (JUTTexture_StoreTIMG, 0x801D5804)
    for _ in range(level):
        off += gxtexture.data_size(h.format, w, ht)
        w, ht = max(1, w // 2), max(1, ht // 2)
    palette = None
    if h.format in (8, 9, 10):
        palette = gxtexture.decode_palette(data[base + h.palette_offset:], h.palette_count, h.palette_format)
    size = gxtexture.data_size(h.format, w, ht)
    return h, gxtexture.decode(h.format, data[off:off + size], w, ht, palette), w, ht


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sp = sub.add_parser("info")
    sp.add_argument("files", type=Path, nargs="+")
    sp = sub.add_parser("png")
    sp.add_argument("file", type=Path)
    sp.add_argument("out", type=Path)
    args = ap.parse_args()
    if args.cmd == "info":
        for f in args.files:
            h = BtiHeader.parse(f.read_bytes())
            name = gxtexture.FORMAT_NAMES.get(h.format, f"?{h.format}")
            print(f"{f}: {name} {h.width}x{h.height} mips={h.image_count} "
                  f"pal={h.palette_count if h.palette_enabled else 0} wrap={h.wrap_s},{h.wrap_t}")
    else:
        h, rgba, w, ht = decode(args.file.read_bytes())
        gxtexture.write_png(args.out, rgba, w, ht)
        print(f"wrote {args.out} ({gxtexture.FORMAT_NAMES.get(h.format)} {w}x{ht})")
    return 0


if __name__ == "__main__":
    import signal
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(main())
