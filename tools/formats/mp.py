#!/usr/bin/env python3
"""Decode the game's collision files (col.mp in every Map/mapN.szp).

usage: mp.py info FILE.mp [...]                      header, counts and surface groups
       mp.py obj FILE.mp OUT.obj [--info POLYGONINFO]  triangle mesh (OBJ + MTL)
       mp.py floor FILE.mp X Y Z                      floor height below a point, as the game finds it
       mp.py check DIR                                parse every .mp below DIR and test it

Layout, big endian, offsets from the start of the file; read by the MapCol_
functions (0x800BB1A8-0x800BE4B8) and MapColTri_LoadFromPolygon (0x8005E550):

    +00 f32[3] cell size           +0C f32[3] grid origin        +18 f32[3] grid extent
    +24 u32 vertices   (f32[3])    +28 u32 vectors  (f32[3])     +2C u32 polygons (0x18 bytes)
    +30 u32 lists      (u16, each ends with FFFF)
    +34 u32 search tree (map8 only; no code reads it)
    +38 u32 grid cells (u32 all polygons, u32 floors: indices into the lists)
    +3C u32 trailer    (lines of FF FF 0A; no code reads it)

    polygon: u16 vertex[3], u16 normal, u16 edge normal[3], u16 floor direction,
             f32 distance of the third edge, u16 group mask, u16 convex edges

Edges are v0-v1, v2-v0 and v1-v2, their normals point outward. A point p of the
plane is inside when dot(p - v0, edge normal) is at most 0, 0 and `distance`.
See docs/format_mp.md.
"""
import argparse
import math
import struct
import sys
from collections import Counter
from pathlib import Path
from typing import List, NamedTuple, Optional, Sequence, Tuple

Vec = Tuple[float, float, float]
EDGES = ((0, 1), (2, 0), (1, 2))
FLAT = 0.7              # 0x804D2D44: a normal whose |y| is above this is a floor or a ceiling
ALWAYS = 0x8000         # the group every query has switched on
NO_FLOOR = -32000.0


def dot(a: Sequence[float], b: Sequence[float]) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def sub(a: Sequence[float], b: Sequence[float]) -> Vec:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


class Polygon(NamedTuple):
    vertices: Tuple[int, int, int]
    normal: int
    edge_normals: Tuple[int, int, int]
    direction: int
    distance: float
    mask: int
    convex: int


class Node(NamedTuple):
    """Search-tree node: split by a plane; a leaf (both children -1) has a polygon list."""
    normal: int
    distance: float
    polygons: int
    child: Tuple[int, int]


