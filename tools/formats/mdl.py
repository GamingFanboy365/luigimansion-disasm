#!/usr/bin/env python3
"""Luigi's Mansion model (.mdl, magic 04 B4) reader, OBJ exporter and preview renderer.

The layout was worked out from the game's own loader and draw code in main.dol
(see docs/format_mdl.md for the field-by-field derivation). All values are
big-endian. The file is one block that the game relocates in place: every
section pointer in the header is an offset from the start of the file.

Header (0x80 bytes):
  0x00 u16 magic 0x04B4          0x02 u16 0
  0x04 u16 unknown (not read by the loader or renderer)
  0x08 u16 joint/node count      0x0A u16 packet count (the table holds 2x this)
  0x0C u16 envelope count        0x0E u16 joint count again (always equal to 0x08)
  0x10 u16 position count        0x12 u16 normal count
  0x14 u16 colour count          0x16 u16 texcoord count
  0x20 u16 texture count         0x24 u16 sampler count
  0x26 u16 shape count           0x28 u16 material count
  0x2A u16 draw-element count
  0x30 nodes (0x10 each)          0x34 packets (0x20 each)
  0x38 inverse bind matrices (3x4 f32, one per joint)
  0x3C envelope weights (f32)     0x40 envelope joint indices (u16)
  0x44 envelope weight counts (u8, one per envelope)
  0x48 positions (3 f32)          0x4C normals (3 f32)
  0x50 colours (RGBA8)            0x54 texcoords (2 f32)
  0x60 texture offset table (u32 each, count at 0x20)
  0x68 materials (0x120 each)     0x6C samplers (8 each)
  0x70 shapes (8 each)            0x74 draw elements (4 each)
  0x58, 0x5C, 0x64, 0x78, 0x7C are zero in every file on the disc.

Usage:
  mdl.py info FILE...            summary of each model (FILE may be .mdl, .szp, .arc)
  mdl.py obj FILE OUTDIR         Wavefront OBJ + MTL + PNG textures
  mdl.py render FILE OUT.png     software preview (needs numpy)
"""

import argparse
import math
import struct
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gxtexture  # noqa: E402
import rarc  # noqa: E402
import yay0  # noqa: E402

MAGIC = b"\x04\xB4"

# Game texture format byte -> GX texture format (table at 0x80338C30, used by
# the material setup at 0x80058C30 when it builds the GXTexObj).
TEX_FORMAT = {0: 8, 1: 9, 2: 10, 3: 0, 4: 1, 5: 2, 6: 3, 7: 4, 8: 5, 9: 6, 10: 14}

# GX primitive opcodes (upper 5 bits of the command byte).
PRIM_NAMES = {0x80: "quads", 0x90: "triangles", 0x98: "tristrip", 0xA0: "trifan",
              0xA8: "lines", 0xB0: "linestrip", 0xB8: "points"}

Mtx = Tuple[float, ...]  # 12 floats, row-major 3x4
IDENTITY: Mtx = (1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0)


@dataclass
class Node:
    index: int        # +0x0 own index (also the joint / matrix index)
    child: int        # +0x2 first child, relative to this node (0 = none)
    sibling: int      # +0x4 next sibling, relative to this node (0 = none)
    flags: int        # +0x6 low two bits select the matrix mode (2 = billboard-like)
    element_count: int  # +0x8
    first_element: int  # +0xA index into the draw-element table


@dataclass
class Packet:
    dl_offset: int    # +0x0 display list, offset from file start
    dl_size: int      # +0x4
    cull: int         # +0x8 GX cull mode (0 none, 1 front, 2 back, 3 all)
    matrices: List[int]  # +0xA count, +0xC u16[10]; 0xFFFF = slot unused


@dataclass
class Shape:
    flags: int        # bit 24: lighting on, bit 25: NBT3 normals (three indices)
    packet_count: int
    first_packet: int

    @property
    def nbt(self) -> bool:
        return bool(self.flags & 0x02000000)

    @property
    def lit(self) -> bool:
        return bool(self.flags & 0x01000000)


@dataclass
class Layer:
    kind: int         # 0: texcoord from TEX0, 2: normal-generated (environment) map
    sampler: int
    params: Tuple[float, ...]  # scale S, scale T, rotation, translate S, translate T, centre S, centre T


