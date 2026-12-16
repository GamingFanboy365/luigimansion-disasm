"""GameCube GX texture decoding and a dependency-free PNG writer.

decode(fmt, data, width, height, palette=None, palette_fmt=0) -> RGBA bytes

Formats: 0 I4, 1 I8, 2 IA4, 3 IA8, 4 RGB565, 5 RGB5A3, 6 RGBA8,
8 C4, 9 C8, 10 C14X2, 14 CMPR. Palette formats: 0 IA8, 1 RGB565, 2 RGB5A3.
Textures are stored in tiles (blocks) whose size depends on the format.
"""

import struct
import zlib
from pathlib import Path
from typing import List, Optional, Tuple

FORMAT_NAMES = {0: "I4", 1: "I8", 2: "IA4", 3: "IA8", 4: "RGB565", 5: "RGB5A3", 6: "RGBA8",
                8: "C4", 9: "C8", 10: "C14X2", 14: "CMPR"}
# (block width, block height, bits per pixel)
BLOCK = {0: (8, 8, 4), 1: (8, 4, 8), 2: (8, 4, 8), 3: (4, 4, 16), 4: (4, 4, 16), 5: (4, 4, 16),
         6: (4, 4, 32), 8: (8, 8, 4), 9: (8, 4, 8), 10: (4, 4, 16), 14: (8, 8, 4)}

RGBA = Tuple[int, int, int, int]


def data_size(fmt: int, width: int, height: int) -> int:
    bw, bh, bpp = BLOCK[fmt]
    bx = (width + bw - 1) // bw
    by = (height + bh - 1) // bh
    return bx * by * bw * bh * bpp // 8


def rgb565(v: int) -> RGBA:
    r, g, b = (v >> 11) & 0x1F, (v >> 5) & 0x3F, v & 0x1F
    return (r << 3 | r >> 2, g << 2 | g >> 4, b << 3 | b >> 2, 255)


def rgb5a3(v: int) -> RGBA:
    if v & 0x8000:
        r, g, b = (v >> 10) & 0x1F, (v >> 5) & 0x1F, v & 0x1F
        return (r << 3 | r >> 2, g << 3 | g >> 2, b << 3 | b >> 2, 255)
    a, r, g, b = (v >> 12) & 7, (v >> 8) & 0xF, (v >> 4) & 0xF, v & 0xF
    return (r * 17, g * 17, b * 17, a << 5 | a << 2 | a >> 1)


def ia8(v: int) -> RGBA:
    a, i = v >> 8, v & 0xFF
    return (i, i, i, a)


def decode_palette(data: bytes, count: int, fmt: int) -> List[RGBA]:
    conv = {0: ia8, 1: rgb565, 2: rgb5a3}[fmt]
    return [conv(v) for v in struct.unpack(f">{count}H", data[:count * 2])]


def decode(fmt: int, data: bytes, width: int, height: int,
           palette: Optional[List[RGBA]] = None) -> bytes:
    bw, bh, bpp = BLOCK[fmt]
    out = bytearray(width * height * 4)
    pos = 0  # byte offset, or nibble offset for the 4 bpp formats I4/C4

    def put(x: int, y: int, px: RGBA) -> None:
        if x < width and y < height:
            o = (y * width + x) * 4
            out[o:o + 4] = bytes(px)

    for by in range(0, height, bh):
        for bx in range(0, width, bw):
            if fmt == 14:  # CMPR: 2x2 DXT1 sub-blocks
                for sub in range(4):
                    sx, sy = bx + (sub & 1) * 4, by + (sub >> 1) * 4
                    c0, c1, idx = struct.unpack_from(">HHI", data, pos)
                    pos += 8
                    p0, p1 = rgb565(c0), rgb565(c1)
                    if c0 > c1:
                        p2 = tuple((2 * a + b) // 3 for a, b in zip(p0[:3], p1[:3])) + (255,)
                        p3 = tuple((a + 2 * b) // 3 for a, b in zip(p0[:3], p1[:3])) + (255,)
                    else:
                        p2 = tuple((a + b) // 2 for a, b in zip(p0[:3], p1[:3])) + (255,)
                        p3 = (0, 0, 0, 0)
                    pal = (p0, p1, p2, p3)
                    for i in range(16):
                        put(sx + (i & 3), sy + (i >> 2), pal[(idx >> (30 - 2 * i)) & 3])
                continue
            if fmt == 6:  # RGBA8: AR plane then GB plane
                ar = data[pos:pos + 32]
                gb = data[pos + 32:pos + 64]
                pos += 64
                for i in range(16):
                    put(bx + (i & 3), by + (i >> 2), (ar[2 * i + 1], gb[2 * i], gb[2 * i + 1], ar[2 * i]))
                continue
            for py in range(bh):
                for px in range(bw):
                    x, y = bx + px, by + py
                    if bpp == 4:
                        b = data[pos >> 1]
                        v = (b >> 4) if (pos & 1) == 0 else (b & 0xF)
                        pos += 1
                        if fmt == 0:
                            put(x, y, (v * 17,) * 3 + (255,))
                        else:  # C4
                            put(x, y, palette[v] if palette and v < len(palette) else (0, 0, 0, 0))
                        continue
                    if bpp == 8:
                        v = data[pos]
                        pos += 1
                        if fmt == 1:
                            put(x, y, (v, v, v, 255))
                        elif fmt == 2:
                            a, i = (v >> 4) * 17, (v & 0xF) * 17
                            put(x, y, (i, i, i, a))
                        else:  # C8
                            put(x, y, palette[v] if palette and v < len(palette) else (0, 0, 0, 0))
                        continue
                    v = struct.unpack_from(">H", data, pos)[0]
                    pos += 2
                    if fmt == 3:
                        put(x, y, ia8(v))
                    elif fmt == 4:
                        put(x, y, rgb565(v))
                    elif fmt == 5:
                        put(x, y, rgb5a3(v))
                    else:  # C14X2
                        i = v & 0x3FFF
                        put(x, y, palette[i] if palette and i < len(palette) else (0, 0, 0, 0))
    return bytes(out)


def write_png(path: Path, rgba: bytes, width: int, height: int) -> None:
    raw = b"".join(b"\0" + rgba[y * width * 4:(y + 1) * width * 4] for y in range(height))

    def chunk(tag: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + tag + body + struct.pack(">I", zlib.crc32(tag + body))

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    Path(path).write_bytes(png)