class Collision:
    def __init__(self, data: bytes):
        self.cell = struct.unpack_from(">3f", data, 0)
        self.origin = struct.unpack_from(">3f", data, 0xC)
        self.extent = struct.unpack_from(">3f", data, 0x18)
        o = struct.unpack_from(">7I", data, 0x24)
        if o[0] != 0x40 or any(a > b for a, b in zip(o, o[1:])) or o[6] > len(data):
            raise ValueError("not a collision file: table offsets %s" % [hex(x) for x in o])
        self.offsets = o
        self.vertices: List[Vec] = list(struct.iter_unpack(">3f", data[o[0]:o[1]]))
        self.vectors: List[Vec] = list(struct.iter_unpack(">3f", data[o[1]:o[2]]))
        self.polygons = [Polygon(p[:3], p[3], p[4:7], p[7], p[8], p[9], p[10])
                         for p in struct.iter_unpack(">8HfHH", data[o[2]:o[3]])]
        self.lists = struct.unpack(">%dH" % ((o[4] - o[3]) // 2), data[o[3]:o[4]])
        self.tree = [Node(t[0], t[2], t[3], t[4:6])
                     for t in struct.iter_unpack(">HHfIhh", data[o[4]:o[5]])]
        self.dims = tuple(int(e / c) + 1 for e, c in zip(self.extent, self.cell))
        self.cells = list(struct.iter_unpack(">2I", data[o[5]:o[6]]))
        self.trailer = data[o[6]:].rstrip(b"\0")
        if len(self.cells) != self.dims[0] * self.dims[1] * self.dims[2]:
            raise ValueError("%d cells for a grid of %s" % (len(self.cells), self.dims))

    def list_at(self, index: int) -> List[int]:
        end = self.lists.index(0xFFFF, index)
        return list(self.lists[index:end])

    def normal(self, i: int) -> Vec:
        return self.vectors[self.polygons[i].normal]

    def corners(self, i: int) -> List[Vec]:
        return [self.vertices[v] for v in self.polygons[i].vertices]

    def kind(self, i: int) -> str:
        y = self.normal(i)[1]
        return "floor" if y > FLAT else "ceiling" if y < -FLAT else "wall"

    def cell_of(self, pos: Vec) -> Optional[Tuple[int, int]]:
        """The cell record of a position, as MapCol_PosToGridLocal and MapCol_GetGridCell."""
        p = sub(pos, self.origin)
        if any(x < 0 or x >= e for x, e in zip(p, self.extent)):
            return None
        x, y, z = (int(a / c) for a, c in zip(p, self.cell))
        return self.cells[x + self.dims[0] * (y + self.dims[1] * z)]

    def height_at(self, i: int, x: float, z: float) -> Optional[float]:
        """Height of polygon i at x/z, or None outside the triangle (MapCol_GetPolygonHeightAt)."""
        p, n, v = self.polygons[i], self.normal(i), self.corners(i)[0]
        y = v[1] - (n[0] * (x - v[0]) + n[2] * (z - v[2])) / n[1]
        d = sub((x, y, z), v)
        limits = (0.0, 0.0, p.distance)
        return y if all(dot(d, self.vectors[e]) <= m for e, m in zip(p.edge_normals, limits)) else None

    def floor_height(self, pos: Vec, mask: int = ALWAYS) -> float:
        """The highest floor at or below a position (MapColQuery_GetFloorHeight)."""
        cell = self.cell_of(pos)
        best = NO_FLOOR
        for i in self.list_at(cell[1]) if cell else []:
            if self.polygons[i].mask & mask:
                y = self.height_at(i, pos[0], pos[2])
                if y is not None and best < y <= pos[1]:
                    best = y
        return best


def groups(c: Collision) -> List[Tuple[int, List[int]]]:
    """Polygons by mask, the always-on one first."""
    by = {}
    for i, p in enumerate(c.polygons):
        by.setdefault(p.mask, []).append(i)
    return sorted(by.items(), key=lambda kv: (kv[0] < ALWAYS, kv[0]))


def describe(c: Collision) -> str:
    kinds = Counter(c.kind(i) for i in range(len(c.polygons)))
    out = ["%d polygons (%s), %d vertices, %d vectors" % (
        len(c.polygons), ", ".join("%d %ss" % (n, k) for k, n in sorted(kinds.items())),
        len(c.vertices), len(c.vectors)),
        "grid %d x %d x %d cells of %g x %g x %g from %g %g %g" % (c.dims + c.cell + c.origin)]
    if c.tree:
        out.append("search tree of %d nodes" % len(c.tree))
    for mask, polys in groups(c):
        v = [p for i in polys for p in c.corners(i)]
        box = " ".join("%s %g..%g" % (a, min(p[k] for p in v), max(p[k] for p in v)) for k, a in enumerate("xyz"))
        out.append("group mask %04X: %d polygons, %s" % (mask, len(polys), box))
    return "\n".join(out)


COLOURS = {"floor": (0.45, 0.70, 0.45), "wall": (0.60, 0.62, 0.75), "ceiling": (0.75, 0.60, 0.50),
           "ladder": (0.90, 0.75, 0.20)}


def write_obj(c: Collision, out: Path, ladders: Sequence[int] = ()) -> List[Path]:
    """One OBJ object per group mask; one material per surface kind."""
    out.parent.mkdir(parents=True, exist_ok=True)
    mtl = out.with_suffix(".mtl")
    ladders = set(ladders)
    lines = ["mtllib " + mtl.name]
    lines += ["v %.7g %.7g %.7g" % v for v in c.vertices]
    lines += ["vn %.7g %.7g %.7g" % v for v in c.vectors]
    for mask, polys in groups(c):
        lines.append("o group_%04X" % mask)
        kinds = {}
        for i in polys:
            kinds.setdefault("ladder" if i in ladders else c.kind(i), []).append(i)
        for k, ids in sorted(kinds.items()):
            lines.append("usemtl " + k)
            for i in ids:
                p = c.polygons[i]
                lines.append("f " + " ".join("%d//%d" % (v + 1, p.normal + 1) for v in p.vertices))
    out.write_text("\n".join(lines) + "\n")
    mtl.write_text("".join("newmtl %s\nKd %g %g %g\n" % ((k,) + rgb) for k, rgb in COLOURS.items()))
    return [out, mtl]


def problems(c: Collision) -> List[str]:
    """Test the reading of the format on one file; every rule should hold everywhere."""
    bad = Counter()
    for i, p in enumerate(c.polygons):
        v, n = c.corners(i), c.normal(i)
        e = [c.vectors[k] for k in p.edge_normals]
        a, b = sub(v[1], v[0]), sub(v[2], v[0])
        bad["vertices not on the plane"] += abs(dot(a, n)) > 1 or abs(dot(b, n)) > 1
        bad["edge normals do not fit"] += (abs(dot(a, e[0])) > 1 or abs(dot(b, e[1])) > 1 or
                                           abs(dot(a, e[2]) - p.distance) > 1 or abs(dot(b, e[2]) - p.distance) > 1)
        d = c.vectors[p.direction]
        floor = n[1] > FLAT
        bad["direction set on a non-floor or missing on a floor"] += floor != (dot(d, d) > 0.5)
        bad["direction is not one of the edge normals"] += floor and p.direction not in p.edge_normals
        bad["bits outside the three edges"] += p.convex > 7
        # a floor polygon must be found under its own middle by the game's lookup
        if floor:
            m = tuple(sum(q[k] for q in v) / 3 for k in range(3))
            y = c.floor_height((m[0], m[1] + 1, m[2]), p.mask)
            bad["floor not found through the grid"] += y < m[1] - 1
    listed = set()
    for full, floors in set(c.cells):
        listed |= set(c.list_at(full))
        bad["non-floor in a floor list"] += any(c.normal(i)[1] <= 0 for i in c.list_at(floors))
    bad["polygons in no cell"] += len(c.polygons) - len(listed)
    if c.tree:
        seen, stack, found = set(), [0], set()
        while stack:
            k = stack.pop()
            if k in seen:
                bad["tree node reached twice"] += 1
                continue
            seen.add(k)
            found |= set(c.list_at(c.tree[k].polygons))
            stack += [q for q in c.tree[k].child if q >= 0]
        bad["tree nodes not reached"] += len(c.tree) - len(seen)
        bad["polygons not in the tree"] += len(c.polygons) - len(found)
    return ["%d x %s" % (n, k) for k, n in bad.items() if n]


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("info").add_argument("files", nargs="+", type=Path)
    p = sp.add_parser("obj")
    p.add_argument("file", type=Path)
    p.add_argument("out", type=Path)
    p.add_argument("--info", type=Path, help="the map's jmp/polygoninfo table: marks ladders")
    p = sp.add_parser("floor")
    p.add_argument("file", type=Path)
    p.add_argument("pos", nargs=3, type=float)
    sp.add_parser("check").add_argument("dir", type=Path)
    a = ap.parse_args(argv)
    if a.cmd == "info":
        for f in a.files:
            print("%s\n%s" % (f, describe(Collision(f.read_bytes()))))
    elif a.cmd == "obj":
        c = Collision(a.file.read_bytes())
        ladders = []
        if a.info:
            sys.path.insert(0, str(Path(__file__).resolve().parent))
            import jmp
            rows = jmp.parse(a.info.read_bytes(), jmp.load_names())[1]
            ladders = [i for i, r in enumerate(rows) if r.get("hashigo")]
        for f in write_obj(c, a.out, ladders):
            print(f)
    elif a.cmd == "floor":
        print("%.7g" % Collision(a.file.read_bytes()).floor_height(tuple(a.pos)))
    else:
        files = sorted(a.dir.rglob("*.mp"))
        failed = polys = 0
        for f in files:
            try:
                c = Collision(f.read_bytes())
                err = problems(c)
                polys += len(c.polygons)
            except (ValueError, struct.error, IndexError) as e:
                err = [str(e)]
            if err:
                failed += 1
                print("%s: %s" % (f, "; ".join(err)))
        print("%d files, %d polygons, %d files with problems" % (len(files), polys, failed))
        return 1 if failed or not files else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