@dataclass
class Material:
    color: Tuple[int, int, int, int]  # +0x0 RGBA material colour
    vtx_color: int    # +0x4 non-zero: colour channel takes vertex colour
    vtx_alpha: int    # +0x5 non-zero: alpha channel takes vertex alpha
    blend: int        # +0x6 base transparency class
    flags: int        # +0x8 bit 0: two colour channels, bit 1: hidden
    layers: List[Layer]


@dataclass
class Sampler:
    texture: int      # +0x0 index into the texture table
    unknown: int      # +0x2 always 0xFFFF
    wrap_s: int       # +0x4 GX wrap mode (0 clamp, 1 repeat, 2 mirror)
    wrap_t: int       # +0x5
    flags: int        # +0x6 low two bits: transparency class, bit 2: two-stage texgen


@dataclass
class Texture:
    offset: int
    format: int       # game format byte (see TEX_FORMAT)
    width: int
    height: int

    @property
    def gx_format(self) -> int:
        return TEX_FORMAT.get(self.format, -1)


@dataclass
class Vertex:
    mtx: int          # matrix slot byte (slot * 3)
    pos: int
    nrm: int = -1
    clr: int = -1
    uv: int = -1


@dataclass
class Primitive:
    op: int
    vertices: List[Vertex]


@dataclass
class Mesh:
    node: int
    material: int
    shape: int
    packet: int
    primitives: List[Primitive] = field(default_factory=list)


