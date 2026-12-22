#!/usr/bin/env python3
"""Decode the game's 2D screen layouts (.blo): title, menus, HUD, save and result screens.

usage: blo.py info FILE[:MEMBER] [...]           size, colour and block counts
       blo.py tree FILE[:MEMBER]                 the pane tree as text
       blo.py json FILE[:MEMBER] OUT.json        everything, as nested JSON
       blo.py check PATH                         parse every .blo below PATH (folder, archive or main.dol)

Layout, big endian; read by J2DScreen_MakeHierarchy (0x801B145C) and the
constructors of the four pane classes:

    "SCRN" "blo1"  u32 file size  u32 block count  16 zero bytes
    "INF1"  u32 size  u16 width  u16 height  RGBA background
    blocks: char[4] magic, u32 size (header included), body
        PAN1 empty pane   PIC1 picture   WIN1 window   TBX1 text box
        BGN1 the next blocks are children of the pane before   END1 back to its parent
        EXT1 end of the screen

    pane, start of every body: u8 n, u8 visible, u16 0, char[4] name,
        s16 x, y, width, height; then n - 6 of: u16 angle, u8 anchor, u8 alpha
    resource: u8 type (0 none, 2 name, 3 name, 4 path), u8 length, char name[length]
    PIC1: u8 n, resource image, resource palette, u8 binding; then n - 3 of:
        u8 mirror, u8 tile, RGBA black, RGBA white
    WIN1: u8 n, u16 x, y, width, height of the contents, 4 corner images, palette,
        u8 mirror, RGBA colour[4]; then n - 14 of: resource image, RGBA black, RGBA white
    TBX1: u8 n, resource font, RGBA top, RGBA bottom, u8 alignment, s16 letter spacing,
        s16 line height, u16 font width, u16 font height, u16 length, char text[length];
        then n - 10 of: u8 resizes its window

Every body is padded to a multiple of 4 and the file to a multiple of 32.
See docs/format_blo.md.
"""
import argparse
import json
import struct
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, Iterator, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lmanim  # noqa: E402

PANES = {"PAN1": "pane", "PIC1": "picture", "WIN1": "window", "TBX1": "text"}
CORNERS = ("top left", "top right", "bottom left", "bottom right")
ANCHORS = tuple("%s %s" % (v, h) for v in ("top", "middle", "bottom") for h in ("left", "centre", "right"))
ALIGN_H = {0: "centre", 1: "right", 2: "left"}
ALIGN_V = {0: "centre", 1: "bottom", 2: "top"}


class BloError(ValueError):
    pass


class Reader:
    def __init__(self, data: bytes, pos: int, end: int):
        self.data, self.pos, self.end = data, pos, end

    def raw(self, n: int) -> bytes:
        if self.pos + n > self.end:
            raise BloError("block at its end (%#x) but %d more bytes wanted" % (self.end, n))
        self.pos += n
        return self.data[self.pos - n:self.pos]

    def get(self, fmt: str):
        v = struct.unpack(">" + fmt, self.raw(struct.calcsize(">" + fmt)))
        return v[0] if len(v) == 1 else v

    def rgba(self) -> str:
        return "#" + self.raw(4).hex()

    def resource(self) -> Optional[str]:
        kind, n = self.get("BB")
        name = self.raw(n).decode("shift_jis")
        if kind not in (0, 2, 3, 4) or (kind == 0) != (n == 0):
            raise BloError("resource type %d with a name of %d bytes" % (kind, n))
        return name if kind in (0, 2) and name else (None if not kind else "%d:%s" % (kind, name))


def optional(r: Reader, count: int, fields) -> Dict:
    """The `count` fields that are present; the rest keep the game's defaults."""
    if not 0 <= count <= len(fields):
        raise BloError("%d optional fields, at most %d known" % (count, len(fields)))
    return {name: (read(r) if i < count else default) for i, (name, read, default) in enumerate(fields)}


def u8(r: Reader) -> int:
    return r.get("B")


def read_pane(r: Reader) -> Dict:
    n, visible, pad = r.get("BBH")
    if pad:
        raise BloError("bytes 2-3 of a pane are %#x, not 0" % pad)
    name = r.raw(4).lstrip(b"\0").decode("ascii")
    x, y, w, h = r.get("4h")
    out = {"name": name, "visible": visible, "x": x, "y": y, "width": w, "height": h}
    out.update(optional(r, n - 6, (("angle", lambda q: q.get("H"), 0), ("anchor", u8, 0), ("alpha", u8, 255))))
    return out


def read_picture(r: Reader) -> Dict:
    n = u8(r)
    out = {"image": r.resource(), "palette": r.resource(), "binding": u8(r)}
    out.update(optional(r, n - 3, (("mirror", u8, 0), ("tile", u8, 0),
                                   ("black", Reader.rgba, "#00000000"), ("white", Reader.rgba, "#ffffffff"))))
    return out


