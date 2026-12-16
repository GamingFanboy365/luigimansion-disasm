#!/usr/bin/env python3
"""JSystem J3D model (.bmd, magic J3D2bmd2 / J3D2bmd3) reader, OBJ exporter and software renderer.

File layout (big-endian): a 0x20-byte header ("J3D2" + "bmd2"/"bmd3", u32 file size, u32 chunk count,
"SVR3" + 0xFF padding) followed by chunks, each "TAG " + u32 size (size includes the 8-byte chunk header).
Offsets stored inside a chunk are relative to the start of that chunk. See docs/format_j3d.md for the
chunk tables and which fields were confirmed against the game's own loader in main.dol.

Paths may name a plain file or an archive member, ``ARCHIVE.szp:member/path.bmd`` (Yay0 + RARC).

Animations (.bck/.btk/.bpk/.brk, parsed by j3d_anim.py, see docs/format_j3d_anim.md) can be applied to `render`
and `obj` with one or more ``--anim FILE`` and ``--frame N``: .bck poses the joints, .btk sets texture-matrix SRT,
.bpk material colour 0, .brk TEV colour/konst registers.

Usage:
  j3d.py info FILE
  j3d.py obj FILE OUTDIR [--anim ANIM ...] [--frame N] [--wrap]
  j3d.py render FILE OUT.png [--size WxH] [--view auto|sky|orbit] [--yaw DEG] [--pitch DEG] [--flat]
                [--anim ANIM ...] [--frame N] [--wrap]
  j3d.py textures FILE OUTDIR
  j3d.py anim-info ANIM [--frame N] [--model FILE]
"""

import argparse
import dataclasses
import math
import struct
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bti  # noqa: E402
import gxtexture  # noqa: E402
import j3d_anim  # noqa: E402

# GX vertex attributes (GXAttr)
ATTR_NAMES = {0: "PNMTXIDX", 1: "TEX0MTXIDX", 2: "TEX1MTXIDX", 3: "TEX2MTXIDX", 4: "TEX3MTXIDX",
              5: "TEX4MTXIDX", 6: "TEX5MTXIDX", 7: "TEX6MTXIDX", 8: "TEX7MTXIDX", 9: "POS", 10: "NRM",
              11: "CLR0", 12: "CLR1", 13: "TEX0", 14: "TEX1", 15: "TEX2", 16: "TEX3", 17: "TEX4",
              18: "TEX5", 19: "TEX6", 20: "TEX7", 25: "NBT"}