class Model:
    def __init__(self, data: bytes, name: str = "model"):
        if data[:2] != MAGIC:
            raise ValueError("not an 04B4 model")
        self.data = data
        self.name = name
        h = struct.unpack_from(">24H", data, 0)
        self.unknown04 = h[2]
        (self.joint_count, self.packet_count, self.envelope_count, self.joint_count2,
         self.pos_count, self.nrm_count, self.clr_count, self.uv_count) = h[4:12]
        self.texture_count = h[16]
        self.sampler_count, self.shape_count, self.material_count, self.element_count = h[18:22]
        o = struct.unpack_from(">20I", data, 0x30)
        self.offsets = o
        (self.o_nodes, self.o_packets, self.o_invbind, self.o_weights, self.o_wjoints,
         self.o_wcounts, self.o_pos, self.o_nrm, self.o_clr, self.o_uv) = o[:10]
        self.o_textures, self.o_materials, self.o_samplers, self.o_shapes, self.o_elements = (
            o[12], o[14], o[15], o[16], o[17])

        self.nodes = [Node(*struct.unpack_from(">hhhHHH", data, self.o_nodes + 16 * i))
                      for i in range(self.joint_count)]
        # The packet table holds two sets of `packet count` entries: the full
        # vertex layout, then position-only copies for the single-colour pass.
        packets = []
        for i in range(2 * self.packet_count):
            off, size, cull, n = struct.unpack_from(">IIHH", data, self.o_packets + 0x20 * i)
            mtx = list(struct.unpack_from(">10H", data, self.o_packets + 0x20 * i + 0xC))[:n]
            packets.append(Packet(off, size, cull, mtx))
        self.packets = packets[:self.packet_count]
        self.silhouette_packets = packets[self.packet_count:]
        self.invbind: List[Mtx] = [struct.unpack_from(">12f", data, self.o_invbind + 48 * i)
                                   for i in range(self.joint_count)]
        counts = data[self.o_wcounts:self.o_wcounts + self.envelope_count]
        total = sum(counts)
        weights = struct.unpack_from(f">{total}f", data, self.o_weights)
        joints = struct.unpack_from(f">{total}H", data, self.o_wjoints)
        self.envelopes: List[List[Tuple[int, float]]] = []
        p = 0
        for n in counts:
            self.envelopes.append(list(zip(joints[p:p + n], weights[p:p + n])))
            p += n
        self.positions = [struct.unpack_from(">3f", data, self.o_pos + 12 * i) for i in range(self.pos_count)]
        self.normals = [struct.unpack_from(">3f", data, self.o_nrm + 12 * i) for i in range(self.nrm_count)]
        self.colors = [tuple(data[self.o_clr + 4 * i:self.o_clr + 4 * i + 4]) for i in range(self.clr_count)]
        self.uvs = [struct.unpack_from(">2f", data, self.o_uv + 8 * i) for i in range(self.uv_count)]
        self.textures = []
        for i in range(self.texture_count):
            t = struct.unpack_from(">I", data, self.o_textures + 4 * i)[0]
            fmt, _pad, w, ht = struct.unpack_from(">BBHH", data, t)
            self.textures.append(Texture(t, fmt, w, ht))
        self.samplers = [Sampler(*struct.unpack_from(">HHBBB", data, self.o_samplers + 8 * i))
                         for i in range(self.sampler_count)]
        self.shapes = [Shape(*struct.unpack_from(">IHH", data, self.o_shapes + 8 * i))
                       for i in range(self.shape_count)]
        self.materials = []
        for i in range(self.material_count):
            b = self.o_materials + 0x120 * i
            color = tuple(data[b:b + 4])
            vc, va, blend, nlayers, flags = struct.unpack_from(">BBBBB", data, b + 4)
            layers = []
            for j in range(nlayers):
                kind, _pad, samp = struct.unpack_from(">BBh", data, b + 0x20 + 0x20 * j)
                params = struct.unpack_from(">7f", data, b + 0x24 + 0x20 * j)
                layers.append(Layer(kind, samp, params))
            self.materials.append(Material(color, vc, va, blend, flags, layers))
        self.elements = [struct.unpack_from(">HH", data, self.o_elements + 4 * i)
                         for i in range(self.element_count)]
        self._meshes: Optional[List[Mesh]] = None
        self._texcache: Dict[int, bytes] = {}

    # -- geometry -----------------------------------------------------------

    def vertex_size(self, shape: Shape) -> int:
        size = 3 + 2                                  # PNMTXIDX + 2 TEXnMTXIDX bytes, POS index
        if shape.nbt:
            size += 6                                 # NBT3: three u16 indices
        elif self.nrm_count:
            size += 2
        if self.clr_count:
            size += 2
        if self.uv_count:
            size += 2
        return size

    def decode_packet(self, shape: Shape, packet: Packet) -> List[Primitive]:
        d = self.data
        vs = self.vertex_size(shape)
        q, end = packet.dl_offset, packet.dl_offset + packet.dl_size
        prims = []
        while q < end:
            op = d[q]
            if op == 0:                               # GX_NOP padding
                q += 1
                continue
            if op & 0xF8 not in PRIM_NAMES:
                raise ValueError(f"bad display list opcode {op:#x} at {q:#x}")
            n = struct.unpack_from(">H", d, q + 1)[0]
            q += 3
            verts = []
            for _ in range(n):
                v = Vertex(d[q], struct.unpack_from(">H", d, q + 3)[0])
                r = q + 5
                if shape.nbt or self.nrm_count:
                    v.nrm = struct.unpack_from(">H", d, r)[0]
                    r += 6 if shape.nbt else 2
                if self.clr_count:
                    v.clr = struct.unpack_from(">H", d, r)[0]
                    r += 2
                if self.uv_count:
                    v.uv = struct.unpack_from(">H", d, r)[0]
                verts.append(v)
                q += vs
            prims.append(Primitive(op & 0xF8, verts))
        if q > end:
            raise ValueError(f"display list at {packet.dl_offset:#x} overruns its size")
        return prims

    def decode_silhouette_packet(self, packet: Packet) -> List[Primitive]:
        """Second packet set (drawn by fn_8005A280): PNMTXIDX u8, POS u16, CLR0 u8 index."""
        d = self.data
        q, end = packet.dl_offset, packet.dl_offset + packet.dl_size
        prims = []
        while q < end:
            op = d[q]
            if op == 0:
                q += 1
                continue
            if op & 0xF8 not in PRIM_NAMES:
                raise ValueError(f"bad display list opcode {op:#x} at {q:#x}")
            n = struct.unpack_from(">H", d, q + 1)[0]
            verts = [Vertex(d[q + 3 + 4 * i], struct.unpack_from(">H", d, q + 4 + 4 * i)[0], clr=d[q + 6 + 4 * i])
                     for i in range(n)]
            prims.append(Primitive(op & 0xF8, verts))
            q += 3 + 4 * n
        if q > end:
            raise ValueError(f"display list at {packet.dl_offset:#x} overruns its size")
        return prims

    def meshes(self) -> List[Mesh]:
        if self._meshes is None:
            out = []
            for node in self.nodes:
                for e in range(node.first_element, node.first_element + node.element_count):
                    mat, shp = self.elements[e]
                    shape = self.shapes[shp]
                    for p in range(shape.first_packet, shape.first_packet + shape.packet_count):
                        out.append(Mesh(node.index, mat, shp, p,
                                        self.decode_packet(shape, self.packets[p])))
            self._meshes = out
        return self._meshes

    def rest_matrices(self) -> List[Mtx]:
        """Matrix table as the draw code indexes it (joints, then envelopes), in the bind pose.

        In game the joint matrices come from the animation; the bind pose is the
        inverse of each joint's inverse bind matrix, which makes every envelope
        matrix the identity.
        """
        joints = [mtx_inverse(m) for m in self.invbind]
        out = list(joints)
        for env in self.envelopes:
            acc = [0.0] * 12
            for j, w in env:
                m = mtx_mul(joints[j], self.invbind[j])
                acc = [a + w * b for a, b in zip(acc, m)]
            out.append(tuple(acc))
        return out

    def triangles(self):
        """Yield (mesh, [(pos, nrm, uv, rgba)] * 3) in model space, bind pose, CCW front faces.

        A packet slot of 0xFFFF loads nothing, so the vertex uses whatever matrix an
        earlier packet left in that GX matrix slot; this is tracked in draw order.
        """
        mats = self.rest_matrices()
        slots = [0xFFFF] * 10
        self.unresolved = 0
        for mesh in self.meshes():
            packet = self.packets[mesh.packet]
            for i, idx in enumerate(packet.matrices):
                if idx != 0xFFFF:
                    slots[i] = idx
            current = list(slots)

            def xf(v: Vertex):
                slot = v.mtx // 3
                idx = current[slot] if slot < 10 else 0xFFFF
                if idx < len(mats):
                    m = mats[idx]
                else:
                    m = IDENTITY
                    self.unresolved += 1
                p = mtx_apply(m, self.positions[v.pos])
                n = mtx_apply_dir(m, self.normals[v.nrm]) if 0 <= v.nrm < len(self.normals) else None
                uv = self.uvs[v.uv] if 0 <= v.uv < len(self.uvs) else None
                c = self.colors[v.clr] if 0 <= v.clr < len(self.colors) else None
                return (p, n, uv, c)

            for prim in mesh.primitives:
                for a, b, c in prim_triangles(prim):
                    yield mesh, (xf(a), xf(b), xf(c))

    # -- textures -----------------------------------------------------------

    def texture_rgba(self, index: int) -> Optional[bytes]:
        if index in self._texcache:
            return self._texcache[index]
        t = self.textures[index]
        if t.gx_format not in gxtexture.BLOCK or t.gx_format in (8, 9, 10):
            return None                               # palette formats never occur
        size = gxtexture.data_size(t.gx_format, t.width, t.height)
        rgba = gxtexture.decode(t.gx_format, self.data[t.offset + 0x20:t.offset + 0x20 + size],
                                t.width, t.height)
        self._texcache[index] = rgba
        return rgba

    def material_texture(self, mat: int) -> Optional[Tuple[int, Sampler]]:
        """The texture a material maps with its first texcoord-driven layer."""
        if not 0 <= mat < len(self.materials):
            return None
        for layer in self.materials[mat].layers:
            if layer.kind == 0 and 0 <= layer.sampler < len(self.samplers):
                s = self.samplers[layer.sampler]
                if s.texture < len(self.textures):
                    return s.texture, s
        return None


