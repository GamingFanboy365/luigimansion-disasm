#!/usr/bin/env python3
"""Decode the game's resource fonts (.bfn): character maps, widths and glyph sheets.

usage: bfn.py info FONT                        blocks, metrics and maps
       bfn.py png FONT OUTDIR                  one PNG per glyph sheet
       bfn.py text FONT "words" OUT.png        draw a line of text with the font
       bfn.py check PATH                       parse every font below PATH (folder, archive or main.dol)

FONT is FILE, FILE:MEMBER of an archive, or main.dol (the system font built into it).

Layout, big endian; read by JUTResFont_SetBlocks (0x801D64AC):

    "FONT" "bfn1"  u32 file size  u32 block count  16 zero bytes
    blocks: char[4] magic, u32 size (header included), body
    INF1  u16 text type (0: 1-byte codes, 1: 2-byte codes, 2: Shift-JIS mix), u16 ascent,
          u16 descent, u16 width, u16 line height, u16 glyph for characters no map has
    WID1  u16 first, last glyph; then for each glyph: u8 left space, u8 width
    MAP1  u16 type, u16 first, last character code, u16 count; then by type
          0: glyph = code - first          1: Shift-JIS order from a formula
          2: u16 glyph[last - first + 1]   3: count x {u16 code, u16 glyph}
    GLY1  u16 first, last glyph, u16 cell width, cell height, u32 sheet size, u16 GX format,
          u16 cells per row, rows, u16 sheet width, sheet height, u16 unused; sheets at +20

See docs/format_bfn.md.
"""
import argparse
import struct
import sys
from pathlib import Path
from typing import Dict, Iterator, List, NamedTuple, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gxtexture  # noqa: E402
import lmanim  # noqa: E402

TEXT_TYPES = ("1 byte per character", "2 bytes per character", "Shift-JIS, 1 or 2 bytes")
MAP_TYPES = ("in order", "Shift-JIS order", "table", "list")
MAGIC = b"FONTbfn1"
WIDE = {0x20: 0x8140, 0x22: 0x8168, 0x27: 0x8166, 0x5C: 0x818F, 0x60: 0x8165}  # not simply "wide ASCII"


class BfnError(ValueError):
    pass


def full_width(code: int) -> int:
    """Shift-JIS wide form of an ASCII character, as in the table at 0x80394188."""
    return WIDE.get(code) or int.from_bytes(chr(0xFEE0 + code).encode("cp932"), "big")


class Map(NamedTuple):
    type: int
    first: int
    last: int
    data: Tuple[int, ...]

    def glyph(self, code: int) -> Optional[int]:
        """Glyph of a character code, or None if this map has none (JUTResFont_GetFontCode, 0x801D6D8C)."""
        if not self.first <= code <= self.last:
            return None
        if self.type == 0:
            return code - self.first
        if self.type == 1:
            low = (code & 0xFF) - 0x40
            return low - (low >= 0x40) + ((code >> 8) - 0x88) * 0xBC + 0x2BE
        if self.type == 2:
            return self.data[code - self.first]
        return dict(reversed(list(zip(self.data[::2], self.data[1::2])))).get(code)  # the first entry counts