# VTX1 array slot (after the format-list offset) -> attribute
VTX_SLOTS = [9, 10, 25, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
COMP_TYPES = {0: ("B", 1), 1: ("b", 1), 2: ("H", 2), 3: ("h", 2), 4: ("f", 4)}
COLOR_SIZES = {0: 2, 1: 3, 2: 4, 3: 2, 4: 3, 5: 4}  # RGB565 RGB8 RGBX8 RGBA4 RGBA6 RGBA8
PRIM_NAMES = {0x80: "quads", 0x90: "triangles", 0x98: "tristrip", 0xA0: "trifan",
              0xA8: "lines", 0xB0: "linestrip", 0xB8: "points"}
SHAPE_MTX = {0: "normal", 1: "billboard", 2: "y-billboard", 3: "multi"}
TEX_KIND = ("mtx", "tex", "nbt")


def _u16(d, o):
    return struct.unpack_from(">H", d, o)[0]


def _u32(d, o):
    return struct.unpack_from(">I", d, o)[0]


def read_string_table(d: bytes, off: int) -> List[str]:
    """JSystem name table: u16 count, u16 pad, count x (u16 hash, u16 offset from table start), strings."""
    n = _u16(d, off)
    out = []
    for i in range(n):
        so = off + _u16(d, off + 6 + 4 * i)
        end = d.index(b"\0", so)
        out.append(d[so:end].decode("shift_jis", "replace"))
    return out


# --------------------------------------------------------------------------------------------- parsing

@dataclass
class VtxFormat:
    attr: int
    comp_count: int
    comp_type: int
    frac: int


@dataclass
class Joint:
    name: str
    mtx_type: int
    scale_comp: int
    scale: Tuple[float, float, float]
    rot: Tuple[int, int, int]
    trans: Tuple[float, float, float]
    radius: float
    bbox: Tuple[float, ...]


@dataclass
class Primitive:
    kind: int
    verts: List[Dict[int, int]]   # attr -> index (or matrix index value for *MTXIDX)


@dataclass
class MatrixGroup:
    use_mtx: int                  # DRW1 index used by non-multi shapes
    table: List[int]              # DRW1 indices (0xFFFF = keep the previous group's entry)
    prims: List[Primitive] = field(default_factory=list)


@dataclass
class Shape:
    mtx_type: int
    attrs: List[Tuple[int, int]]  # (attr, GXAttrType: 1 direct, 2 index8, 3 index16)
    radius: float
    bbox: Tuple[float, ...]
    groups: List[MatrixGroup] = field(default_factory=list)


@dataclass
class Material:
    name: str
    flag: int
    cull: int
    mat_colors: List[Tuple[int, int, int, int]]
    amb_colors: List[Tuple[int, int, int, int]]
    chans: List[Optional[Tuple[int, ...]]]       # COLOR0, ALPHA0, COLOR1, ALPHA1 channel controls
    num_chans: int
    texgens: List[Tuple[int, int, int]]          # (type, src, mtx)
    tex_mtx: List[Optional[dict]]
    tex_no: List[int]                            # TEX1 index per texture map slot (0xFFFF = none)
    tev_orders: List[Tuple[int, int, int]]       # (texcoord, texmap, channel)
    tev_stages: List[Tuple[int, ...]]
    tev_colors: List[Tuple[int, int, int, int]]  # C0, C1, C2, PREV initial values (signed 10-bit range)
    k_colors: List[Tuple[int, int, int, int]]
    k_color_sel: List[int]
    k_alpha_sel: List[int]
    swap_modes: List[Tuple[int, int]]
    swap_tables: List[Tuple[int, int, int, int]]
    alpha_comp: Tuple[int, int, int, int, int]
    blend: Tuple[int, int, int, int]
    zmode: Tuple[int, int, int]


@dataclass
class Texture:
    name: str
    header: "bti.BtiHeader"
    base: int


class J3DError(Exception):
    pass


class J3DModel:
    def __init__(self, data: bytes):
        self.data = d = data
        if d[:4] != b"J3D2" or d[4:8] not in (b"bmd2", b"bmd3"):
            raise J3DError(f"bad magic {d[:8]!r}")
        self.version = d[4:8].decode()
        self.file_size, self.chunk_count = struct.unpack_from(">II", d, 8)
        self.chunks: Dict[str, Tuple[int, int]] = {}
        o = 0x20
        for _ in range(self.chunk_count):
            tag = d[o:o + 4].decode("ascii")
            size = _u32(d, o + 4)
            self.chunks[tag] = (o, size)
            o += size
        for tag, fn in (("INF1", self._inf1), ("VTX1", self._vtx1), ("EVP1", self._evp1), ("DRW1", self._drw1),
                        ("JNT1", self._jnt1), ("TEX1", self._tex1), ("SHP1", self._shp1)):
            if tag in self.chunks:
                fn(*self.chunks[tag])
        if "MAT3" in self.chunks:
            self._mat(*self.chunks["MAT3"], v2=False)
        elif "MAT2" in self.chunks:
            self._mat(*self.chunks["MAT2"], v2=True)
        else:
            self.materials = []
        self._walk_hierarchy()

    # INF1 --------------------------------------------------------------------------------------
    def _inf1(self, o, size):
        d = self.data
        self.inf_flags = _u16(d, o + 8)
        self.packet_count, self.vertex_count, hoff = struct.unpack_from(">III", d, o + 0xC)
        self.hierarchy = []
        p = o + hoff
        while p + 4 <= o + size:
            t, i = struct.unpack_from(">HH", d, p)
            p += 4
            if t == 0:
                break
            self.hierarchy.append((t, i))

    # VTX1 --------------------------------------------------------------------------------------
    def _vtx1(self, o, size):
        d = self.data
        fo = o + _u32(d, o + 8)
        self.vtx_formats: Dict[int, VtxFormat] = {}
        while True:
            a, cc, ct, fr = struct.unpack_from(">IIIB", d, fo)
            fo += 16
            if a == 0xFF:
                break
            self.vtx_formats[a] = VtxFormat(a, cc, ct, fr)
        offs = list(struct.unpack_from(">13I", d, o + 0xC))
        self.arrays: Dict[int, np.ndarray] = {}
        for slot, off in enumerate(offs):
            if not off:
                continue
            attr = VTX_SLOTS[slot]
            nxt = min([x for x in offs if x > off] + [size])
            fmt = self.vtx_formats.get(attr)
            if fmt is None and attr == 25 and 10 in self.vtx_formats:
                f = self.vtx_formats[10]   # the NBT array has no format entry of its own: NRM's type is used
                fmt = VtxFormat(25, 1, f.comp_type, f.frac)
            if fmt is None:
                continue
            self.arrays[attr] = self._decode_array(attr, fmt, d[o + off:o + nxt])

    @staticmethod
    def comp_count(attr: int, cc: int) -> int:
        if attr == 9:
            return 2 if cc == 0 else 3
        if attr == 10:
            return 3 if cc == 0 else 9
        if attr == 25:
            return 9
        if 13 <= attr <= 20:
            return 1 if cc == 0 else 2
        return 3 if cc == 0 else 4

    def _decode_array(self, attr: int, fmt: VtxFormat, raw: bytes) -> np.ndarray:
        if attr in (11, 12):
            return self._decode_colors(fmt.comp_type, raw)
        n = self.comp_count(attr, fmt.comp_count)
        code, sz = COMP_TYPES[fmt.comp_type]
        count = len(raw) // (sz * n)
        arr = np.array(struct.unpack_from(f">{count * n}{code}", raw), dtype=np.float64).reshape(count, n)
        if fmt.comp_type != 4:
            arr /= float(1 << fmt.frac)
        return arr

    @staticmethod
    def _decode_colors(ct: int, raw: bytes) -> np.ndarray:
        sz = COLOR_SIZES[ct]
        n = len(raw) // sz
        out = np.zeros((n, 4))
        for i in range(n):
            b = raw[i * sz:(i + 1) * sz]
            if ct == 0:
                v = _u16(b, 0)
                c = ((v >> 11) * 255 // 31, ((v >> 5) & 63) * 255 // 63, (v & 31) * 255 // 31, 255)
            elif ct == 1:
                c = (b[0], b[1], b[2], 255)
            elif ct == 2:
                c = (b[0], b[1], b[2], 255)
            elif ct == 3:
                v = _u16(b, 0)
                c = tuple(((v >> s) & 15) * 17 for s in (12, 8, 4, 0))
            elif ct == 4:
                v = (b[0] << 16) | (b[1] << 8) | b[2]
                c = tuple(((v >> s) & 63) * 255 // 63 for s in (18, 12, 6, 0))
            else:
                c = tuple(b)
            out[i] = c
        return out / 255.0

    def _attr_size(self, attr: int, atype: int) -> int:
        if atype == 2:
            return 1
        if atype == 3:
            return 2
        if attr <= 8:
            return 1
        fmt = self.vtx_formats[attr]
        if attr in (11, 12):
            return COLOR_SIZES[fmt.comp_type]
        return self.comp_count(attr, fmt.comp_count) * COMP_TYPES[fmt.comp_type][1]

    # EVP1 / DRW1 -------------------------------------------------------------------------------
    def _evp1(self, o, size):
        d = self.data
        n = _u16(d, o + 8)
        co, io, wo, mo = struct.unpack_from(">IIII", d, o + 0xC)
        self.envelopes: List[List[Tuple[int, float]]] = []
        ip = o + io
        wp = o + wo
        for k in range(n):
            m = d[o + co + k]
            env = []
            for _ in range(m):
                env.append((_u16(d, ip), struct.unpack_from(">f", d, wp)[0]))
                ip += 2
                wp += 4
            self.envelopes.append(env)
        nj = 1 + max([j for e in self.envelopes for j, _ in e], default=-1)
        self.inv_bind = []
        for j in range(nj):
            m = np.eye(4)
            m[:3, :] = np.array(struct.unpack_from(">12f", d, o + mo + 48 * j)).reshape(3, 4)
            self.inv_bind.append(m)

    def _drw1(self, o, size):
        d = self.data
        n = _u16(d, o + 8)
        fo, io = struct.unpack_from(">II", d, o + 0xC)
        self.drw = [(d[o + fo + i], _u16(d, o + io + 2 * i)) for i in range(n)]

    # JNT1 --------------------------------------------------------------------------------------
    def _jnt1(self, o, size):
        d = self.data
        n = _u16(d, o + 8)
        eo, ro, no = struct.unpack_from(">III", d, o + 0xC)
        names = read_string_table(d, o + no) if no else [f"joint{i}" for i in range(n)]
        self.joints = []
        for i in range(n):
            e = o + eo + 0x40 * _u16(d, o + ro + 2 * i)
            mt, sc = _u16(d, e), d[e + 2]
            s = struct.unpack_from(">3f", d, e + 4)
            r = struct.unpack_from(">3h", d, e + 0x10)
            t = struct.unpack_from(">3f", d, e + 0x18)
            rad = struct.unpack_from(">f", d, e + 0x24)[0]
            bb = struct.unpack_from(">6f", d, e + 0x28)
            self.joints.append(Joint(names[i] if i < len(names) else f"joint{i}", mt, sc, s, r, t, rad, bb))

    # SHP1 --------------------------------------------------------------------------------------
    def _shp1(self, o, size):
        d = self.data
        n = _u16(d, o + 8)
        (so, ro, no, ao, mto, dlo, mio, dio) = struct.unpack_from(">8I", d, o + 0xC)
        self.shape_names = read_string_table(d, o + no) if no else []
        self.shapes: List[Shape] = []
        self.dl_errors = 0
        for i in range(n):
            e = o + so + 0x28 * _u16(d, o + ro + 2 * i)
            mtype = d[e]
            ngroups, attr_off, first_mi, first_di = struct.unpack_from(">HHHH", d, e + 2)
            rad = struct.unpack_from(">f", d, e + 0xC)[0]
            bb = struct.unpack_from(">6f", d, e + 0x10)
            attrs = []
            p = o + ao + attr_off
            while True:
                a, t = struct.unpack_from(">II", d, p)
                p += 8
                if a == 0xFF:
                    break
                attrs.append((a, t))
            shp = Shape(mtype, attrs, rad, bb)
            for g in range(ngroups):
                use, cnt, first = struct.unpack_from(">HHI", d, o + mio + 8 * (first_mi + g))
                table = [_u16(d, o + mto + 2 * (first + k)) for k in range(cnt)]
                dsize, doff = struct.unpack_from(">II", d, o + dio + 8 * (first_di + g))
                grp = MatrixGroup(use, table)
                grp.prims = self._parse_dl(d[o + dlo + doff:o + dlo + doff + dsize], attrs)
                shp.groups.append(grp)
            self.shapes.append(shp)

    def _parse_dl(self, dl: bytes, attrs) -> List[Primitive]:
        prims = []
        p = 0
        sizes = [self._attr_size(a, t) for a, t in attrs]
        while p < len(dl):
            op = dl[p]
            p += 1
            if op == 0:
                continue
            kind = op & 0xF8
            if kind not in PRIM_NAMES:
                self.dl_errors += 1
                break
            cnt = _u16(dl, p)
            p += 2
            verts = []
            for _ in range(cnt):
                v = {}
                for (a, t), sz in zip(attrs, sizes):
                    if t == 1 and a > 8:
                        v[a] = -(p + 1)  # direct data is not used by this game's models; keep position only
                    elif sz == 1:
                        v[a] = dl[p]
                    else:
                        v[a] = _u16(dl, p)
                    p += sz
                verts.append(v)
            prims.append(Primitive(kind, verts))
        return prims

    # MAT2 / MAT3 -------------------------------------------------------------------------------
    def _mat(self, o, size, v2: bool):
        d = self.data
        n = _u16(d, o + 8)
        offs = list(struct.unpack_from(f">{27 if v2 else 30}I", d, o + 0xC))
        if v2:   # MAT2 has no indirect, ambient colour or light tables; re-index to the MAT3 layout
            offs = offs[:3] + [0] + offs[3:7] + [0, 0] + offs[7:]
        (init, remap, names, _ind, cull, matc, nchan, chan, ambc, _light, ntg, tg, _ptg, tm, _ptm, texno,
         tevord, tevc, kc, ntev, tevs, swm, swt, _fog, alc, blend, zm, _zcl, _dith, _nbt) = offs[:30]
        esize = 0x138 if v2 else 0x14C
        names_l = read_string_table(d, o + names) if names else []

        def tbl(off, idx, sz, fmt):
            if idx == 0xFFFF or idx == 0xFF or not off:
                return None
            return struct.unpack_from(fmt, d, o + off + sz * idx)

        def u16s(e, cnt):
            return list(struct.unpack_from(f">{cnt}H", d, e))

        self.materials = []
        for i in range(n):
            e = o + init + esize * _u16(d, o + remap + 2 * i)
            flag, cull_i, nch_i, ntg_i, ntev_i = d[e:e + 5]
            zm_i = d[e + 6]
            p = e + 8
            mc = u16s(p, 2)
            p += 4
            cc = u16s(p, 4)
            p += 8
            ac = [0xFFFF, 0xFFFF]
            if not v2:
                ac = u16s(p, 2)
                p += 4 + 16                      # ambient colours, lights[8]
            tc = u16s(p, 8)
            p += 16 + 16                         # texcoord gens, post texcoord gens
            tmx = u16s(p, 10)
            p += 20 + 40                         # tex matrices, post tex matrices
            tn = u16s(p, 8)
            p += 16
            kci = u16s(p, 4)
            p += 8
            ksel = list(d[p:p + 16])
            asel = list(d[p + 16:p + 32])
            p += 32
            tord = u16s(p, 16)
            p += 32
            tci = u16s(p, 4)
            p += 8
            tst = u16s(p, 16)
            p += 32
            swmi = u16s(p, 16)
            p += 32
            swti = u16s(p, 4)
            p += 8 + 24                          # swap tables, 12 unknown u16
            _fog_i, alc_i, bl_i, _nbt_i = u16s(p, 4)

            ntev_v = tbl(ntev, ntev_i, 1, ">B")
            nst = ntev_v[0] if ntev_v else 1
            ntg_v = tbl(ntg, ntg_i, 1, ">B")
            nch_v = tbl(nchan, nch_i, 1, ">B")
            cull_v = tbl(cull, cull_i, 4, ">I")
            texno_l = []
            for k in range(8):
                t = tbl(texno, tn[k], 2, ">H")
                texno_l.append(t[0] if t else 0xFFFF)
            tms = []
            for k in range(10):
                t = tbl(tm, tmx[k], 0x64, ">BBxx3f2fhxx2f16f")
                tms.append(None if t is None else {"proj": t[0], "info": t[1], "center": t[2:5],
                                                   "scale": t[5:7], "rot": t[7], "trans": t[8:10],
                                                   "effect": t[10:26]})
            self.materials.append(Material(
                name=names_l[i] if i < len(names_l) else f"mat{i}",
                flag=flag,
                cull=cull_v[0] if cull_v else 2,
                mat_colors=[tbl(matc, x, 4, ">4B") or (255, 255, 255, 255) for x in mc],
                amb_colors=[tbl(ambc, x, 4, ">4B") or (50, 50, 50, 50) for x in ac],
                chans=[tbl(chan, x, 8, ">6B") for x in cc],
                num_chans=nch_v[0] if nch_v else 0,
                texgens=[tbl(tg, x, 4, ">3B") for x in tc][:ntg_v[0] if ntg_v else 0],
                tex_mtx=tms,
                tex_no=texno_l,
                tev_orders=[tbl(tevord, x, 4, ">3B") or (0xFF, 0xFF, 0xFF) for x in tord][:nst],
                tev_stages=[tbl(tevs, x, 0x14, ">20B") for x in tst][:nst],
                tev_colors=[tbl(tevc, x, 8, ">4h") or (0, 0, 0, 0) for x in tci],
                k_colors=[tbl(kc, x, 4, ">4B") or (255, 255, 255, 255) for x in kci],
                k_color_sel=ksel[:nst],
                k_alpha_sel=asel[:nst],
                swap_modes=[tbl(swm, x, 4, ">2B") or (0, 0) for x in swmi][:nst],
                swap_tables=[tbl(swt, x, 4, ">4B") or (0, 1, 2, 3) for x in swti],
                alpha_comp=tbl(alc, alc_i, 8, ">5B") or (7, 0, 0, 7, 0),
                blend=tbl(blend, bl_i, 4, ">4B") or (0, 1, 0, 0),
                zmode=tbl(zm, zm_i, 4, ">3B") or (1, 3, 1),
            ))

    # TEX1 --------------------------------------------------------------------------------------
    def _tex1(self, o, size):
        d = self.data
        n = _u16(d, o + 8)
        ho, no = struct.unpack_from(">II", d, o + 0xC)
        names = read_string_table(d, o + no) if no else []
        self.textures = []
        for i in range(n):
            base = o + ho + 0x20 * i
            self.textures.append(Texture(names[i] if i < len(names) else f"tex{i}",
                                         bti.BtiHeader.parse(d, base), base))
        self._tex_cache: Dict[int, np.ndarray] = {}

    def texture_rgba(self, i: int) -> np.ndarray:
        if i not in self._tex_cache:
            t = self.textures[i]
            _, rgba, w, h = bti.decode(self.data, t.base)
            self._tex_cache[i] = np.frombuffer(rgba, dtype=np.uint8).reshape(h, w, 4)
        return self._tex_cache[i]

    # hierarchy / skeleton ----------------------------------------------------------------------
    def _walk_hierarchy(self):
        """Resolve the INF1 scene graph: joint parents, and the material/joint each shape is drawn with."""
        self.joint_parent = [-1] * len(getattr(self, "joints", []))
        self.draw_list: List[Tuple[int, int]] = []    # (shape, material) in INF1 order
        stack: List[Tuple[int, int]] = []
        last = None
        for t, i in self.hierarchy:
            if t == 1:
                stack.append(last)
                continue
            if t == 2:
                stack.pop()
                continue
            if t == 0x10:
                pj = next((n for k, n in reversed(stack) if k == 0x10), -1)
                if i < len(self.joint_parent):
                    self.joint_parent[i] = pj
            elif t == 0x12:
                mat = next((n for k, n in reversed(stack) if k == 0x11), 0)
                self.draw_list.append((i, mat))
            last = (t, i)
        self.compute_joint_world()

    def compute_joint_world(self, joints: Optional[List[Joint]] = None):
        """World matrix per joint from the bind pose, or from `joints` (same order) for an animated pose."""
        self.joint_world = []
        for j, jt in enumerate(joints if joints is not None else getattr(self, "joints", [])):
            m = joint_local(jt)
            p = self.joint_parent[j]
            self.joint_world.append(self.joint_world[p] @ m if 0 <= p < j else m)

    # animation ---------------------------------------------------------------------------------
    def material_index(self, name: str) -> Optional[int]:
        """First material with this name: the game binds animations by name (fn_801C97AC, fn_801C9080)."""
        return next((i for i, mt in enumerate(self.materials) if mt.name == name), None)

    def apply_anim(self, a: "j3d_anim.J3DAnim", frame: float) -> List[str]:
        """Apply one animation at `frame`, changing this model in place. Returns warnings (unbound entries)."""
        warn = []
        if a.kind == "ANK1":
            if len(a.joints) != len(self.joints):
                warn.append(f"bck has {len(a.joints)} joints, model {len(self.joints)}")
            posed = list(self.joints)
            for j in range(min(len(a.joints), len(posed))):
                s, r, t = a.joint_transform(j, frame)
                posed[j] = dataclasses.replace(posed[j], scale=s, rot=r, trans=t)
            self.compute_joint_world(posed)
            return warn
        for e_i, e in enumerate(a.texmtx):
            mi = self.material_index(e.material)
            if mi is None or e.mtx_id >= 10:
                warn.append(f"btk entry {e_i}: no material {e.material!r} / slot {e.mtx_id}")
                continue
            mat = self.materials[mi]
            tm = dict(mat.tex_mtx[e.mtx_id] or {"proj": 0, "info": 0, "effect": (0.0,) * 16})
            su, sv, rot, tu, tv = a.tex_srt(e_i, frame)
            tm.update(center=e.center, scale=(su, sv), rot=rot, trans=(tu, tv))   # fn_801C6E54 sets the centre
            mat.tex_mtx = list(mat.tex_mtx)
            mat.tex_mtx[e.mtx_id] = tm
        if a.post_texmtx:
            warn.append("post texture-matrix tracks are not used by the renderer")
        for which in ("colors", "tev_regs", "tev_konst"):
            for e_i, e in enumerate(getattr(a, which)):
                mi = self.material_index(e.material)
                if mi is None:
                    warn.append(f"{which} entry {e_i}: no material {e.material!r}")
                    continue
                mat = self.materials[mi]
                rgba = a.color(e_i, frame, which)
                if which == "colors":     # PAK1 drives material colour 0 only (fn_801C6DB0)
                    mat.mat_colors = [rgba] + list(mat.mat_colors[1:])
                elif which == "tev_regs":
                    mat.tev_colors = list(mat.tev_colors)
                    mat.tev_colors[e.reg & 3] = rgba
                else:
                    mat.k_colors = list(mat.k_colors)
                    mat.k_colors[e.reg & 3] = rgba
        return warn

    def drw_matrix(self, idx: int) -> np.ndarray:
        weighted, k = self.drw[idx]
        if not weighted:
            return self.joint_world[k]
        m = np.zeros((4, 4))
        for j, w in self.envelopes[k]:
            m += w * (self.joint_world[j] @ self.inv_bind[j])
        m[3] = (0, 0, 0, 1)
        return m

    # geometry ----------------------------------------------------------------------------------
    def shape_triangles(self, si: int, ccw: bool = True) -> dict:
        """Triangles of one shape in model space: dict of per-corner arrays (T, 3, k)."""
        shp = self.shapes[si]
        pos = self.arrays.get(9)
        corners = {"pos": [], "nrm": [], "clr0": [], "clr1": []}
        for k in range(8):
            corners[f"tex{k}"] = []
        slots = [0xFFFF] * 10
        for grp in shp.groups:
            for k, v in enumerate(grp.table):
                if v != 0xFFFF:
                    slots[k] = v
            mcache: Dict[int, np.ndarray] = {}

            def mtx(v):
                if shp.mtx_type == 3 and 0 in v:
                    drw = slots[v[0] // 3]
                elif shp.mtx_type == 3:
                    drw = slots[0]
                else:
                    drw = grp.use_mtx if grp.use_mtx != 0xFFFF else slots[0]
                if drw not in mcache:
                    mcache[drw] = self.drw_matrix(drw) if drw != 0xFFFF and drw < len(self.drw) else np.eye(4)
                return mcache[drw]

            for prim in grp.prims:
                vs = prim.verts
                tris = triangulate(prim.kind, len(vs), ccw)
                for tri in tris:
                    for key in corners:
                        corners[key].append([])
                    for vi in tri:
                        v = vs[vi]
                        m = mtx(v)
                        p = pos[v[9]] if v.get(9, -1) >= 0 else np.zeros(3)
                        if len(p) == 2:
                            p = np.array([p[0], p[1], 0.0])
                        corners["pos"][-1].append(m[:3, :3] @ p + m[:3, 3])
                        na = 10 if 10 in v else 25    # NBT entries are normal, binormal, tangent
                        if v.get(na, -1) >= 0 and na in self.arrays:
                            nv = m[:3, :3] @ self.arrays[na][v[na]][:3]
                            ln = np.linalg.norm(nv)
                            corners["nrm"][-1].append(nv / ln if ln else nv)
                        for a, key in ((11, "clr0"), (12, "clr1")):
                            if a in v and a in self.arrays:
                                corners[key][-1].append(self.arrays[a][v[a]])
                        for k in range(8):
                            a = 13 + k
                            if a in v and a in self.arrays:
                                uv = self.arrays[a][v[a]]
                                corners[f"tex{k}"][-1].append(uv if len(uv) == 2 else np.array([uv[0], 0.0]))
        out = {}
        for key, lst in corners.items():
            if lst and all(len(c) == 3 for c in lst):
                out[key] = np.array(lst, dtype=np.float64)
        return out

    def bounds(self) -> Tuple[np.ndarray, np.ndarray]:
        pts = [self.shape_triangles(s)["pos"].reshape(-1, 3) for s, _ in self.draw_list
               if "pos" in self.shape_triangles(s)]
        allp = np.concatenate(pts) if pts else np.zeros((1, 3))
        return allp.min(0), allp.max(0)


def triangulate(kind: int, n: int, ccw: bool) -> List[Tuple[int, int, int]]:
    """GX primitive -> triangle index triples. GX front faces are clockwise; ccw=True flips them."""
    tris = []
    if kind == 0x90:
        tris = [(i, i + 1, i + 2) for i in range(0, n - 2, 3)]
    elif kind == 0x98:
        tris = [(i, i + 1, i + 2) if i % 2 == 0 else (i + 1, i, i + 2) for i in range(n - 2)]
    elif kind == 0xA0:
        tris = [(0, i, i + 1) for i in range(1, n - 1)]
    elif kind == 0x80:
        for i in range(0, n - 3, 4):
            tris += [(i, i + 1, i + 2), (i + 2, i + 3, i)]
    if ccw:
        tris = [(a, c, b) for a, b, c in tris]
    return tris


def rot_xyz(rx: float, ry: float, rz: float) -> np.ndarray:
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    mx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    my = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    mz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return mz @ my @ mx


def joint_local(j: Joint) -> np.ndarray:
    """Joint bind matrix: T * Rz * Ry * Rx * S (angles are s16, 0x8000 = 180 degrees)."""
    a = [r * math.pi / 32768.0 for r in j.rot]
    m = np.eye(4)
    m[:3, :3] = rot_xyz(*a) @ np.diag(j.scale)
    m[:3, 3] = j.trans
    return m


def load_bytes(spec: str) -> bytes:
    """Read FILE or ARCHIVE:member (archive may be Yay0-compressed RARC)."""
    p = Path(spec)
    if p.exists():
        return p.read_bytes()
    if ":" in spec:
        arc, member = spec.split(":", 1)
        import rarc
        import yay0
        data = Path(arc).read_bytes()
        if yay0.is_yay0(data):
            data = yay0.decompress(data)
        r = rarc.Rarc(data)
        for path, e in r.walk():
            if path.lower() == member.lower() or path.lower().endswith("/" + member.lower()):
                return r.read(e)
        raise FileNotFoundError(f"{member} not in {arc}")
    raise FileNotFoundError(spec)


# --------------------------------------------------------------------------------------------- info

def info(m: J3DModel) -> None:
    print(f"version {m.version}  size {m.file_size:#x}  chunks " +
          " ".join(f"{t}@{o:#x}+{s:#x}" for t, (o, s) in m.chunks.items()))
    print(f"INF1 flags={m.inf_flags:#x} (mtx calc {m.inf_flags & 0xF}) packets={m.packet_count} "
          f"vertices={m.vertex_count}")
    print("VTX1 " + ", ".join(f"{ATTR_NAMES.get(a, a)}[{len(m.arrays.get(a, []))}] cnt={f.comp_count} "
                              f"type={f.comp_type} frac={f.frac}" for a, f in m.vtx_formats.items()))
    print(f"EVP1 envelopes={len(m.envelopes)}  DRW1 entries={len(m.drw)} "
          f"(weighted {sum(w for w, _ in m.drw)})")
    print(f"JNT1 {len(m.joints)} joints")
    for i, j in enumerate(m.joints):
        print(f"  [{i}] {j.name} parent={m.joint_parent[i]} type={j.mtx_type} S={j.scale} R={j.rot} T={j.trans}")
    print(f"SHP1 {len(m.shapes)} shapes")
    for i, s in enumerate(m.shapes):
        ntri = sum(len(triangulate(p.kind, len(p.verts), False)) for g in s.groups for p in g.prims)
        attrs = " ".join(f"{ATTR_NAMES.get(a, a)}:{'-DIi'[t]}" for a, t in s.attrs)
        print(f"  [{i}] {SHAPE_MTX.get(s.mtx_type, s.mtx_type)} groups={len(s.groups)} tris={ntri} attrs={attrs}")
    print(f"MAT {len(m.materials)} materials")
    for i, mt in enumerate(m.materials):
        tex = [m.textures[t].name if t < len(m.textures) else t for t in mt.tex_no if t != 0xFFFF]
        print(f"  [{i}] {mt.name} flag={mt.flag} cull={mt.cull} stages={len(mt.tev_stages)} "
              f"texgens={mt.texgens} blend={mt.blend} alpha={mt.alpha_comp} z={mt.zmode} tex={tex}")
    print(f"TEX1 {len(m.textures)} textures")
    for i, t in enumerate(m.textures):
        h = t.header
        print(f"  [{i}] {t.name} {gxtexture.FORMAT_NAMES.get(h.format, h.format)} {h.width}x{h.height} "
              f"mips={h.image_count} wrap={h.wrap_s},{h.wrap_t}")
    print("draw order (shape, material): " + " ".join(f"{s}:{mt}" for s, mt in m.draw_list))


# --------------------------------------------------------------------------------------------- export

def export_obj(m: J3DModel, outdir: Path, stem: str) -> Tuple[int, int]:
    outdir.mkdir(parents=True, exist_ok=True)
    used_tex = {}
    tex_files = {}
    for i, t in enumerate(m.textures):
        fn = f"{stem}_{i:02d}_{t.name}.png"
        tex_files[i] = fn
    lines = [f"# {stem}: J3D {m.version} exported by tools/formats/j3d.py", f"mtllib {stem}.mtl"]
    vbase = tbase = nbase = 1
    ntri = 0
    for si, mi in m.draw_list:
        tr = m.shape_triangles(si, ccw=True)
        if "pos" not in tr:
            continue
        mat = m.materials[mi] if mi < len(m.materials) else None
        lines.append(f"o shape{si}")
        if mat:
            lines.append(f"usemtl {mat.name}")
        pos = tr["pos"].reshape(-1, 3)
        clr = tr.get("clr0")
        for k, p in enumerate(pos):
            if clr is not None:
                c = clr.reshape(-1, 4)[k]
                lines.append(f"v {p[0]:.5f} {p[1]:.5f} {p[2]:.5f} {c[0]:.4f} {c[1]:.4f} {c[2]:.4f}")
            else:
                lines.append(f"v {p[0]:.5f} {p[1]:.5f} {p[2]:.5f}")
        uvkey = "tex0" if "tex0" in tr else None
        if uvkey:
            for uv in tr[uvkey].reshape(-1, 2):
                lines.append(f"vt {uv[0]:.5f} {1.0 - uv[1]:.5f}")
        hasn = "nrm" in tr
        if hasn:
            for n in tr["nrm"].reshape(-1, 3):
                lines.append(f"vn {n[0]:.5f} {n[1]:.5f} {n[2]:.5f}")
        for t in range(len(tr["pos"])):
            f = []
            for c in range(3):
                k = 3 * t + c
                s = f"{vbase + k}"
                if uvkey and hasn:
                    s += f"/{tbase + k}/{nbase + k}"
                elif uvkey:
                    s += f"/{tbase + k}"
                elif hasn:
                    s += f"//{nbase + k}"
                f.append(s)
            lines.append("f " + " ".join(f))
        n3 = 3 * len(tr["pos"])
        vbase += n3
        tbase += n3 if uvkey else 0
        nbase += n3 if hasn else 0
        ntri += len(tr["pos"])
    (outdir / f"{stem}.obj").write_text("\n".join(lines) + "\n")
    mtl = []
    for mat in m.materials:
        c = mat.mat_colors[0]
        mtl += [f"newmtl {mat.name}", f"Kd {c[0] / 255:.4f} {c[1] / 255:.4f} {c[2] / 255:.4f}"]
        tex = first_texture(mat)
        if tex is not None and tex < len(m.textures):
            mtl.append(f"map_Kd {tex_files[tex]}")
            used_tex[tex] = True
            if m.textures[tex].header.format in (2, 3, 5, 6, 8, 9, 10, 14):
                mtl.append(f"map_d {tex_files[tex]}")
        mtl.append("")
    (outdir / f"{stem}.mtl").write_text("\n".join(mtl))
    for i in range(len(m.textures)):
        rgba = m.texture_rgba(i)
        gxtexture.write_png(outdir / tex_files[i], rgba.tobytes(), rgba.shape[1], rgba.shape[0])
    return ntri, len(m.textures)


def first_texture(mat: Material) -> Optional[int]:
    for tc, tm, ch in mat.tev_orders:
        if tm != 0xFF and tm < 8 and mat.tex_no[tm] != 0xFFFF:
            return mat.tex_no[tm]
    return next((t for t in mat.tex_no if t != 0xFFFF), None)


# --------------------------------------------------------------------------------------------- render

KONST_FRAC = [1.0, 7 / 8, 3 / 4, 5 / 8, 1 / 2, 3 / 8, 1 / 4, 1 / 8]


def look_at(eye, target, up=(0.0, 1.0, 0.0)) -> np.ndarray:
    eye, target, up = (np.asarray(x, dtype=float) for x in (eye, target, up))
    f = target - eye
    f /= np.linalg.norm(f)
    r = np.cross(f, up)
    if np.linalg.norm(r) < 1e-6:
        r = np.cross(f, (0, 0, 1))
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    v = np.eye(4)
    v[0, :3], v[1, :3], v[2, :3] = r, u, -f
    v[:3, 3] = -v[:3, :3] @ eye
    return v


class Renderer:
    """Small numpy rasteriser with a per-pixel approximation of the GX TEV pipeline."""

    def __init__(self, w: int, h: int, bg=(0.18, 0.18, 0.22), flat: bool = False):
        self.w, self.h = w, h
        self.flat = flat     # geometry preview: first texture x channel colour, opaque, no TEV/blending
        self.color = np.zeros((h * w, 4))
        self.color[:, :3] = bg
        self.color[:, 3] = 0.0
        self.depth = np.full(h * w, np.inf)

    def raster(self, cpos: np.ndarray, fov_y: float, near: float):
        """cpos: (T,3,3) camera-space corners. Returns (pixel, depth, tri, w0, w1, w2) fragment arrays."""
        f = 1.0 / math.tan(fov_y / 2)
        aspect = self.w / self.h
        pix, dep, tri, ws = [], [], [], []
        for t in range(len(cpos)):
            poly = clip_near(cpos[t], near)
            if poly is None:
                continue
            pts, bw = poly
            z = -pts[:, 2]
            sx = (pts[:, 0] * f / aspect / z * 0.5 + 0.5) * self.w
            sy = (0.5 - pts[:, 1] * f / z * 0.5) * self.h
            for k in range(1, len(pts) - 1):
                idx = [0, k, k + 1]
                x, y, zz = sx[idx], sy[idx], z[idx]
                area = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
                if abs(area) < 1e-12:
                    continue
                x0, x1 = max(int(math.floor(x.min())), 0), min(int(math.ceil(x.max())), self.w - 1)
                y0, y1 = max(int(math.floor(y.min())), 0), min(int(math.ceil(y.max())), self.h - 1)
                if x0 > x1 or y0 > y1:
                    continue
                gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
                gx, gy = gx.ravel(), gy.ravel()
                l1 = ((gx - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (gy - y[0])) / area
                l2 = ((x[1] - x[0]) * (gy - y[0]) - (gx - x[0]) * (y[1] - y[0])) / area
                l0 = 1 - l1 - l2
                ins = (l0 >= 0) & (l1 >= 0) & (l2 >= 0)
                if not ins.any():
                    continue
                l0, l1, l2, gx, gy = l0[ins], l1[ins], l2[ins], gx[ins], gy[ins]
                q = np.stack([l0 / zz[0], l1 / zz[1], l2 / zz[2]], 1)
                qs = q.sum(1)
                pc = q / qs[:, None]                               # perspective-correct weights
                wt = pc @ bw[idx]                                  # weights over the original 3 corners
                pix.append(gy.astype(int) * self.w + gx.astype(int))
                dep.append(1.0 / qs)
                tri.append(np.full(len(gx), t))
                ws.append(wt)
                # facing, from the projected (y-down) screen winding: area>0 means clockwise on screen
                self._facing.append(np.full(len(gx), area > 0))
        if not pix:
            return None
        return (np.concatenate(pix), np.concatenate(dep), np.concatenate(tri), np.concatenate(ws),
                np.concatenate(self._facing[-len(pix):]))

    def draw_shape(self, m: J3DModel, tr: dict, mat: Optional[Material], view: np.ndarray, fov_y: float,
                   near: float = 0.5):
        self._facing = []
        cpos = tr["pos"] @ view[:3, :3].T + view[:3, 3]
        fr = self.raster(cpos, fov_y, near)
        if fr is None:
            return
        pix, dep, tri, wts, cw = fr
        # GX: clockwise (on screen) is front-facing. Corners were generated with ccw=False.
        cull = mat.cull if mat else 2
        keep = np.ones(len(pix), bool)
        if cull == 1:
            keep = ~cw
        elif cull == 2:
            keep = cw
        elif cull == 3:
            keep[:] = False
        pix, dep, tri, wts = pix[keep], dep[keep], tri[keep], wts[keep]
        if not len(pix):
            return

        def interp(key):
            a = tr[key]
            return np.einsum("fk,fkc->fc", wts, a[tri])

        n = len(pix)
        frag = {"pix": pix, "dep": dep}
        if "nrm" in tr:
            nv = interp("nrm") @ view[:3, :3].T
            nv /= np.maximum(np.linalg.norm(nv, axis=1, keepdims=True), 1e-9)
            frag["nrm"] = nv
        rgba = self.shade(m, tr, mat, interp, frag, n)
        self.output(mat, rgba, pix, dep)

    # lighting channels / texgen / TEV -------------------------------------------------------
    def channel(self, mat: Material, tr, interp, frag, n, which: int) -> np.ndarray:
        """Rasterised colour for channel pair 0 (COLOR0A0) or 1 (COLOR1A1)."""
        out = np.ones((n, 4))
        if mat is None:
            if "clr0" in tr:
                return interp("clr0")
            return out
        vtx = interp(f"clr{which}") if f"clr{which}" in tr else np.ones((n, 4))
        mc = np.array(mat.mat_colors[which]) / 255.0
        ac = np.full(4, 0.3)   # ambient registers are set at run time; the MAT3 ambient table is not used
        for comp, sl in ((0, slice(0, 3)), (1, slice(3, 4))):
            ch = mat.chans[2 * which + comp] if 2 * which + comp < len(mat.chans) else None
            if ch is None:
                out[:, sl] = mc[sl]
                continue
            enable, msrc, litmask, _diff, _attn, asrc = ch
            asrc = 0 if asrc == 0xFF else asrc     # the loader maps 0xFF to 0 (fn_801C1404)
            base = vtx[:, sl] if msrc else np.broadcast_to(mc[sl], (n, sl.stop - sl.start))
            if enable:
                amb = vtx[:, sl] if asrc else np.broadcast_to(ac[sl], (n, sl.stop - sl.start))
                lit = amb.copy()
                if litmask and "nrm" in frag:
                    ldir = np.array([0.3, 0.6, 0.75])
                    ldir /= np.linalg.norm(ldir)
                    lit = lit + np.clip(frag["nrm"] @ ldir, 0, 1)[:, None] * 0.8
                base = base * np.clip(lit, 0, 1)
            out[:, sl] = base
        return out

    def texcoord(self, mat: Material, tr, interp, frag, n, tc: int) -> np.ndarray:
        if tc >= len(mat.texgens) or mat.texgens[tc] is None:
            return interp("tex0") if "tex0" in tr else np.zeros((n, 2))
        _typ, src, mtx = mat.texgens[tc]
        if 4 <= src <= 11 and f"tex{src - 4}" in tr:
            uv = interp(f"tex{src - 4}")
        elif src in (0, 1) and "nrm" in frag:      # position/normal projection: approximate as sphere map
            uv = frag["nrm"][:, :2] * np.array([0.5, -0.5]) + 0.5
            return uv
        elif src in (19, 20):                      # SRTG: colour channel R,G used as a texture coordinate
            uv = self.channel(mat, tr, interp, frag, n, src - 19)[:, :2]
            return uv
        else:
            uv = np.zeros((n, 2))
        if 30 <= mtx < 60 and (mtx - 30) % 3 == 0:
            tm = mat.tex_mtx[(mtx - 30) // 3]
            if tm is not None:
                sx, sy = tm["scale"]
                r = tm["rot"] * math.pi / 32768.0
                cx, cy = tm["center"][0], tm["center"][1]
                u, v = uv[:, 0] - cx, uv[:, 1] - cy
                c, s = math.cos(r), math.sin(r)
                uv = np.stack([sx * (c * u - s * v) + cx + tm["trans"][0],
                               sy * (s * u + c * v) + cy + tm["trans"][1]], 1)
        return uv

    @staticmethod
    def sample(m: J3DModel, texi: int, uv: np.ndarray) -> np.ndarray:
        img = m.texture_rgba(texi).astype(np.float64) / 255.0
        h, w = img.shape[:2]
        hd = m.textures[texi].header
        if hd.format in (0, 1):     # I4/I8 feed their intensity to the TEV alpha input as well
            img = img.copy()
            img[..., 3] = img[..., 0]

        def wrap(c, size, mode):
            if mode == 1:
                return np.mod(c, size)
            if mode == 2:
                c = np.mod(c, 2 * size)
                return np.where(c >= size, 2 * size - 1 - c, c)
            return np.clip(c, 0, size - 1)

        x = wrap(np.floor(uv[:, 0] * w).astype(np.int64), w, hd.wrap_s)
        y = wrap(np.floor(uv[:, 1] * h).astype(np.int64), h, hd.wrap_t)
        return img[y, x]

    def shade(self, m: J3DModel, tr, mat: Optional[Material], interp, frag, n) -> np.ndarray:
        if mat is None or not mat.tev_stages:
            return self.channel(mat, tr, interp, frag, n, 0)
        if self.flat:
            out = self.channel(mat, tr, interp, frag, n, 0)
            for tcid, tmap, _ch in mat.tev_orders:
                if tmap != 0xFF and tmap < 8 and mat.tex_no[tmap] < len(m.textures):
                    uv = self.texcoord(mat, tr, interp, frag, n, tcid if tcid != 0xFF else 0)
                    out = out * self.sample(m, mat.tex_no[tmap], uv)
                    break
            out[:, 3] = 1.0
            return out
        regs = [np.broadcast_to(np.array(mat.tev_colors[k]) / 255.0, (n, 4)).copy() for k in (3, 0, 1, 2)]
        ras = {0: None, 1: None}
        for st, stage in enumerate(mat.tev_stages):
            if stage is None:
                continue
            tcid, tmap, chan = mat.tev_orders[st] if st < len(mat.tev_orders) else (0xFF, 0xFF, 0xFF)
            sw = mat.swap_modes[st] if st < len(mat.swap_modes) else (0, 0)
            rsw = mat.swap_tables[sw[0] & 3]
            tsw = mat.swap_tables[sw[1] & 3]
            if tmap != 0xFF and tmap < 8 and mat.tex_no[tmap] < len(m.textures):
                uv = self.texcoord(mat, tr, interp, frag, n, tcid if tcid != 0xFF else 0)
                tex = self.sample(m, mat.tex_no[tmap], uv)[:, list(tsw)]
            else:
                tex = np.ones((n, 4))
            if chan in (0, 2, 4):
                ras[0] = ras[0] if ras[0] is not None else self.channel(mat, tr, interp, frag, n, 0)
                rc = ras[0][:, list(rsw)]
            elif chan in (1, 3, 5):
                ras[1] = ras[1] if ras[1] is not None else self.channel(mat, tr, interp, frag, n, 1)
                rc = ras[1][:, list(rsw)]
            else:
                rc = np.zeros((n, 4))
            ks = mat.k_color_sel[st] if st < len(mat.k_color_sel) else 0
            ka = mat.k_alpha_sel[st] if st < len(mat.k_alpha_sel) else 0
            konst_c = konst(mat, ks)[:3]
            konst_a = konst(mat, ka)[3] if ka >= 0x10 else KONST_FRAC[ka & 7]   # 0xFF (MAT2) -> 1.0
            prev, c0, c1, c2 = regs
            cin = [prev[:, :3], prev[:, 3:].repeat(3, 1), c0[:, :3], c0[:, 3:].repeat(3, 1), c1[:, :3],
                   c1[:, 3:].repeat(3, 1), c2[:, :3], c2[:, 3:].repeat(3, 1), tex[:, :3],
                   tex[:, 3:].repeat(3, 1), rc[:, :3], rc[:, 3:].repeat(3, 1), np.ones((n, 3)),
                   np.full((n, 3), 0.5), np.broadcast_to(konst_c, (n, 3)), np.zeros((n, 3))]
            ain = [prev[:, 3], c0[:, 3], c1[:, 3], c2[:, 3], tex[:, 3], rc[:, 3], np.full(n, konst_a), np.zeros(n)]
            s = stage
            col = tev_combine([cin[min(s[k], 15)] for k in (1, 2, 3, 4)], s[5], s[6], s[7], s[8])
            alp = tev_combine([ain[min(s[k], 7)] for k in (10, 11, 12, 13)], s[14], s[15], s[16], s[17])
            ro, ao = s[9] & 3, s[18] & 3
            regs[ro][:, :3] = col
            regs[ao][:, 3] = alp
        return np.clip(regs[0], 0, 1)

    def output(self, mat: Optional[Material], rgba: np.ndarray, pix, dep):
        ac = mat.alpha_comp if mat and not self.flat else (7, 0, 0, 7, 0)
        a = rgba[:, 3]
        r0 = alpha_test(a, ac[0], ac[1] / 255.0)
        r1 = alpha_test(a, ac[3], ac[4] / 255.0)
        op = ac[2]
        ok = [r0 & r1, r0 | r1, r0 ^ r1, ~(r0 ^ r1)][op & 3]
        pix, dep, rgba = pix[ok], dep[ok], rgba[ok]
        zen, zfunc, zupd = mat.zmode if mat and not self.flat else (1, 3, 1)
        btype, sf, df, _lop = mat.blend if mat and not self.flat else (0, 1, 0, 0)
        # process back-to-front within the shape, one "layer" per pixel at a time
        order = np.lexsort((-dep, pix))
        pix, dep, rgba = pix[order], dep[order], rgba[order]
        if not len(pix):
            return
        first = np.r_[True, pix[1:] != pix[:-1]]
        grp_start = np.maximum.accumulate(np.where(first, np.arange(len(pix)), 0))
        rank = np.arange(len(pix)) - grp_start
        if btype == 0 and zupd:
            # opaque: only the nearest fragment of each pixel matters
            last = np.r_[pix[1:] != pix[:-1], True]
            pix, dep, rgba, rank = pix[last], dep[last], rgba[last], np.zeros(last.sum(), int)
        for r in range(int(rank.max()) + 1):
            sel = rank == r
            p, d, c = pix[sel], dep[sel], rgba[sel]
            if zen:
                zt = depth_test(d, self.depth[p], zfunc)
                p, d, c = p[zt], d[zt], c[zt]
            if not len(p):
                continue
            dst = self.color[p]
            if btype == 1:
                out = c * blend_factor(sf, c, dst, True) + dst * blend_factor(df, c, dst, False)
            elif btype == 3:
                out = dst - c
            else:
                out = c
            self.color[p] = np.clip(out, 0, 1)
            if zen and zupd:
                self.depth[p] = d

    def image(self) -> np.ndarray:
        return (np.clip(self.color[:, :3], 0, 1) * 255 + 0.5).astype(np.uint8).reshape(self.h, self.w, 3)


def konst(mat: Material, sel: int) -> np.ndarray:
    if sel < 8:
        v = KONST_FRAC[sel]
        return np.array([v, v, v, v])
    if 0x0C <= sel <= 0x0F:
        return np.array(mat.k_colors[sel - 0x0C]) / 255.0
    if 0x10 <= sel < 0x20:
        k = np.array(mat.k_colors[(sel - 0x10) & 3]) / 255.0
        v = k[(sel - 0x10) >> 2]
        return np.array([v, v, v, v])
    return np.ones(4)


def tev_combine(abcd, op, bias, scale, clamp):
    a, b, c, d = abcd
    if op <= 1:
        v = (1 - c) * a + c * b
        v = d + v if op == 0 else d - v
        v = v + [0.0, 0.5, -0.5, 0.0][bias & 3]
        v = v * [1.0, 2.0, 4.0, 0.5][scale & 3]
    else:   # comparison modes: per-channel greater/equal on a vs b selects c
        cmp = (a > b) if op % 2 == 0 else (np.abs(a - b) < 1 / 512)
        v = d + np.where(cmp, c, 0)
    return np.clip(v, 0, 1) if clamp else np.clip(v, -4, 4)


def alpha_test(a, func, ref):
    return [np.zeros_like(a, bool), a < ref, a == ref, a <= ref, a > ref, a != ref, a >= ref,
            np.ones_like(a, bool)][func & 7]


def depth_test(d, zb, func):
    return [np.zeros_like(d, bool), d < zb, d == zb, d <= zb, d > zb, d != zb, d >= zb,
            np.ones_like(d, bool)][func & 7]


def blend_factor(f, src, dst, is_src):
    n = len(src)
    if f == 0:
        return np.zeros((n, 1))
    if f == 1:
        return np.ones((n, 1))
    if f == 2:
        return dst if is_src else src
    if f == 3:
        return 1 - (dst if is_src else src)
    if f == 4:
        return src[:, 3:4]
    if f == 5:
        return 1 - src[:, 3:4]
    if f == 6:
        return dst[:, 3:4]
    return 1 - dst[:, 3:4]


def clip_near(tri: np.ndarray, near: float):
    """Clip a camera-space triangle against z = -near. Returns (points, weights over the 3 corners)."""
    inside = -tri[:, 2] >= near
    if inside.all():
        return tri, np.eye(3)
    if not inside.any():
        return None
    pts, ws = [], []
    eye = np.eye(3)
    for i in range(3):
        j = (i + 1) % 3
        if inside[i]:
            pts.append(tri[i])
            ws.append(eye[i])
        if inside[i] != inside[j]:
            zi, zj = -tri[i, 2], -tri[j, 2]
            t = (near - zi) / (zj - zi)
            pts.append(tri[i] + t * (tri[j] - tri[i]))
            ws.append(eye[i] + t * (eye[j] - eye[i]))
    return np.array(pts), np.array(ws)


def is_sky_name(name: str) -> bool:
    """Skybox models live in vr* archives/directories (vrball, vrbox, vrKoopa, k_vrbx)."""
    import re
    return re.search(r"(^|[/:@_])vr", name.lower()) is not None


def render(m: J3DModel, size=(640, 480), view_mode="auto", yaw=35.0, pitch=25.0, name="",
           flat: bool = False, bounds: Optional[Tuple[np.ndarray, np.ndarray]] = None) -> np.ndarray:
    """`bounds` (lo, hi) fixes the camera framing, e.g. to the bind pose when rendering animation frames."""
    tris = [(m.shape_triangles(s, ccw=False), m.materials[mi] if mi < len(m.materials) else None)
            for s, mi in m.draw_list]
    tris = [(t, mat) for t, mat in tris if "pos" in t and len(t["pos"])]
    if not tris:
        return np.zeros((size[1], size[0], 3), np.uint8)
    if bounds is not None:
        lo, hi = (np.asarray(b, dtype=float) for b in bounds)
    else:
        allp = np.concatenate([t["pos"].reshape(-1, 3) for t, _ in tris])
        lo, hi = allp.min(0), allp.max(0)
    center = (lo + hi) / 2
    radius = max(float(np.linalg.norm(hi - lo)) / 2, 1e-3)
    if view_mode == "auto":
        view_mode = "sky" if is_sky_name(name) else "orbit"
    w, h = size
    order = sorted(range(len(tris)), key=lambda i: 1 if tris[i][1] and tris[i][1].flag >= 4 else 0)
    if view_mode == "sky":
        # Skybox layers mostly have z-compare off, so the draw order decides visibility. The order the game's
        # draw buffers produce is not modelled; paint the largest layers first instead.
        order = sorted(range(len(tris)), key=lambda i: -float(np.ptp(tris[i][0]["pos"].reshape(-1, 3), 0).max()))
        # four 90-degree views from the model centre, stitched left to right
        tiles = []
        eye = np.array([center[0], center[1], center[2]])
        tw = w // 4
        for k in range(4):
            a = math.radians(yaw + 90 * k)
            el = math.radians(pitch)
            d = np.array([math.sin(a) * math.cos(el), math.sin(el), -math.cos(a) * math.cos(el)])
            r = Renderer(tw, h, flat=flat)
            v = look_at(eye, eye + d)
            for i in order:
                r.draw_shape(m, tris[i][0], tris[i][1], v, fov_y=2 * math.atan(math.tan(math.radians(45)) * h / tw),
                             near=radius * 1e-3)
            tiles.append(r.image())
        return np.concatenate(tiles, 1)
    a, el = math.radians(yaw), math.radians(pitch)
    fov = math.radians(40)
    dist = radius / math.sin(fov / 2) * 1.05
    eye = center + dist * np.array([math.sin(a) * math.cos(el), math.sin(el), math.cos(a) * math.cos(el)])
    r = Renderer(w, h, flat=flat)
    v = look_at(eye, center)
    for i in order:
        r.draw_shape(m, tris[i][0], tris[i][1], v, fov_y=fov, near=dist * 0.01)
    return r.image()


def write_rgb_png(path: Path, img: np.ndarray) -> None:
    h, w = img.shape[:2]
    rgba = np.concatenate([img, np.full((h, w, 1), 255, np.uint8)], 2)
    gxtexture.write_png(path, rgba.tobytes(), w, h)


def add_anim_args(sp) -> None:
    sp.add_argument("--anim", action="append", metavar="ANIM",
                    help=".bck/.btk/.bpk/.brk to apply (repeatable; FILE or ARCHIVE:member)")
    sp.add_argument("--frame", type=float, default=0.0, help="animation frame (default 0)")
    sp.add_argument("--wrap", action="store_true",
                    help="treat --frame as a tick count: each animation uses frame mod its own frame count, "
                         "as the game's effect and sky managers step their counters")


def anim_info(args) -> int:
    a = j3d_anim.parse(load_bytes(args.file))
    print(j3d_anim.describe(a, args.frame))
    if args.model:
        m = J3DModel(load_bytes(args.model))
        if a.kind == "ANK1":
            n = min(len(a.joints), len(m.joints))
            print(f"model: {len(m.joints)} joints, animation {len(a.joints)}: "
                  + ", ".join(f"[{j}]={m.joints[j].name}" for j in range(n)))
        names = [e.material for e in a.texmtx + a.post_texmtx + a.colors + a.tev_regs + a.tev_konst]
        for nm in dict.fromkeys(names):
            mi = m.material_index(nm)
            print(f"material {nm!r}: " + (f"model material {mi}" if mi is not None else "NOT IN MODEL"))
        for e in a.texmtx:
            mi = m.material_index(e.material)
            if mi is not None:
                tm = m.materials[mi].tex_mtx[e.mtx_id] if e.mtx_id < 10 else None
                used = any(g and g[2] == 30 + 3 * e.mtx_id for g in m.materials[mi].texgens)
                print(f"  {e.material!r} texmtx slot {e.mtx_id}: "
                      f"{'present' if tm else 'absent'} in MAT3, {'used' if used else 'not used'} by a texgen")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sp = sub.add_parser("info")
    sp.add_argument("file")
    sp = sub.add_parser("obj")
    sp.add_argument("file")
    sp.add_argument("outdir", type=Path)
    add_anim_args(sp)
    sp = sub.add_parser("textures")
    sp.add_argument("file")
    sp.add_argument("outdir", type=Path)
    sp = sub.add_parser("render")
    sp.add_argument("file")
    sp.add_argument("out", type=Path)
    sp.add_argument("--size", default="640x480")
    sp.add_argument("--view", default="auto", choices=("auto", "sky", "orbit"))
    sp.add_argument("--yaw", type=float, default=35.0)
    sp.add_argument("--pitch", type=float, default=None)
    sp.add_argument("--flat", action="store_true",
                    help="ignore TEV/blending (shows effect geometry whose colours/alphas start at 0 until animated)")
    add_anim_args(sp)
    sp = sub.add_parser("anim-info", help="describe a .bck/.btk/.bpk/.brk animation")
    sp.add_argument("file")
    sp.add_argument("--frame", type=float, help="also print the values evaluated at this frame")
    sp.add_argument("--model", help="check which joints/materials of this .bmd the animation binds to")
    args = ap.parse_args()
    if args.cmd == "anim-info":
        return anim_info(args)
    m = J3DModel(load_bytes(args.file))
    stem = Path(args.file.split(":")[-1]).stem
    rest_bounds = None
    if getattr(args, "anim", None):
        rest_bounds = m.bounds()
        for spec in args.anim:
            a = j3d_anim.parse(load_bytes(spec))
            for w in m.apply_anim(a, a.frame_at(args.frame) if args.wrap else args.frame):
                print(f"warning: {spec}: {w}", file=sys.stderr)
    if args.cmd == "info":
        info(m)
    elif args.cmd == "obj":
        ntri, ntex = export_obj(m, args.outdir, stem)
        print(f"wrote {args.outdir / (stem + '.obj')}: {ntri} triangles, {ntex} textures")
    elif args.cmd == "textures":
        args.outdir.mkdir(parents=True, exist_ok=True)
        for i, t in enumerate(m.textures):
            rgba = m.texture_rgba(i)
            gxtexture.write_png(args.outdir / f"{i:02d}_{t.name}.png", rgba.tobytes(), rgba.shape[1], rgba.shape[0])
        print(f"wrote {len(m.textures)} textures to {args.outdir}")
    else:
        w, h = (int(x) for x in args.size.lower().split("x"))
        mode = args.view
        pitch = args.pitch
        if pitch is None:
            pitch = 25.0 if mode == "orbit" or (mode == "auto" and not is_sky_name(args.file)) else 5.0
        img = render(m, (w, h), mode, args.yaw, pitch, args.file, args.flat, bounds=rest_bounds)
        write_rgb_png(args.out, img)
        print(f"wrote {args.out} ({img.shape[1]}x{img.shape[0]})")
    return 0


if __name__ == "__main__":
    import signal
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(main())