# -- small matrix helpers (3x4 row-major) ------------------------------------

def mtx_mul(a: Mtx, b: Mtx) -> Mtx:
    out = []
    for r in range(3):
        for c in range(4):
            v = sum(a[r * 4 + k] * b[k * 4 + c] for k in range(3))
            if c == 3:
                v += a[r * 4 + 3]
            out.append(v)
    return tuple(out)


def mtx_inverse(m: Mtx) -> Mtx:
    a, b, c, tx, d, e, f, ty, g, h, i, tz = m
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    if abs(det) < 1e-12:
        return IDENTITY
    inv = [(e * i - f * h) / det, (c * h - b * i) / det, (b * f - c * e) / det,
           (f * g - d * i) / det, (a * i - c * g) / det, (c * d - a * f) / det,
           (d * h - e * g) / det, (b * g - a * h) / det, (a * e - b * d) / det]
    t = [-(inv[r * 3] * tx + inv[r * 3 + 1] * ty + inv[r * 3 + 2] * tz) for r in range(3)]
    return (inv[0], inv[1], inv[2], t[0], inv[3], inv[4], inv[5], t[1], inv[6], inv[7], inv[8], t[2])


def mtx_apply(m: Mtx, p: Sequence[float]) -> Tuple[float, float, float]:
    return tuple(m[r * 4] * p[0] + m[r * 4 + 1] * p[1] + m[r * 4 + 2] * p[2] + m[r * 4 + 3] for r in range(3))


