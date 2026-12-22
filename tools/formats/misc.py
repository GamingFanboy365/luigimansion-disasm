#!/usr/bin/env python3
"""Decode four small formats: .geb (ghost glow), .clr (demo colours), .pos (gallery), .col (old collision).

usage: misc.py info FILE[:MEMBER] [...]            what the file holds
       misc.py json FILE[:MEMBER] OUT.json         everything as JSON
       misc.py sample FILE.clr[:MEMBER] FRAME ...  colours at some frames, as the game computes them
       misc.py obj FILE.col[:MEMBER] OUT.obj       triangle mesh
       misc.py check PATH                          parse every such file below PATH and test it

Layouts, big endian:

    .geb  u32 count, then 0x64 bytes each (Hakko_Draw, 0x8005E110):
          u16 joint again, u16 joint, u8 RGB (not read), u8 alpha, f32 corner[4][3],
          f32 texture coordinate[4][2] (not read), f32 offset[3] from the joint
    .clr  u16 2, u16 end (0 run on, 1 stop, 2 loop), u16 entries, u16 frames, u32 offset of the values,
          then 0x1C bytes each (DemoTxpColor_Play, 0x800F347C):
          u16 frames again, u16 material, R, G, B, A tracks {u16 keys, u16 first value, u16 values per key};
          then the s16 values
    gal.pos   23 x f32 x, y, z, degrees around y        (Gallery_Init, 0x80186B40)
    zoom.pos  23 x f32 y of the frame, y of the portrait, z   (UpModel_Draw, 0x8018721C)
    .col  u32 polygons, u32 vertices, u32 offsets of the vertices, vectors, polygons and of two
          unknown tables; the polygons are those of col.mp with the first two edges swapped.
          One file, no code loads it.

See docs/format_misc.md.
"""
import argparse
import json
import struct
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lmanim  # noqa: E402
import mp  # noqa: E402

PORTRAITS = 23
END = {0: "runs on", 1: "stops at the end", 2: "loops"}
QUAD_UV = ((0, 0), (2, 0), (2, 2), (0, 2))


class MiscError(ValueError):
    pass


def rounded(values) -> List[float]:
    return [float("%.7g" % v) for v in values]


class Glow:
    """.geb: glowing quads that always face the camera, each tied to a joint."""

    def __init__(self, data: bytes):
        count = struct.unpack_from(">I", data)[0]
        if len(data) != 4 + 0x64 * count:
            raise MiscError("%d records do not fill %d bytes" % (count, len(data)))
        self.records: List[Dict] = []
        for v in struct.iter_unpack(">2H4B23f", data[4:]):
            f = v[6:]
            self.records.append({"copy": v[0], "joint": v[1], "colour": "#%02x%02x%02x" % v[2:5], "alpha": v[5],
                                 "corners": [rounded(f[i:i + 3]) for i in (0, 3, 6, 9)],
                                 "uv": [rounded(f[i:i + 2]) for i in (12, 14, 16, 18)], "offset": rounded(f[20:23])})

    def as_dict(self) -> Dict:
        return {"glows": [{k: r[k] for k in ("joint", "colour", "alpha", "offset", "corners")} for r in self.records]}

    def problems(self) -> List[str]:
        bad: Counter = Counter()
        for r in self.records:
            bad["the two joint numbers differ"] += r["copy"] != r["joint"]
            bad["texture coordinates other than 0..2"] += tuple(map(tuple, r["uv"])) != QUAD_UV
            c = r["corners"]
            x, y = [p[0] for p in c], [p[1] for p in c]
            bad["corners not in the order top left, top right, bottom right, bottom left"] += not (
                x[0] < x[1] and x[3] < x[2] and y[0] > y[3] and y[1] > y[2])
        return bad

    def describe(self) -> str:
        out = ["%d glows" % len(self.records)]
        for r in self.records:
            x, y = [p[0] for p in r["corners"]], [p[1] for p in r["corners"]]
            out.append("  joint %d: %g x %g, offset %g %g %g, alpha %d, colour %s" % (
                (r["joint"], max(x) - min(x), max(y) - min(y)) + tuple(r["offset"]) + (r["alpha"], r["colour"])))
        return "\n".join(out)


