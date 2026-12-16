#!/usr/bin/env python3
"""Room / scene model reader (`.bin` files whose first byte is 2, then a name).

These files hold the mansion rooms (`room.bin` in each `map2/room_NN.arc`),
the furniture placed in them, doors (`/iwamoto/Door/*.bin`) and the other
`Iwamoto/mapN/*.bin` scenes. The layout below comes from the game's loader
and renderer in main.dol (addresses in docs/format_room.md):

  fn_8001D3F4  load: relocate section offsets, build node world matrices
  fn_8001D150  offset relocation (which header words are sections)
  fn_8001D4C0  vertex array setup (GXSetArray strides, float/short positions)
  fn_8001D5B8  per-batch vertex descriptor (which DL indices are present)
  fn_8001D92C  per-batch GXCallDisplayList
  fn_8001D6E0  material -> GXInitTexObj / GXInitTexObjLOD
  fn_8001CFB4, fn_8001D96C  node tree walk, node local matrix
  fn_80015844  node draw: walks each node's (part, batch) draw list

Header (big-endian, 0x60 bytes; every offset is from the start of the file):
  0x00 u8    version (always 2)
  0x01 char  name[11] (NUL-padded)
  0x0C u32   textures      0x10 u32 materials    0x14 u32 positions
  0x18 u32   normals       0x1C u32 colours (opt) 0x20 u32 (never read)
  0x24 u32   texcoord 0    0x28/0x2C/0x30 u32 texcoord 1..3 (opt)
  0x34 u32   parts         0x38 u32 batches      0x3C u32 nodes
  0x40 u32   texture-animation slots              0x44 u32 texture-animation entries
  0x48 u32   flags: bit0 texture animation present, bit1 float positions
Optional offsets (0x18..0x30) are 0 when absent. Sections are 32-byte aligned.

Usage:
  room.py info FILE [-v]
  room.py obj FILE OUTDIR
  room.py render FILE OUT.png [--size N] [--view oblique|top|front]
  room.py scan ROOT...          (summary over every room-style .bin, files or .arc/.szp)
"""

import argparse
import math
import struct
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))

import gxtexture  # noqa: E402

NODE_SIZE = 0x8C
PART_SIZE = 0x28
BATCH_SIZE = 0x18
MATERIAL_SIZE = 0x14
TEXTURE_SIZE = 0x0C
ANIMSLOT_SIZE = 0x20
ANIMENTRY_SIZE = 0x30

PRIMS = {0x80: "quads", 0x90: "triangles", 0x98: "tristrip", 0xA0: "trifan",
         0xA8: "lines", 0xB0: "linestrip", 0xB8: "points"}
# GX vertex attribute ids used in display lists, in GX order
GX_POS, GX_NRM, GX_CLR0, GX_TEX0 = 9, 10, 11, 13
GX_BINORMAL, GX_TANGENT = 0x19A, 0x19B  # pseudo ids for the NBT3 extra columns
WRAP = {0: "clamp", 1: "repeat", 2: "mirror"}
CULL = {0: "none", 1: "front", 2: "back", 3: "all"}

HEADER_FIELDS = ["textures", "materials", "positions", "normals", "colours", "unused20",
                 "texcoord0", "texcoord1", "texcoord2", "texcoord3", "parts", "batches",
                 "nodes", "anim_slots", "anim_entries"]


class RoomError(Exception):
    pass


def is_room(data: bytes) -> bool:
    """Cheap test: version byte 2, printable name, sane section offsets."""
    if len(data) < 0x60 or data[0] != 2:
        return False
    name = data[1:12].split(b"\0")[0]
    if not name or not all(0x20 < c < 0x7F for c in name):
        return False
    offs = struct.unpack_from(">15I", data, 0x0C)
    return all(o < len(data) and o % 32 == 0 for o in offs) and offs[12] != 0