def mtx_apply_dir(m: Mtx, n: Sequence[float]) -> Tuple[float, float, float]:
    v = [m[r * 4] * n[0] + m[r * 4 + 1] * n[1] + m[r * 4 + 2] * n[2] for r in range(3)]
    ln = math.sqrt(sum(x * x for x in v)) or 1.0
    return tuple(x / ln for x in v)


def prim_triangles(prim: Primitive):
    """Split a GX primitive into triangles with counter-clockwise front faces.

    GX treats clockwise triangles as front-facing (the packets cull GX_CULL_BACK),
    so each triangle is emitted reversed.
    """
    v = prim.vertices
    tris = []
    if prim.op == 0x90:
        tris = [(v[i], v[i + 1], v[i + 2]) for i in range(0, len(v) - 2, 3)]
    elif prim.op == 0x98:
        for i in range(len(v) - 2):
            tris.append((v[i], v[i + 1], v[i + 2]) if i % 2 == 0 else (v[i + 1], v[i], v[i + 2]))
    elif prim.op == 0xA0:
        tris = [(v[0], v[i], v[i + 1]) for i in range(1, len(v) - 1)]
    elif prim.op == 0x80:
        for i in range(0, len(v) - 3, 4):
            tris += [(v[i], v[i + 1], v[i + 2]), (v[i], v[i + 2], v[i + 3])]
    return [(a, c, b) for a, b, c in tris]


# -- containers ---------------------------------------------------------------

def load_models(path: Path) -> List[Model]:
    data = path.read_bytes()
    return models_from_bytes(data, path.name)


def models_from_bytes(data: bytes, name: str) -> List[Model]:
    if yay0.is_yay0(data):
        data = yay0.decompress(data)
    if data[:2] == MAGIC:
        return [Model(data, name)]
    if data[:4] == b"RARC":
        arc = rarc.Rarc(data)
        out = []
        for p, e in arc.walk():
            blob = arc.read(e)
            if blob[:2] == MAGIC or blob[:4] == b"RARC" or yay0.is_yay0(blob):
                try:
                    out += models_from_bytes(blob, p)
                except ValueError:
                    pass
        return out
    raise ValueError(f"{name}: not a model, Yay0 or RARC file")


# -- commands -----------------------------------------------------------------

def info(model: Model) -> str:
    lines = [f"{model.name}: {len(model.data)} bytes, field 0x04 = {model.unknown04}"]
    lines.append(f"  joints {model.joint_count}  envelopes {model.envelope_count}  packets {model.packet_count}"
                 f"  shapes {model.shape_count}  materials {model.material_count}"
                 f"  samplers {model.sampler_count}  textures {model.texture_count}"
                 f"  elements {model.element_count}")
    lines.append(f"  positions {model.pos_count}  normals {model.nrm_count}  colours {model.clr_count}"
                 f"  texcoords {model.uv_count}")
    for t in model.textures:
        lines.append(f"  texture @{t.offset:#x}: {t.width}x{t.height} "
                     f"{gxtexture.FORMAT_NAMES.get(t.gx_format, '?')}")
    ntri = 0
    for mesh in model.meshes():
        for prim in mesh.primitives:
            ntri += len(prim_triangles(prim))
    sil = sum(len(prim_triangles(p)) for pk in model.silhouette_packets
              for p in model.decode_silhouette_packet(pk))
    lines.append(f"  meshes {len(model.meshes())}  triangles {ntri}  silhouette triangles {sil}")
    return "\n".join(lines)