class Colours:
    """.clr: the colour of some materials of a demo model over time."""

    def __init__(self, data: bytes):
        kind, self.end, count, self.frames, pool = struct.unpack_from(">4HI", data)
        if kind != 2 or pool != (0xC + 0x1C * count if count else 0) or pool > len(data):
            raise MiscError("header %s" % data[:12].hex())
        self.values = struct.unpack_from(">%dh" % ((len(data) - pool) // 2), data, pool) if count else ()
        self.rest = data[12:] if not count else b""
        self.entries: List[Tuple[int, int, List[lmanim.Track]]] = []
        for i in range(count):
            v = struct.unpack_from(">14H", data, 0xC + 0x1C * i)
            tracks = [lmanim.Track(self.values, *v[j:j + 3]) for j in (2, 5, 8, 11)]
            if any(t.stride not in (1, 3, 4) or not t.count or t.end() > len(self.values) for t in tracks):
                raise MiscError("material %d: keys outside the file" % v[1])
            self.entries.append((v[0], v[1], tracks))

    def as_dict(self) -> Dict:
        return {"frames": self.frames, "end": END.get(self.end, self.end),
                "materials": [{"material": m, "tracks": dict(zip("rgba", ([list(k) for k in t.keys()] for t in tr)))}
                              for _, m, tr in self.entries]}

    def at(self, frame: float) -> List[Tuple[int, Tuple[int, ...]]]:
        return [(m, tuple(int(lmanim.eval_ge(t, frame)) & 0xFF for t in tr)) for _, m, tr in self.entries]

    def problems(self) -> List[str]:
        bad: Counter = Counter()
        bad["end mode unknown"] += self.end not in END
        bad["data in an empty file"] += any(self.rest)
        used = 0
        for frames, _, _ in self.entries:
            bad["frame count of an entry differs"] += frames != self.frames
        for channel in range(4):                    # stored as R of every material, then G, B and A
            for t in (tracks[channel] for _, _, tracks in self.entries):
                bad["tracks do not follow each other"] += t.first != used
                used = t.end()
                keys = t.keys()
                bad["constant track with several keys"] += t.stride == 1 and t.count != 1
                if t.stride > 1:
                    bad["times out of order"] += [k[0] for k in keys] != sorted(k[0] for k in keys)
                bad["colour outside 0..255"] += any(not 0 <= k[t.stride > 1] <= 255 for k in keys)
        bad["values after the last track"] += any(self.values[used:]) or len(self.values) - used >= 16
        return bad

    def describe(self) -> str:
        out = ["%d frames, %s, %d materials" % (self.frames, END.get(self.end, self.end), len(self.entries))]
        for _, m, tr in self.entries:
            out.append("  material %d: " % m + ", ".join(
                "%s %s" % (n, "%d" % t.keys()[0][0] if t.stride == 1 else "%d keys %d..%d" % (
                    t.count, min(k[1] for k in t.keys()), max(k[1] for k in t.keys()))) for n, t in zip("RGBA", tr)))
        return "\n".join(out)


class Positions:
    """gal.pos or zoom.pos: one record for each of the 23 portraits, in the order of the gallery."""

    def __init__(self, data: bytes):
        if len(data) not in (16 * PORTRAITS, 12 * PORTRAITS):
            raise MiscError("%d bytes" % len(data))
        self.wall = len(data) == 16 * PORTRAITS
        self.names = ("x", "y", "z", "angle") if self.wall else ("frame_y", "portrait_y", "z")
        self.records = [rounded(r) for r in struct.iter_unpack(">4f" if self.wall else ">3f", data)]

    def as_dict(self) -> Dict:
        return {"portraits": [dict(zip(self.names, r)) for r in self.records]}

    def problems(self) -> List[str]:
        bad: Counter = Counter()
        for r in self.records:
            bad["value out of range"] += not all(abs(v) < 1e4 for v in r)
            bad["angle out of range"] += self.wall and abs(r[3]) > 360
            bad["portrait not in front of the camera"] += not self.wall and r[2] >= 0
        return bad

    def describe(self) -> str:
        return "\n".join(["on the wall: x, y, z, angle" if self.wall else "close-up: frame y, portrait y, z"] +
                         ["  %2d: %s" % (i + 1, " ".join("%g" % v for v in r)) for i, r in enumerate(self.records)])


class OldCollision:
    """.col: a small collision mesh with the polygon record of col.mp but no grid."""

    def __init__(self, data: bytes):
        self.count, vertices, *o = struct.unpack_from(">7I", data)
        if (o[0], o[1], o[3]) != (0x1C, 0x1C + 12 * vertices, o[2] + 0x18 * self.count) or o[4] > len(data):
            raise MiscError("offsets %s" % [hex(x) for x in o])
        self.vertices = list(struct.iter_unpack(">3f", data[o[0]:o[1]]))
        self.vectors = list(struct.iter_unpack(">3f", data[o[1]:o[2]]))
        self.polygons = [mp.Polygon(p[:3], p[3], p[4:7], p[7], p[8], p[9], p[10])
                         for p in struct.iter_unpack(">8HfHH", data[o[2]:o[3]])]
        self.tail = data[o[3]:]

    def as_dict(self) -> Dict:
        return {"vertices": [rounded(v) for v in self.vertices], "vectors": [rounded(v) for v in self.vectors],
                "polygons": [p._asdict() for p in self.polygons], "tail": self.tail.hex()}

    def problems(self) -> List[str]:
        bad: Counter = Counter()
        for p in self.polygons:
            v = [self.vertices[k] for k in p.vertices]
            a, b = mp.sub(v[1], v[0]), mp.sub(v[2], v[0])
            e = [self.vectors[k] for k in p.edge_normals]
            bad["vertices not on the plane"] += any(abs(mp.dot(q, self.vectors[p.normal])) > 0.01 for q in (a, b))
            bad["edge normals do not fit"] += (abs(mp.dot(b, e[0])) > 0.01 or abs(mp.dot(a, e[1])) > 0.01 or
                                               abs(mp.dot(a, e[2]) - p.distance) > 0.01)
        return bad

    def describe(self) -> str:
        size = [max(v[k] for v in self.vertices) - min(v[k] for v in self.vertices) for k in range(3)]
        return "%d polygons, %d vertices, %d vectors, box %g x %g x %g" % (
            (len(self.polygons), len(self.vertices), len(self.vectors)) + tuple(size))

    def write_obj(self, out: Path) -> None:
        lines = ["v %.7g %.7g %.7g" % v for v in self.vertices] + ["vn %.7g %.7g %.7g" % v for v in self.vectors]
        lines += ["f " + " ".join("%d//%d" % (v + 1, p.normal + 1) for v in p.vertices) for p in self.polygons]
        out.write_text("\n".join(lines) + "\n")


KINDS = {"geb": Glow, "clr": Colours, "pos": Positions, "col": OldCollision}


def load(spec: str):
    name, data = lmanim.load_spec(spec)
    kind = name.lower().rsplit(".", 1)[-1]
    if kind not in KINDS:
        raise MiscError("%s: not a .geb, .clr, .pos or .col file" % name)
    return name, KINDS[kind](data)


def check(path: Path) -> int:
    files, failed = Counter(), 0
    for name, data in lmanim.iter_disc(path):
        kind = name.lower().rsplit(".", 1)[-1]
        if kind not in KINDS:
            continue
        files[kind] += 1
        try:
            err = ["%d x %s" % (n, k) for k, n in KINDS[kind](data).problems().items() if n]
        except (MiscError, struct.error, IndexError) as e:
            err = [str(e)]
        if err:
            failed += 1
            print("%s: %s" % (name, "; ".join(err)))
    print("%s; %d files with problems" % (", ".join("%d .%s" % (files[k], k) for k in KINDS), failed))
    return 1 if failed or not files else 0


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("info").add_argument("files", nargs="+")
    for cmd in ("json", "obj"):
        p = sp.add_parser(cmd)
        p.add_argument("file")
        p.add_argument("out", type=Path)
    p = sp.add_parser("sample")
    p.add_argument("file")
    p.add_argument("frames", type=float, nargs="+")
    sp.add_parser("check").add_argument("path", type=Path)
    a = ap.parse_args(argv)
    if a.cmd == "check":
        return check(a.path)
    if a.cmd == "info":
        for f in a.files:
            name, item = load(f)
            print("%s: %s" % (name, item.describe()))
        return 0
    _, item = load(a.file)
    if a.cmd == "json":
        a.out.write_text(json.dumps(item.as_dict(), indent=1) + "\n")
        print(a.out)
    elif a.cmd == "sample":
        if not isinstance(item, Colours):
            ap.error("sample needs a .clr file")
        for f in a.frames:
            print("%g: %s" % (f, ", ".join("material %d #%s" % (m, bytes(c).hex()) for m, c in item.at(f))))
    else:
        if not isinstance(item, OldCollision):
            ap.error("obj needs a .col file")
        item.write_obj(a.out)
        print(a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