class Node:
    """0x8C-byte scene-graph node."""

    def __init__(self, data: bytes, base: int, index: int):
        o = base + index * NODE_SIZE
        if o + NODE_SIZE > len(data):
            raise RoomError(f"node {index} outside file")
        self.index = index
        (self.parent, self.child, self.next, self.prev, self.flags,
         self.unk0a) = struct.unpack_from(">hhhhHH", data, o)
        self.scale = struct.unpack_from(">3f", data, o + 0x0C)
        self.rotation = struct.unpack_from(">3f", data, o + 0x18)  # degrees, X/Y/Z
        self.translation = struct.unpack_from(">3f", data, o + 0x24)
        self.bbox_min = struct.unpack_from(">3f", data, o + 0x30)
        self.bbox_max = struct.unpack_from(">3f", data, o + 0x3C)
        self.radius = struct.unpack_from(">f", data, o + 0x48)[0]
        self.draw_count, self.unk4e, self.draw_offset = struct.unpack_from(">hHI", data, o + 0x4C)
        lst = base + self.draw_offset
        if self.draw_count < 0 or lst + 4 * self.draw_count > len(data):
            raise RoomError(f"node {index} draw list outside file")
        # each entry: (part index, batch index)
        self.draws = [struct.unpack_from(">hh", data, lst + 4 * k) for k in range(self.draw_count)]
        self.world = None  # 3x4 matrix, filled by Room

    def local_matrix(self):
        """Scale, then rotate X, Y, Z, then translate (as fn_8001D96C builds it)."""
        sx, sy, sz = self.scale
        ax, ay, az = (math.radians(a) for a in self.rotation)
        cx, snx = math.cos(ax), math.sin(ax)
        cy, sny = math.cos(ay), math.sin(ay)
        cz, snz = math.cos(az), math.sin(az)
        tx, ty, tz = self.translation
        return [
            [sx * cy * cz, sy * (snx * sny * cz - cx * snz), sz * (cx * sny * cz + snx * snz), tx],
            [sx * cy * snz, sy * (snx * sny * snz + cx * cz), sz * (cx * sny * snz - snx * cz), ty],
            [-sx * sny, sy * snx * cy, sz * cx * cy, tz],
        ]


def mat_mul(a, b):
    """3x4 affine product a*b."""
    out = []
    for r in range(3):
        row = [sum(a[r][k] * b[k][c] for k in range(3)) for c in range(4)]
        row[3] += a[r][3]
        out.append(row)
    return out


IDENTITY = [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0]]


class Part:
    """0x28-byte draw state ("part"): colour, blend override and up to 8 material slots."""

    def __init__(self, data: bytes, base: int, index: int):
        o = base + index * PART_SIZE
        if o + PART_SIZE > len(data):
            raise RoomError(f"part {index} outside file")
        self.index = index
        self.raw = data[o:o + PART_SIZE]
        self.use_mat_color = data[o]          # 1: lighting material colour from .color
        self.unk1 = data[o + 1]
        self.pass_override = data[o + 2]       # nonzero: replaces material.pass
        self.color = tuple(data[o + 3:o + 7])  # RGBA
        self.unk7 = data[o + 7]
        self.materials = struct.unpack_from(">8h", data, o + 8)
        self.unk18, self.anim_slot = struct.unpack_from(">Hh", data, o + 0x18)
        self.unk1c = struct.unpack_from(">f", data, o + 0x1C)[0]