class Sheets(NamedTuple):
    first: int
    last: int
    cell_width: int
    cell_height: int
    size: int
    format: int
    columns: int
    rows: int
    width: int
    height: int
    images: bytes

    @property
    def count(self) -> int:
        return -(-(self.last - self.first + 1) // (self.columns * self.rows))

    def rgba(self, n: int) -> bytes:
        """Sheet n; what the file leaves out after the last glyph is transparent."""
        return gxtexture.decode(self.format, self.images[n * self.size:(n + 1) * self.size].ljust(self.size, b"\0"),
                                self.width, self.height)


class Font:
    def __init__(self, data: bytes):
        if data[:8] != MAGIC:
            raise BfnError("not a font (starts with %r)" % data[:8])
        self.size, count = struct.unpack_from(">II", data, 8)
        if self.size != len(data) or any(data[0x10:0x20]):
            raise BfnError("header: size %#x for %#x bytes" % (self.size, len(data)))
        self.info: Optional[Tuple[int, ...]] = None
        self.widths: List[Tuple[int, int, bytes]] = []
        self.maps: List[Map] = []
        self.sheets: List[Sheets] = []
        pos = 0x20
        for _ in range(count):
            magic, length = data[pos:pos + 4], struct.unpack_from(">I", data, pos + 4)[0]
            body = data[pos + 8:pos + length]
            if length < 0x14 or len(body) != length - 8:
                raise BfnError("block %r at %#x has size %#x" % (magic, pos, length))
            if magic == b"INF1":
                self.info = struct.unpack_from(">6H", body)
                used = 12
            elif magic == b"WID1":
                first, last = struct.unpack_from(">HH", body)
                used = 4 + 2 * (last - first + 1)
                self.widths.append((first, last, body[4:used]))
            elif magic == b"MAP1":
                kind, first, last, n = struct.unpack_from(">4H", body)
                if kind > 3:
                    raise BfnError("map type %d" % kind)
                words = {2: last - first + 1, 3: 2 * n}.get(kind, 0)
                used = 8 + 2 * words
                if used <= len(body):
                    self.maps.append(Map(kind, first, last, struct.unpack_from(">%dH" % words, body, 8)))
            elif magic == b"GLY1":
                g = struct.unpack_from(">HHHHIHHHHH", body)
                s = Sheets(*g, body[0x18:])
                if s.format not in gxtexture.BLOCK or gxtexture.data_size(s.format, s.width, s.height) != s.size:
                    raise BfnError("glyph sheet: format %d, %dx%d, %#x bytes" % (s.format, s.width, s.height, s.size))
                if s.columns * s.cell_width > s.width or s.rows * s.cell_height > s.height:
                    raise BfnError("%dx%d cells do not fit the sheet" % (s.columns, s.rows))
                # the last sheet may stop after the last row that has a glyph
                left = (s.last - s.first) % (s.columns * s.rows) // s.columns + 1
                used = 0x18 + (s.count - 1) * s.size + gxtexture.data_size(s.format, s.width, left * s.cell_height)
                used = max(used, 0x18 + s.count * s.size) if len(body) >= 0x18 + s.count * s.size else used
                self.sheets.append(s)
            else:
                raise BfnError("unknown block %r at %#x" % (magic, pos))
            if not 0 <= len(body) - used < 0x20:
                raise BfnError("%s at %#x: %d bytes used of %d" % (magic.decode(), pos, used, len(body)))
            pos += length
        if pos != self.size or self.info is None or not self.sheets:
            raise BfnError("blocks end at %#x, file at %#x" % (pos, self.size))

    def glyph(self, code: int) -> int:
        if self.info[0] == 2 and 0x20 <= code < 0x7F and min(m.first for m in self.maps) >= 8000:
            code = full_width(code)
        for m in self.maps:
            if m.first <= code <= m.last:
                g = m.glyph(code)
                return self.info[5] if g is None else g
        return self.info[5]

    def width(self, glyph: int) -> Tuple[int, int]:
        """(left space, width) of a glyph (JUTResFont_GetWidthEntry, 0x801D6CDC)."""
        for first, last, table in self.widths:
            if first <= glyph <= last:
                return table[2 * (glyph - first)], table[2 * (glyph - first) + 1]
        return 0, self.info[3]

    def codes(self, text: str) -> List[int]:
        out, raw, i = [], text.encode("shift_jis"), 0
        while i < len(raw):
            two = self.info[0] == 1 or (self.info[0] == 2 and raw[i] >= 0x80)
            out.append(int.from_bytes(raw[i:i + 1 + two], "big"))
            i += 1 + two
        return out


def problems(font: Font) -> List[str]:
    out = []
    first, last = min(s.first for s in font.sheets), max(s.last for s in font.sheets)
    for m in font.maps:
        glyphs = {0: (0, m.last - m.first), 2: m.data, 3: m.data[1::2]}.get(m.type, ())
        bad = sum(not first <= g <= last for g in glyphs)
        if bad:
            out.append("map %04X-%04X: %d glyphs without a picture" % (m.first, m.last, bad))
        if m.type == 3 and not all(m.first <= c <= m.last for c in m.data[::2]):
            out.append("map %04X-%04X: listed code outside the range" % (m.first, m.last))
    if not first <= font.info[5] <= last:
        out.append("glyph %d for missing characters has no picture" % font.info[5])
    if font.info[0] > 2:
        out.append("text type %d" % font.info[0])
    return out


def describe(font: Font) -> str:
    kind, ascent, descent, width, line, missing = font.info
    out = ["%s; ascent %d, descent %d, width %d, line height %d, glyph %d for missing characters" % (
        TEXT_TYPES[kind] if kind < 3 else kind, ascent, descent, width, line, missing)]
    for s in font.sheets:
        out.append("glyphs %d-%d: %d sheets of %dx%d %s, %dx%d cells of %dx%d" % (
            s.first, s.last, s.count, s.width, s.height, gxtexture.FORMAT_NAMES.get(s.format, s.format),
            s.columns, s.rows, s.cell_width, s.cell_height))
    for m in font.maps:
        size = len(m.data) // 2 if m.type == 3 else m.last - m.first + 1
        out.append("map %04X-%04X: %d characters, %s" % (m.first, m.last, size, MAP_TYPES[m.type]))
    for first, last, table in font.widths:
        pairs = sorted(set(zip(table[::2], table[1::2])))
        out.append("widths %d-%d: %s" % (first, last, "all %d, left space %d" % pairs[0][::-1] if len(pairs) == 1
                                         else "%d different" % len(pairs)))
    return "\n".join(out)


def draw_text(font: Font, text: str) -> Tuple[bytes, int, int]:
    """One line of text, glyph cells side by side at the widths of the font."""
    glyphs = [font.glyph(c) for c in font.codes(text)]
    sheets: Dict[Tuple[int, int], bytes] = {}
    height = max(s.cell_height for s in font.sheets)
    total = sum(font.width(g)[1] for g in glyphs) + max(s.cell_width for s in font.sheets)
    out, x = bytearray(total * height * 4), 0
    for g in glyphs:
        left, advance = font.width(g)
        for i, s in enumerate(font.sheets):
            if not s.first <= g <= s.last:
                continue
            n, cell = divmod(g - s.first, s.columns * s.rows)
            if (i, n) not in sheets:
                sheets[i, n] = s.rgba(n)
            page = sheets[i, n]
            cx, cy = cell % s.columns * s.cell_width, cell // s.columns * s.cell_height
            for y in range(s.cell_height):
                for dx in range(max(0, left - x), s.cell_width):
                    src, dst = ((cy + y) * s.width + cx + dx) * 4, (y * total + x - left + dx) * 4
                    if page[src:src + 4] > out[dst:dst + 4]:
                        out[dst:dst + 4] = page[src:src + 4]
            break
        x += advance
    return bytes(out), total, height


def fonts(path: Path) -> Iterator[Tuple[str, bytes]]:
    """Every font of a folder or archive, or the ones stored in main.dol."""
    if path.suffix == ".dol":
        dol, pos = path.read_bytes(), 0
        while (pos := dol.find(MAGIC, pos)) >= 0:
            yield "%s+%#x" % (path.name, pos), dol[pos:pos + struct.unpack_from(">I", dol, pos + 8)[0]]
            pos += 8
    else:
        yield from ((n, d) for n, d in lmanim.iter_disc(path) if n.lower().endswith(".bfn"))


def load(spec: str) -> Tuple[str, Font]:
    if spec.endswith(".dol"):
        name, data = next(fonts(Path(spec)))
    else:
        name, data = lmanim.load_spec(spec)
    return name, Font(data)


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("info").add_argument("font")
    p = sp.add_parser("png")
    p.add_argument("font")
    p.add_argument("out", type=Path)
    p = sp.add_parser("text")
    p.add_argument("font")
    p.add_argument("words")
    p.add_argument("out", type=Path)
    sp.add_parser("check").add_argument("path", type=Path)
    a = ap.parse_args(argv)
    if a.cmd == "check":
        files = failed = 0
        for name, data in fonts(a.path):
            files += 1
            try:
                font = Font(data)
                err = problems(font)
                print("%s: %d glyphs, %d maps" % (name, sum(s.last - s.first + 1 for s in font.sheets), len(font.maps)))
            except (BfnError, struct.error) as e:
                err = [str(e)]
            if err:
                failed += 1
                print("%s: %s" % (name, "; ".join(err)))
        print("%d fonts, %d with problems" % (files, failed))
        return 1 if failed or not files else 0
    name, font = load(a.font)
    if a.cmd == "info":
        print(name + "\n" + describe(font))
    elif a.cmd == "png":
        a.out.mkdir(parents=True, exist_ok=True)
        stem = Path(name.split(":")[-1].split("+")[0]).stem
        for i, s in enumerate(font.sheets):
            for n in range(s.count):
                out = a.out / ("%s_%d_%d.png" % (stem, i, n) if len(font.sheets) > 1 else "%s_%d.png" % (stem, n))
                gxtexture.write_png(out, s.rgba(n), s.width, s.height)
                print(out)
    else:
        gxtexture.write_png(a.out, *draw_text(font, a.words))
        print(a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