def export_obj(model: Model, outdir: Path) -> Path:
    outdir.mkdir(parents=True, exist_ok=True)
    stem = Path(model.name).stem
    obj, mtl = [f"mtllib {stem}.mtl"], []
    written_tex = set()
    for i, mat in enumerate(model.materials):
        r, g, b, a = mat.color
        mtl += [f"newmtl mat{i}", f"Kd {r / 255:.4f} {g / 255:.4f} {b / 255:.4f}", f"d {a / 255:.4f}"]
        tex = model.material_texture(i)
        if tex is not None:
            ti = tex[0]
            png = f"{stem}_tex{ti}.png"
            if ti not in written_tex:
                rgba = model.texture_rgba(ti)
                if rgba is not None:
                    t = model.textures[ti]
                    gxtexture.write_png(outdir / png, rgba, t.width, t.height)
                    written_tex.add(ti)
            if ti in written_tex:
                mtl.append(f"map_Kd {png}")
        mtl.append("")
    nv = 0
    cur = None
    for mesh, tri in model.triangles():
        key = (mesh.node, mesh.material)
        if key != cur:
            obj.append(f"o node{mesh.node}_mat{mesh.material}")
            obj.append(f"usemtl mat{mesh.material}")
            cur = key
        face = []
        for p, n, uv, _c in tri:
            nv += 1
            obj.append("v %.6f %.6f %.6f" % p)
            obj.append("vt %.6f %.6f" % ((uv[0], 1.0 - uv[1]) if uv else (0.0, 0.0)))
            obj.append("vn %.6f %.6f %.6f" % (n if n else (0.0, 1.0, 0.0)))
            face.append(f"{nv}/{nv}/{nv}")
        obj.append("f " + " ".join(face))
    path = outdir / f"{stem}.obj"
    path.write_text("\n".join(obj) + "\n")
    (outdir / f"{stem}.mtl").write_text("\n".join(mtl) + "\n")
    return path