class Batch:
    """0x18-byte batch: one display list and its vertex layout."""

    def __init__(self, data: bytes, base: int, index: int):
        o = base + index * BATCH_SIZE
        if o + BATCH_SIZE > len(data):
            raise RoomError(f"batch {index} outside file")
        self.index = index
        self.raw = data[o:o + BATCH_SIZE]
        (self.face_count, dl_blocks, self.attr_mask, self.lit, self.cull, self.tex_count,
         self.nbt, self.dl_offset) = struct.unpack_from(">HHIBBBBI", data, o)
        self.dl_size = dl_blocks * 32
        self.dl_start = base + self.dl_offset
        if self.dl_start + self.dl_size > len(data):
            raise RoomError(f"batch {index} display list outside file")
        # one u16 index per column; NBT3 sends three normal-array indices (N, B, T)
        self.attrs = [GX_POS]
        if self.nbt:
            self.attrs += [GX_NRM, GX_BINORMAL, GX_TANGENT]
        elif self.attr_mask & (1 << GX_NRM):
            self.attrs.append(GX_NRM)
        for a in (GX_CLR0, 13, 14, 15, 16):
            if self.attr_mask & (1 << a):
                self.attrs.append(a)
        self.prims: List[Tuple[int, List[tuple]]] = []

    def parse_dl(self, data: bytes):
        """Indexed display list: every attribute in self.attrs is a u16 index."""
        width = len(self.attrs)
        p, end = self.dl_start, self.dl_start + self.dl_size
        prims = []
        while p < end:
            op = data[p]
            if op == 0:
                p += 1
                continue
            if op & 0xF8 not in PRIMS:
                raise RoomError(f"batch {self.index}: bad display-list opcode {op:#x} at {p:#x}")
            count = struct.unpack_from(">H", data, p + 1)[0]
            p += 3
            if p + count * width * 2 > end:
                raise RoomError(f"batch {self.index}: display list overruns its size")
            verts = [struct.unpack_from(f">{width}H", data, p + i * width * 2) for i in range(count)]
            p += count * width * 2
            prims.append((op & 0xF8, verts))
        self.prims = prims
        return prims

    def triangles(self):
        for op, vs in self.prims:
            yield from strip_triangles(op, vs)


def strip_triangles(op, vs):
    if op == 0x90:
        for i in range(0, len(vs) - 2, 3):
            yield vs[i], vs[i + 1], vs[i + 2]
    elif op == 0x98:
        for i in range(len(vs) - 2):
            yield (vs[i], vs[i + 1], vs[i + 2]) if i % 2 == 0 else (vs[i + 1], vs[i], vs[i + 2])
    elif op == 0xA0:
        for i in range(1, len(vs) - 1):
            yield vs[0], vs[i], vs[i + 1]
    elif op == 0x80:
        for i in range(0, len(vs) - 3, 4):
            yield vs[i], vs[i + 1], vs[i + 2]
            yield vs[i], vs[i + 2], vs[i + 3]


class Material:
    """0x14-byte material: texture reference and sampler state."""

    def __init__(self, data: bytes, base: int, index: int):
        o = base + index * MATERIAL_SIZE
        if o + MATERIAL_SIZE > len(data):
            raise RoomError(f"material {index} outside file")
        self.index = index
        self.raw = data[o:o + MATERIAL_SIZE]
        self.texture, self.unk2 = struct.unpack_from(">hh", data, o)
        self.wrap_s, self.wrap_t = struct.unpack_from(">bb", data, o + 4)
        self.render_pass = data[o + 6]  # 0 opaque, 1/2 later passes (see doc)
        self.mip_filter = data[o + 7]   # 0: plain linear filter; else LOD bias from +8 used
        self.lod_bias = struct.unpack_from(">h", data, o + 8)[0]
        self.special = data[o + 0xA]   # nonzero: slot skipped by the normal TEV setup


class Texture:
    """0x0C-byte texture header; data offset is relative to the texture section."""

    def __init__(self, data: bytes, base: int, index: int):
        o = base + index * TEXTURE_SIZE
        self.index = index
        self.width, self.height, self.format, self.unk5, self.unk6, self.unk7, off = \
            struct.unpack_from(">HHBBBBI", data, o)
        self.offset = base + off
        self.size = gxtexture.data_size(self.format, self.width, self.height) \
            if self.format in gxtexture.BLOCK else 0
        if self.format not in gxtexture.BLOCK or self.offset + self.size > len(data):
            raise RoomError(f"texture {index}: bad format {self.format} or data outside file")
        self._rgba = None

    def rgba(self, data: bytes) -> bytes:
        if self._rgba is None:
            self._rgba = gxtexture.decode(self.format, data[self.offset:self.offset + self.size],
                                          self.width, self.height)
        return self._rgba