def read_window(r: Reader) -> Dict:
    n = u8(r)
    out = {"contents": list(r.get("4H")), "corners": [r.resource() for _ in range(4)], "palette": r.resource(),
           "mirror": u8(r), "colours": [r.rgba() for _ in range(4)]}
    out.update(optional(r, n - 14, (("image", Reader.resource, None),
                                    ("black", Reader.rgba, "#00000000"), ("white", Reader.rgba, "#ffffffff"))))
    return out


def read_text(r: Reader) -> Dict:
    n = u8(r)
    out = {"font": r.resource(), "top": r.rgba(), "bottom": r.rgba(), "align": u8(r)}
    out["letter_spacing"], out["line_height"], out["font_width"], out["font_height"], size = r.get("hhHHH")
    out["text"] = r.raw(size).decode("shift_jis")
    out.update(optional(r, n - 10, (("resize_window", u8, 0),)))
    return out


READERS = {"PAN1": lambda r: {}, "PIC1": read_picture, "WIN1": read_window, "TBX1": read_text}


class Layout:
    def __init__(self, data: bytes):
        if data[:8] != b"SCRNblo1":
            raise BloError("not a screen layout (starts with %r)" % data[:8])
        size, count = struct.unpack_from(">II", data, 8)
        if size != len(data) or size % 32 or any(data[0x10:0x20]):
            raise BloError("header: size %#x for a file of %#x bytes" % (size, len(data)))
        self.panes: List[Dict] = []
        self.blocks: Counter = Counter()
        stack = [self.panes]
        pos, done = 0x20, False
        while not done:
            if pos + 8 > size:
                raise BloError("no EXT1 block before the end")
            magic, length = data[pos:pos + 4].decode("latin-1"), struct.unpack_from(">I", data, pos + 4)[0]
            if length < 8 or pos + length > size:
                raise BloError("block %r at %#x has size %#x" % (magic, pos, length))
            if (magic == "INF1") != (pos == 0x20):
                raise BloError("INF1 must be the first block, found %r at %#x" % (magic, pos))
            r = Reader(data, pos + 8, pos + length)
            self.blocks[magic] += 1
            if magic == "INF1":
                self.width, self.height = r.get("HH")
                self.background = r.rgba()
            elif magic in PANES:
                pane = {"type": PANES[magic]}
                pane.update(read_pane(r))
                pane.update(READERS[magic](r))
                pane["children"] = []
                stack[-1].append(pane)
            elif magic == "BGN1":
                if not stack[-1]:
                    raise BloError("BGN1 at %#x follows no pane" % pos)
                stack.append(stack[-1][-1]["children"])
            elif magic == "END1":
                stack.pop()
                if not stack:
                    raise BloError("END1 at %#x closes nothing" % pos)
            elif magic == "EXT1":
                done = True
            else:
                raise BloError("unknown block %r at %#x" % (magic, pos))
            rest = data[r.pos:r.end]
            if len(rest) > 3 or any(rest):
                raise BloError("%s at %#x leaves %d bytes unread" % (magic, pos, len(rest)))
            pos += length
        self.count_error = count - sum(self.blocks.values())
        if len(stack) != 1 or self.count_error not in (0, 1):  # one too high in gbf_0 and testtitl; never read
            raise BloError("%d open groups, %d of %d blocks" % (len(stack) - 1, sum(self.blocks.values()), count))
        if size - pos >= 32 or any(data[pos:]):
            raise BloError("%d bytes after EXT1" % (size - pos))

    def walk(self, panes: Optional[List[Dict]] = None, depth: int = 0) -> Iterator[Tuple[int, Dict]]:
        for p in self.panes if panes is None else panes:
            yield depth, p
            yield from self.walk(p["children"], depth + 1)

    def as_dict(self) -> Dict:
        return {"width": self.width, "height": self.height, "background": self.background, "panes": self.panes}


def images(p: Dict) -> List[str]:
    return [n for n in [p.get("image")] + p.get("corners", []) if n]


def problems(layout: Layout) -> List[str]:
    """Values the game's code has no case for."""
    bad: Counter = Counter()
    for _, p in layout.walk():
        bad["visible is not 0 or 1"] += p["visible"] > 1
        bad["anchor above 8"] += p["anchor"] > 8
        if p["type"] == "picture":
            bad["picture without image"] += not p["image"]
            bad["binding above F"] += p["binding"] > 15
            bad["mirror above 7"] += p["mirror"] > 7
            bad["tile above F"] += p["tile"] > 15
        elif p["type"] == "window":
            bad["window without 4 corner images"] += not all(p["corners"])
        elif p["type"] == "text":
            bad["alignment out of range"] += p["align"] > 15 or p["align"] & 3 > 2 or p["align"] >> 2 > 2
    return ["%d x %s" % (n, k) for k, n in bad.items() if n]