def render(model: Model, out: Path, size: int = 512, yaw: float = 35.0, pitch: float = 20.0,
           textured: bool = True):
    """Orthographic z-buffered preview, Y up, seen from the +Z/+X side."""
    import numpy as np

    tris = list(model.triangles())
    img = np.zeros((size, size, 3), np.float32)
    img[:] = (0.18, 0.18, 0.22)
    if not tris:
        gxtexture.write_png(out, (np.concatenate([img, np.ones((size, size, 1))], 2) * 255)
                            .astype(np.uint8).tobytes(), size, size)
        return 0
    P = np.array([[v[0] for v in t] for _, t in tris], np.float64)        # (T,3,3)
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    R = rx @ ry
    V = P @ R.T
    lo, hi = V.reshape(-1, 3).min(0), V.reshape(-1, 3).max(0)
    centre = (lo + hi) / 2
    scale = 0.9 * size / max(hi[0] - lo[0], hi[1] - lo[1], 1e-6)
    sx = (V[..., 0] - centre[0]) * scale + size / 2
    syy = size / 2 - (V[..., 1] - centre[1]) * scale
    sz = V[..., 2]
    zbuf = np.full((size, size), -np.inf)
    light = np.array([0.4, 0.7, 0.6])
    light /= np.linalg.norm(light)
    texcache = {}
    for t, (mesh, tri) in enumerate(tris):
        x, y, z = sx[t], syy[t], sz[t]
        x0, x1 = int(max(0, math.floor(x.min()))), int(min(size - 1, math.ceil(x.max())))
        y0, y1 = int(max(0, math.floor(y.min()))), int(min(size - 1, math.ceil(y.max())))
        if x0 > x1 or y0 > y1:
            continue
        den = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(den) < 1e-12:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        w0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / den
        w1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / den
        w2 = 1 - w0 - w1
        inside = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not inside.any():
            continue
        zz = w0 * z[0] + w1 * z[1] + w2 * z[2]
        sub = zbuf[y0:y1 + 1, x0:x1 + 1]
        mask = inside & (zz > sub)
        if not mask.any():
            continue
        # face normal for shading (both sides lit)
        e1, e2 = P[t, 1] - P[t, 0], P[t, 2] - P[t, 0]
        fn = np.cross(e1, e2)
        ln = np.linalg.norm(fn)
        fn = fn / ln if ln > 0 else np.array([0, 1.0, 0])
        shade = 0.35 + 0.65 * abs(float(fn @ light))
        mat = model.materials[mesh.material] if mesh.material < len(model.materials) else None
        base = np.array(mat.color[:3], np.float32) / 255 if mat else np.ones(3, np.float32)
        col = np.broadcast_to(base, mask.shape + (3,)).copy()
        alpha = np.ones(mask.shape, np.float32)
        if mat and mat.vtx_color and all(v[3] is not None for v in tri):
            cs = np.array([v[3][:3] for v in tri], np.float32) / 255
            col = (w0[..., None] * cs[0] + w1[..., None] * cs[1] + w2[..., None] * cs[2])
        tex = model.material_texture(mesh.material) if textured else None
        if tex is not None and all(v[2] is not None for v in tri):
            ti, samp = tex
            if ti not in texcache:
                rgba = model.texture_rgba(ti)
                tx = model.textures[ti]
                texcache[ti] = (None if rgba is None else
                                np.frombuffer(rgba, np.uint8).reshape(tx.height, tx.width, 4)
                                .astype(np.float32) / 255)
            timg = texcache[ti]
            if timg is not None:
                uv = np.array([v[2] for v in tri], np.float32)
                u = w0 * uv[0, 0] + w1 * uv[1, 0] + w2 * uv[2, 0]
                vv = w0 * uv[0, 1] + w1 * uv[1, 1] + w2 * uv[2, 1]
                th, tw = timg.shape[:2]
                iu = wrap(np.floor(u * tw).astype(np.int64), tw, samp.wrap_s)
                iv = wrap(np.floor(vv * th).astype(np.int64), th, samp.wrap_t)
                texel = timg[iv, iu]
                col = col * texel[..., :3]
                alpha = texel[..., 3]
        mask &= alpha > 0.3
        col = col * shade
        sub[mask] = zz[mask]
        img[y0:y1 + 1, x0:x1 + 1][mask] = col[mask]
    rgba = np.concatenate([np.clip(img, 0, 1), np.ones((size, size, 1), np.float32)], 2)
    gxtexture.write_png(out, (rgba * 255).astype(np.uint8).tobytes(), size, size)
    return len(tris)


def wrap(i, n: int, mode: int):
    import numpy as np
    if mode == 1:
        return np.mod(i, n)
    if mode == 2:
        m = np.mod(i, 2 * n)
        return np.where(m >= n, 2 * n - 1 - m, m)
    return np.clip(i, 0, n - 1)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sp = sub.add_parser("info")
    sp.add_argument("files", type=Path, nargs="+")
    sp = sub.add_parser("obj")
    sp.add_argument("file", type=Path)
    sp.add_argument("outdir", type=Path)
    sp = sub.add_parser("render")
    sp.add_argument("file", type=Path)
    sp.add_argument("out", type=Path)
    sp.add_argument("--size", type=int, default=512)
    sp.add_argument("--yaw", type=float, default=35.0)
    sp.add_argument("--pitch", type=float, default=20.0)
    sp.add_argument("--flat", action="store_true", help="ignore textures")
    args = ap.parse_args()
    if args.cmd == "info":
        status = 0
        for f in args.files:
            try:
                for m in load_models(f):
                    print(info(m))
            except (ValueError, struct.error, IndexError) as e:
                print(f"{f}: error: {e}")
                status = 1
        return status
    models = load_models(args.file)
    if not models:
        print(f"{args.file}: no 04B4 model found", file=sys.stderr)
        return 1
    if len(models) > 1:
        print(f"note: {len(models)} models in {args.file}, using {models[0].name}", file=sys.stderr)
    if args.cmd == "obj":
        print(export_obj(models[0], args.outdir))
    else:
        n = render(models[0], args.out, args.size, args.yaw, args.pitch, not args.flat)
        print(f"{args.out}: {n} triangles")
    return 0


if __name__ == "__main__":
    import signal
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(main())