class Room:
    def __init__(self, data: bytes):
        if len(data) < 0x60 or data[0] != 2:
            raise RoomError("not a room file (first byte is not 2)")
        self.data = data
        self.version = data[0]
        self.name = data[1:12].split(b"\0")[0].decode("ascii", "replace")
        self.offsets = dict(zip(HEADER_FIELDS, struct.unpack_from(">15I", data, 0x0C)))
        self.flags = struct.unpack_from(">I", data, 0x48)[0]
        self.float_positions = bool(self.flags & 2)
        for k, v in self.offsets.items():
            if v >= len(data) or v % 4:
                raise RoomError(f"header offset {k} = {v:#x} invalid")
        self._parse()

    def section_end(self, start: int) -> int:
        later = [v for v in self.offsets.values() if v > start]
        return min(later) if later else len(self.data)

    def _parse(self):
        d = self.data
        o = self.offsets
        # nodes: walk the tree from node 0 (child = +2, next sibling = +4)
        self.nodes: Dict[int, Node] = {}
        self.order: List[int] = []
        nmax = (len(d) - o["nodes"]) // NODE_SIZE

        def walk(idx, parent_world):
            while idx != -1:
                if idx < 0 or idx >= nmax or idx in self.nodes:
                    raise RoomError(f"bad node link {idx}")
                n = Node(d, o["nodes"], idx)
                n.world = mat_mul(parent_world, n.local_matrix())
                self.nodes[idx] = n
                self.order.append(idx)
                if n.child != -1:
                    walk(n.child, n.world)
                idx = n.next
        walk(0, IDENTITY)

        self.parts: Dict[int, Part] = {}
        self.batches: Dict[int, Batch] = {}
        for n in self.nodes.values():
            for p, b in n.draws:
                if p not in self.parts:
                    self.parts[p] = Part(d, o["parts"], p)
                if b not in self.batches:
                    self.batches[b] = Batch(d, o["batches"], b)
        self.materials: Dict[int, Material] = {}
        for p in self.parts.values():
            for m in p.materials:
                if m >= 0 and m not in self.materials:
                    self.materials[m] = Material(d, o["materials"], m)
        self.textures: Dict[int, Texture] = {}
        for m in self.materials.values():
            if m.texture >= 0 and m.texture not in self.textures:
                self.textures[m.texture] = Texture(d, o["textures"], m.texture)
        for b in self.batches.values():
            b.parse_dl(d)
        self._check_indices()

    def _array(self, key: str, stride: int):
        start = self.offsets[key]
        if not start:
            return 0
        return (self.section_end(start) - start) // stride

    def _check_indices(self):
        pstride = 12 if self.float_positions else 6
        limits = {GX_POS: self._array("positions", pstride), GX_NRM: self._array("normals", 12),
                  GX_BINORMAL: self._array("normals", 12), GX_TANGENT: self._array("normals", 12),
                  GX_CLR0: self._array("colours", 4)}
        for i in range(4):
            limits[13 + i] = self._array(f"texcoord{i}", 8)
        self.counts = {"positions": 0, "normals": 0, "texcoords": 0}
        for b in self.batches.values():
            for op, vs in b.prims:
                for v in vs:
                    for a, ix in zip(b.attrs, v):
                        if ix >= limits[a]:
                            raise RoomError(f"batch {b.index}: attribute {a} index {ix} >= {limits[a]}")
                    self.counts["positions"] = max(self.counts["positions"], v[0] + 1)

    # --- vertex data ---
    def position(self, i: int):
        if self.float_positions:
            return struct.unpack_from(">3f", self.data, self.offsets["positions"] + 12 * i)
        return struct.unpack_from(">3h", self.data, self.offsets["positions"] + 6 * i)

    def normal(self, i: int):
        return struct.unpack_from(">3f", self.data, self.offsets["normals"] + 12 * i)

    def texcoord(self, slot: int, i: int):
        return struct.unpack_from(">2f", self.data, self.offsets[f"texcoord{slot}"] + 8 * i)

    def colour(self, i: int):
        return tuple(self.data[self.offsets["colours"] + 4 * i:self.offsets["colours"] + 4 * i + 4])

    def draw_calls(self):
        """Yield (node, part, batch) in the game's order (node tree, then node draw list)."""
        for ni in self.order:
            n = self.nodes[ni]
            for p, b in n.draws:
                yield n, self.parts[p], self.batches[b]

    def main_texture(self, part: Part) -> Optional[Texture]:
        m = part.materials[0]
        if m < 0:
            return None
        t = self.materials[m].texture
        return self.textures.get(t)

    def mesh(self):
        """World-space triangles: list of dicts per draw call with numpy-free tuples."""
        out = []
        for n, part, batch in self.draw_calls():
            w = n.world
            has_n = GX_NRM in batch.attrs
            uv_col = batch.attrs.index(GX_TEX0) if GX_TEX0 in batch.attrs else None
            tris = []
            for tri in batch.triangles():
                vv = []
                for v in tri:
                    x, y, z = self.position(v[0])
                    p = tuple(w[r][0] * x + w[r][1] * y + w[r][2] * z + w[r][3] for r in range(3))
                    nrm = None
                    if has_n:
                        nx, ny, nz = self.normal(v[1])
                        nrm = tuple(w[r][0] * nx + w[r][1] * ny + w[r][2] * nz for r in range(3))
                    uv = self.texcoord(0, v[uv_col]) if uv_col is not None else None
                    vv.append((p, nrm, uv))
                tris.append(vv)
            out.append(dict(node=n, part=part, batch=batch, tris=tris))
        return out