def describe(p: Dict) -> str:
    out = ["%s %r %d,%d %dx%d" % (p["type"], p["name"], p["x"], p["y"], p["width"], p["height"])]
    if not p["visible"]:
        out.append("hidden")
    if p["angle"]:
        out.append("angle %d" % p["angle"])
    if p["anchor"]:
        out.append("anchor %s" % (ANCHORS[p["anchor"]] if p["anchor"] < 9 else p["anchor"]))
    if p["alpha"] != 255:
        out.append("alpha %d" % p["alpha"])
    if p["type"] == "picture":
        out.append(str(p["image"]))
        if p["binding"] != 15:
            out.append("binding %X" % p["binding"])
        if p["mirror"]:
            out.append("+".join(n for b, n in ((2, "flip x"), (1, "flip y"), (4, "turned")) if p["mirror"] & b))
        if p["tile"]:
            out.append("tiled " + "+".join(n for b, n in ((12, "x"), (3, "y")) if p["tile"] & b))
    elif p["type"] == "window":
        out.append("contents %d,%d %dx%d" % tuple(p["contents"]))
        out.append("corners " + (p["corners"][0] if len(set(p["corners"])) == 1 else " ".join(map(str, p["corners"]))))
        out.append("mirror %02X" % p["mirror"])
        out.append("fill " + (p["colours"][0] if len(set(p["colours"])) == 1 else " ".join(p["colours"])))
        if p["image"]:
            out.append("image " + p["image"])
    elif p["type"] == "text":
        out.append("%r %s %s/%s size %dx%d %s/%s" % (
            p["text"], p["font"], ALIGN_H.get(p["align"] >> 2), ALIGN_V.get(p["align"] & 3),
            p["font_width"], p["font_height"], p["top"], p["bottom"]))
    if (p.get("black", "#00000000"), p.get("white", "#ffffffff")) != ("#00000000", "#ffffffff"):
        out.append("black %s white %s" % (p["black"], p["white"]))
    return " ".join(out)


def tree(layout: Layout) -> str:
    out = ["screen %dx%d background %s" % (layout.width, layout.height, layout.background)]
    return "\n".join(out + ["  " * (d + 1) + describe(p) for d, p in layout.walk()])


def layouts(path: Path) -> Iterator[Tuple[str, bytes]]:
    """Every .blo in a folder or archive (nested ones too), or in the archives inside main.dol."""
    if path.suffix == ".dol":
        dol, pos = path.read_bytes(), 0
        while (pos := dol.find(b"RARC", pos)) >= 0:
            size = struct.unpack_from(">I", dol, pos + 4)[0]
            if dol[pos + 0x40:pos + 0x44] == b"ROOT" and pos + size <= len(dol):
                yield from ((path.name + ":" + n, d) for n, d in lmanim.archive_members(dol[pos:pos + size])
                            if n.lower().endswith(".blo"))
            pos += 4
    else:
        yield from ((n, d) for n, d in lmanim.iter_disc(path) if n.lower().endswith(".blo"))


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("info").add_argument("files", nargs="+")
    sp.add_parser("tree").add_argument("file")
    p = sp.add_parser("json")
    p.add_argument("file")
    p.add_argument("out", type=Path)
    sp.add_parser("check").add_argument("path", type=Path)
    a = ap.parse_args(argv)
    if a.cmd == "info":
        for f in a.files:
            name, data = lmanim.load_spec(f)
            s = Layout(data)
            print("%s: %dx%d background %s, %s, %d images" % (
                name, s.width, s.height, s.background,
                ", ".join("%d %s" % (s.blocks[m], PANES[m]) for m in PANES if s.blocks[m]),
                len({i for _, q in s.walk() for i in images(q)})))
    elif a.cmd == "tree":
        print(tree(Layout(lmanim.load_spec(a.file)[1])))
    elif a.cmd == "json":
        a.out.write_text(json.dumps(Layout(lmanim.load_spec(a.file)[1]).as_dict(), indent=1, ensure_ascii=False)
                         + "\n", encoding="utf-8")
        print(a.out)
    else:
        files = failed = 0
        total: Counter = Counter()
        for name, data in layouts(a.path):
            files += 1
            try:
                s = Layout(data)
                err = problems(s)
                total += s.blocks
            except (BloError, UnicodeDecodeError, struct.error) as e:
                err = [str(e)]
            if err:
                failed += 1
                print("%s: %s" % (name, "; ".join(err)))
        print("%d files, %s, %d files with problems" % (
            files, ", ".join("%d %s" % (total[m], PANES[m]) for m in PANES), failed))
        return 1 if failed or not files else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