# ---------------------------------------------------------------- output


def write_obj(room: Room, outdir: Path, stem: str) -> Tuple[int, int]:
    outdir.mkdir(parents=True, exist_ok=True)
    mesh = room.mesh()
    head = [f"# room model {room.name!r} converted by tools/formats/room.py", f"mtllib {stem}.mtl"]
    lines: List[str] = []
    mtl: List[str] = []
    used_tex: Dict[str, Optional[Texture]] = {}
    pools: Dict[str, Dict[str, int]] = {"v": {}, "vt": {}, "vn": {}}

    def ref(kind: str, text: str) -> int:
        pool = pools[kind]
        if text not in pool:
            pool[text] = len(pool) + 1
            head.append(f"{kind} {text}")
        return pool[text]

    ntri = 0
    for call in mesh:
        part, batch, node = call["part"], call["batch"], call["node"]
        tex = room.main_texture(part)
        mname = f"part{part.index}"
        if mname not in used_tex:
            used_tex[mname] = tex
            mtl.append(f"newmtl {mname}")
            mtl.append("Kd 1 1 1" if tex else "Kd %.3f %.3f %.3f" % tuple(c / 255 for c in part.color[:3]))
            if tex is not None:
                fn = f"{stem}_tex{tex.index:02d}.png"
                if not (outdir / fn).exists():
                    gxtexture.write_png(outdir / fn, tex.rgba(room.data), tex.width, tex.height)
                mtl.append(f"map_Kd {fn}")
                if gxtexture_has_alpha(tex, room.data):
                    mtl.append(f"map_d {fn}")
            mtl.append("")
        lines.append(f"o node{node.index}_batch{batch.index}")
        lines.append(f"usemtl {mname}")
        for tri in call["tris"]:
            face = []
            for p, nrm, uv in reversed(tri):  # GX front faces are clockwise; OBJ wants CCW
                s = str(ref("v", "%.4f %.4f %.4f" % p))
                if uv is not None:
                    s += "/%d" % ref("vt", "%.6f %.6f" % (uv[0], 1.0 - uv[1]))
                if nrm is not None:
                    s += ("/" if uv is not None else "//") + "%d" % ref("vn", "%.5f %.5f %.5f" % nrm)
                face.append(s)
            lines.append("f " + " ".join(face))
            ntri += 1
    lines = head + lines
    (outdir / f"{stem}.obj").write_text("\n".join(lines) + "\n")
    (outdir / f"{stem}.mtl").write_text("\n".join(mtl) + "\n")
    return ntri, len({t.index for t in used_tex.values() if t is not None})


def gxtexture_has_alpha(tex: Texture, data: bytes) -> bool:
    return any(a < 255 for a in tex.rgba(data)[3::4])


def render(rooms, out: Path, size: int = 768, view: str = "oblique") -> None:
    """Small z-buffered software renderer: textured, lambert-lit, honours cull mode.

    `rooms` is a Room or a list of Rooms (drawn together; room files are in world space)."""
    import numpy as np
    from PIL import Image

    if isinstance(rooms, Room):
        rooms = [rooms]
    mesh = [dict(c, room=r) for r in rooms for c in r.mesh()]
    pts = [p for c in mesh for t in c["tris"] for p, _, _ in t]
    if not pts:
        raise RoomError("nothing to draw")
    P = np.array(pts)
    centre = (P.min(0) + P.max(0)) / 2
    yaw, pitch = {"oblique": (35, 55), "top": (0, 89.9), "front": (0, 10)}[view]
    yr, pr = math.radians(yaw), math.radians(pitch)
    # camera basis: looking down at the model from above / south-east
    fwd = np.array([-math.sin(yr) * math.cos(pr), -math.sin(pr), -math.cos(yr) * math.cos(pr)])
    right = np.cross(fwd, [0, 1, 0])
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    R = np.stack([right, up, -fwd])  # view space: x right, y up, z toward camera

    def project(p):
        v = (np.asarray(p) - centre) @ R.T
        return v

    V = project(P)
    span = max(np.ptp(V[:, 0]), np.ptp(V[:, 1])) * 1.04 or 1.0
    scale = size / span
    W = H = size
    zbuf = np.full((H, W), -np.inf, dtype=np.float32)
    img = np.zeros((H, W, 3), dtype=np.float32)
    img[:] = (0.12, 0.12, 0.16)
    light = np.array([0.3, 0.8, 0.5])
    light /= np.linalg.norm(light)
    texcache = {}

    def texarr(room, tex):
        key = (id(room), tex.index)
        if key not in texcache:
            a = np.frombuffer(tex.rgba(room.data), dtype=np.uint8).reshape(tex.height, tex.width, 4)
            texcache[key] = a.astype(np.float32) / 255.0
        return texcache[key]

    passes = sorted(mesh, key=lambda c: render_pass(c["room"], c["part"]))
    for call in passes:
        part, batch, room = call["part"], call["batch"], call["room"]
        tex = room.main_texture(part)
        ta = texarr(room, tex) if tex is not None else None
        mat = room.materials.get(part.materials[0]) if part.materials[0] >= 0 else None
        base = np.array(part.color[:3], dtype=np.float32) / 255.0 if part.use_mat_color else np.ones(3)
        for tri in call["tris"]:
            v = project([t[0] for t in tri])
            sx = (v[:, 0] * scale) + W / 2
            sy = H / 2 - (v[:, 1] * scale)
            area = (sx[1] - sx[0]) * (sy[2] - sy[0]) - (sx[2] - sx[0]) * (sy[1] - sy[0])
            if area == 0:
                continue
            # GX front faces are clockwise on screen (y down): area > 0 here
            if batch.cull == 2 and area < 0:
                continue
            if batch.cull == 1 and area > 0:
                continue
            x0, x1 = int(max(0, math.floor(sx.min()))), int(min(W - 1, math.ceil(sx.max())))
            y0, y1 = int(max(0, math.floor(sy.min()))), int(min(H - 1, math.ceil(sy.max())))
            if x0 > x1 or y0 > y1:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            w0 = ((sx[1] - gx) * (sy[2] - gy) - (sx[2] - gx) * (sy[1] - gy)) / area
            w1 = ((sx[2] - gx) * (sy[0] - gy) - (sx[0] - gx) * (sy[2] - gy)) / area
            w2 = 1 - w0 - w1
            inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
            if not inside.any():
                continue
            z = w0 * v[0, 2] + w1 * v[1, 2] + w2 * v[2, 2]
            zb = zbuf[y0:y1 + 1, x0:x1 + 1]
            m = inside & (z > zb)
            if not m.any():
                continue
            col = np.broadcast_to(base, m.shape + (3,)).copy()
            alpha = np.ones(m.shape, dtype=np.float32)
            if ta is not None and tri[0][2] is not None:
                uv = np.array([t[2] for t in tri])
                u = w0 * uv[0, 0] + w1 * uv[1, 0] + w2 * uv[2, 0]
                t_ = w0 * uv[0, 1] + w1 * uv[1, 1] + w2 * uv[2, 1]
                tx = wrap_coord(u * tex.width, tex.width, mat.wrap_s if mat else 1)
                ty = wrap_coord(t_ * tex.height, tex.height, mat.wrap_t if mat else 1)
                s = ta[ty, tx]
                col = col * s[..., :3]
                alpha = s[..., 3]
            if tri[0][1] is not None:
                nrm = np.mean([t[1] for t in tri], axis=0)
                ln = np.linalg.norm(nrm)
                shade = 0.45 + 0.55 * max(0.0, float(nrm @ light) / ln) if ln else 1.0
            else:
                shade = 1.0
            m &= alpha >= 0.5
            col = col * shade
            zb[m] = z[m]
            img[y0:y1 + 1, x0:x1 + 1][m] = col[m]
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(out)


def render_pass(room: Room, part: Part) -> int:
    if part.pass_override:
        return part.pass_override
    m = part.materials[0]
    return room.materials[m].render_pass if m >= 0 else 0


def wrap_coord(c, n, mode):
    import numpy as np
    i = np.floor(c).astype(np.int64)
    if mode == 0:
        return np.clip(i, 0, n - 1)
    if mode == 2:
        i = np.mod(i, 2 * n)
        return np.where(i >= n, 2 * n - 1 - i, i)
    return np.mod(i, n)


# ---------------------------------------------------------------- CLI


def describe(room: Room, verbose: bool = False) -> str:
    lines = [f"name {room.name!r}  version {room.version}  flags {room.flags:#x}"
             f"  ({'float' if room.float_positions else 's16'} positions)"]
    for k, v in room.offsets.items():
        if v:
            lines.append(f"  {k:13s} {v:#08x}")
    ntri = sum(sum(1 for _ in b.triangles()) for b in room.batches.values())
    lines.append(f"nodes {len(room.nodes)}  parts {len(room.parts)}  batches {len(room.batches)}"
                 f"  materials {len(room.materials)}  textures {len(room.textures)}"
                 f"  positions {room.counts['positions']}  triangles {ntri}")
    corners = []
    for n in room.nodes.values():
        if n.draws:  # node boxes are in the node's local (pre-transform) space
            for cx in (n.bbox_min[0], n.bbox_max[0]):
                for cy in (n.bbox_min[1], n.bbox_max[1]):
                    for cz in (n.bbox_min[2], n.bbox_max[2]):
                        corners.append([sum(n.world[r][k] * c for k, c in enumerate((cx, cy, cz))) + n.world[r][3]
                                        for r in range(3)])
    if corners:
        lines.append("world bounds (from node boxes) " + " ".join(
            f"{min(c[i] for c in corners):.0f}..{max(c[i] for c in corners):.0f}" for i in range(3)))
    if verbose:
        for i in room.order:
            n = room.nodes[i]
            lines.append(f"node {i:3d} parent {n.parent:3d} child {n.child:3d} next {n.next:3d}"
                         f" flags {n.flags:#06x} T {tuple(round(x, 2) for x in n.translation)}"
                         f" R {tuple(round(x, 2) for x in n.rotation)} S {tuple(round(x, 3) for x in n.scale)}"
                         f" draws {n.draws}")
        for i, p in sorted(room.parts.items()):
            lines.append(f"part {i:3d} matcol {p.use_mat_color} colour {p.color} pass {p.pass_override}"
                         f" materials {[m for m in p.materials if m >= 0]} anim {p.anim_slot}")
        for i, b in sorted(room.batches.items()):
            lines.append(f"batch {i:3d} faces {b.face_count:5d} dl {b.dl_start:#x}+{b.dl_size:#x}"
                         f" attrs {b.attr_mask:#06x} lit {b.lit} cull {CULL.get(b.cull, b.cull)}"
                         f" tex {b.tex_count} nbt {b.nbt}")
        for i, m in sorted(room.materials.items()):
            lines.append(f"material {i:3d} texture {m.texture:3d} wrap {WRAP.get(m.wrap_s)}/{WRAP.get(m.wrap_t)}"
                         f" pass {m.render_pass} mip {m.mip_filter} bias {m.lod_bias} special {m.special}")
        for i, t in sorted(room.textures.items()):
            lines.append(f"texture {i:3d} {t.width}x{t.height} {gxtexture.FORMAT_NAMES.get(t.format)}"
                         f" @{t.offset:#x} unk {t.unk5:#x} {t.unk6:#x} {t.unk7:#x}")
    return "\n".join(lines)


def iter_inputs(paths):
    """Yield (name, bytes) for room-style files, looking inside RARC/Yay0 archives."""
    import rarc
    import yay0
    for root in paths:
        root = Path(root)
        files = sorted(root.rglob("*")) if root.is_dir() else [root]
        for f in files:
            if not f.is_file():
                continue
            data = f.read_bytes()
            if yay0.is_yay0(data):
                data = yay0.decompress(data)
            if data[:4] == b"RARC":
                arc = rarc.Rarc(data)
                for name, entry in arc.walk():
                    member = arc.read(entry)
                    if yay0.is_yay0(member):
                        member = yay0.decompress(member)
                    if name.endswith(".bin") and member[:1] == b"\2":
                        yield f"{f}:{name}", member
            elif f.suffix == ".bin" and data[:1] == b"\2":
                yield str(f), data


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("info")
    a.add_argument("file")
    a.add_argument("-v", "--verbose", action="store_true")
    a = sub.add_parser("obj")
    a.add_argument("file")
    a.add_argument("outdir")
    a = sub.add_parser("render")
    a.add_argument("file")
    a.add_argument("out")
    a.add_argument("--size", type=int, default=768)
    a.add_argument("--view", choices=["oblique", "top", "front"], default="oblique")
    a.add_argument("--add", action="append", default=[], metavar="FILE",
                   help="draw another room file in the same picture (repeatable)")
    a = sub.add_parser("scan")
    a.add_argument("roots", nargs="+")
    args = ap.parse_args()

    if args.cmd == "scan":
        ok = bad = 0
        for name, data in iter_inputs(args.roots):
            try:
                Room(data)
                ok += 1
            except (RoomError, struct.error) as e:
                bad += 1
                print(f"FAIL {name}: {e}")
        print(f"{ok} parsed, {bad} failed")
        return 1 if bad else 0

    room = Room(Path(args.file).read_bytes())
    if args.cmd == "info":
        print(describe(room, args.verbose))
    elif args.cmd == "obj":
        stem = Path(args.file).stem
        ntri, ntex = write_obj(room, Path(args.outdir), stem)
        print(f"wrote {args.outdir}/{stem}.obj: {ntri} triangles, {ntex} textures")
    elif args.cmd == "render":
        render([room] + [Room(Path(f).read_bytes()) for f in args.add], Path(args.out), args.size, args.view)
        print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
