#!/usr/bin/env python3
"""JSystem J3D keyframe animations: .bck (ANK1), .btk (TTK1), .bpk (PAK1), .brk (TRK1).

File layout (big-endian): a 0x20-byte header ("J3D1" + "bck1"/"btk1"/"bpk1"/"brk1", u32 file size, u32 chunk
count = 1, then "SVR1" or 0xFF bytes, padded with 0xFF), followed by one chunk: "TAG " + u32 size, with every
table offset relative to the chunk start. A component (one axis of scale/rotation/translation, or one colour
channel) is described by a 6-byte track: u16 key count, u16 first index into the value table, u16 tangent mode.
Count 0 = default value, 1 = constant table[index], >= 2 = Hermite keys of 3 values (time, value, slope) for
tangent mode 0 or 4 values (time, value, in-slope, out-slope) for mode 1. See docs/format_j3d_anim.md for the
layout tables and the main.dol functions every rule was read from.

This module only parses and evaluates. tools/formats/j3d.py applies the results to a model (``--anim``).

Usage:
  j3d_anim.py info ANIMFILE [--frame N]
"""

import argparse
import struct
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Sequence, Tuple

# The loop-mode byte at chunk +8. Names follow the usual J3D convention; this game's frame stepping ignores the
# byte (see the doc), only 0 and 2 occur.
LOOP_MODES = {0: "once", 1: "once-reset", 2: "repeat", 3: "mirror-once", 4: "mirror-repeat"}
KINDS = {b"bck1": "ANK1", b"btk1": "TTK1", b"bpk1": "PAK1", b"brk1": "TRK1"}
UNSUPPORTED = {b"bca1": "ANF1", b"bpa1": "PAF1", b"btp1": "TPT1", b"blk1": "CLK1", b"bla1": "CLF1"}


class J3DAnimError(Exception):
    pass


def _u16(d, o):
    return struct.unpack_from(">H", d, o)[0]


def _u32(d, o):
    return struct.unpack_from(">I", d, o)[0]


def _s16(v: int) -> int:
    v &= 0xFFFF
    return v - 0x10000 if v & 0x8000 else v


def read_name_table(d: bytes, off: int) -> List[str]:
    """JSystem name table: u16 count, u16 pad, count x (u16 hash, u16 offset from table start), strings."""
    n = _u16(d, off)
    out = []
    for i in range(n):
        so = off + _u16(d, off + 6 + 4 * i)
        out.append(d[so:d.index(b"\0", so)].decode("shift_jis", "replace"))
    return out


# --------------------------------------------------------------------------------------------- tracks

@dataclass
class Track:
    count: int      # 0 default, 1 constant, >= 2 keyframes
    index: int      # first entry in the value table
    tangent: int    # 0: (time, value, slope) keys; 1: (time, value, in, out) keys

    @property
    def stride(self) -> int:
        return 4 if self.tangent else 3

    def span(self) -> int:
        """Number of table entries the track uses."""
        if self.count == 0:
            return 0
        return 1 if self.count == 1 else self.count * self.stride

    def keys(self, table: Sequence[float]) -> List[Tuple[float, float, float, float]]:
        """(time, value, in_slope, out_slope) per key."""
        out = []
        for k in range(self.count):
            e = table[self.index + k * self.stride:self.index + (k + 1) * self.stride]
            out.append((e[0], e[1], e[2], e[2]) if self.tangent == 0 else (e[0], e[1], e[2], e[3]))
        return out


def hermite(frame: float, t0: float, v0: float, out0: float, t1: float, v1: float, in1: float) -> float:
    """Cubic Hermite between two keys, slopes in value units per frame (fn_801CDF34)."""
    x = frame - t0
    r = 1.0 / (t1 - t0)
    u = x * r
    u2, u3 = u * u, u * u * u
    return (v0 * (1.0 + 2.0 * u3 - 3.0 * u2) + v1 * (3.0 * u2 - 2.0 * u3)
            + out0 * (x - 2.0 * x * x * r + x * x * x * r * r) + in1 * (x * x * x * r * r - x * x * r))


def eval_keys(track: Track, table: Sequence[float], frame: float) -> float:
    """Keyed track at `frame` (fn_801CA398 for f32 tables, fn_801CA06C for s16 tables)."""
    keys = track.keys(table)
    if frame < keys[0][0]:
        return keys[0][1]
    if keys[-1][0] <= frame:
        return keys[-1][1]
    lo, n = 0, len(keys)
    while n > 1:                 # the game's binary search: largest key with time <= frame
        half = n // 2
        if frame >= keys[lo + half][0]:
            lo += half
            n -= half
        else:
            n = half
    a, b = keys[lo], keys[lo + 1]
    return hermite(frame, a[0], a[1], a[3], b[0], b[1], b[2])


def eval_float(track: Track, table: Sequence[float], frame: float, default: float) -> float:
    if track.count == 0:
        return default
    if track.count == 1:
        return table[track.index]
    return eval_keys(track, table, frame)


def eval_angle(track: Track, table: Sequence[int], frame: float, frac: int) -> int:
    """Rotation in s16 units (0x8000 = 180 deg): the key value, truncated, shifted left by `frac`, wrapped."""
    if track.count == 0:
        return 0
    v = table[track.index] if track.count == 1 else int(eval_keys(track, table, frame))
    return _s16(v << frac)


def eval_color(track: Track, table: Sequence[int], frame: float, lo: int, hi: int) -> int:
    """Colour channel. Keyed values are clamped to [lo, hi] and truncated; constants keep the low byte for
    every colour kind (fn_801C9460 / fn_801C98D0 / fn_801C9C2C)."""
    if track.count == 0:
        return 0
    if track.count == 1:
        return table[track.index] & 0xFF
    v = eval_keys(track, table, frame)
    return int(min(max(v, lo), hi))


def _tracks(d: bytes, off: int, n: int) -> List[Track]:
    return [Track(*struct.unpack_from(">3H", d, off + 6 * i)) for i in range(n)]


def _table(d: bytes, base: int, off: int, count: int, code: str) -> list:
    if not off or not count:
        return []
    return list(struct.unpack_from(f">{count}{code}", d, base + off))


# --------------------------------------------------------------------------------------------- entries

@dataclass
class JointTracks:
    """ANK1 per-joint entry (0x36 bytes): for X, Y, Z in turn the scale, rotation and translation tracks."""
    scale: List[Track]
    rot: List[Track]
    trans: List[Track]


@dataclass
class TexMtxTracks:
    """TTK1 entry: material name, texture-matrix slot (0..9), centre, and the 9 tracks (same order as ANK1).
    The game uses X scale -> U scale, Y scale -> V scale, Z rotation, X/Y translation (fn_801C89A8)."""
    material: str
    mtx_id: int
    center: Tuple[float, float, float]
    scale: List[Track]
    rot: List[Track]
    trans: List[Track]


@dataclass
class ColorTracks:
    """PAK1 / TRK1 entry: material name, R G B A tracks, and (TRK1 only) the register index 0..3."""
    material: str
    rgba: List[Track]
    reg: int = 0


@dataclass
class J3DAnim:
    kind: str                     # chunk tag: ANK1 TTK1 PAK1 TRK1
    magic: str                    # bck1 btk1 bpk1 brk1
    loop: int
    frames: int                   # frame count (the game's frame counters wrap at this value)
    frac: int = 0                 # ANK1/TTK1 rotation shift
    joints: List[JointTracks] = field(default_factory=list)
    texmtx: List[TexMtxTracks] = field(default_factory=list)
    post_texmtx: List[TexMtxTracks] = field(default_factory=list)
    colors: List[ColorTracks] = field(default_factory=list)       # PAK1 material colours
    tev_regs: List[ColorTracks] = field(default_factory=list)     # TRK1 TEV colour registers (s16)
    tev_konst: List[ColorTracks] = field(default_factory=list)    # TRK1 konst colours (u8)
    tables: dict = field(default_factory=dict)
    counts: dict = field(default_factory=dict)                    # value-table sizes stated in the header
    problems: List[str] = field(default_factory=list)            # consistency issues found by check()

    # ---------------------------------------------------------------------------- evaluation
    def joint_transform(self, j: int, frame: float):
        """(scale xyz, rotation xyz in s16 units, translation xyz) for joint j (fn_801C84BC)."""
        jt = self.joints[j]
        s, r, t = self.tables["scale"], self.tables["rot"], self.tables["trans"]
        return (tuple(eval_float(k, s, frame, 1.0) for k in jt.scale),
                tuple(eval_angle(k, r, frame, self.frac) for k in jt.rot),
                tuple(eval_float(k, t, frame, 0.0) for k in jt.trans))

    def tex_srt(self, i: int, frame: float, post: bool = False):
        """(scale_u, scale_v, rotation s16, trans_u, trans_v) for texture-matrix entry i (fn_801C89A8)."""
        e = (self.post_texmtx if post else self.texmtx)[i]
        p = "post_" if post else ""
        s, r, t = self.tables[p + "scale"], self.tables[p + "rot"], self.tables[p + "trans"]
        return (eval_float(e.scale[0], s, frame, 1.0), eval_float(e.scale[1], s, frame, 1.0),
                eval_angle(e.rot[2], r, frame, self.frac),
                eval_float(e.trans[0], t, frame, 0.0), eval_float(e.trans[1], t, frame, 0.0))

    def color(self, i: int, frame: float, which: str = "colors") -> Tuple[int, int, int, int]:
        """RGBA for entry i of `colors` (PAK1, u8), `tev_regs` (TRK1, s16 clamped to -1024..1023) or
        `tev_konst` (TRK1, u8)."""
        e = getattr(self, which)[i]
        pre = {"colors": "", "tev_regs": "reg_", "tev_konst": "konst_"}[which]
        lo, hi = (-1024, 1023) if which == "tev_regs" else (0, 255)
        return tuple(eval_color(k, self.tables[pre + c], frame, lo, hi) for k, c in zip(e.rgba, "rgba"))

    def frame_at(self, n: float) -> float:
        """Frame used by the game's per-tick counters: they wrap to 0 when they reach `frames`."""
        return n % self.frames if self.frames > 0 else 0.0

    # ---------------------------------------------------------------------------- checks
    def all_tracks(self):
        for name, ents in (("joint", self.joints), ("texmtx", self.texmtx), ("post", self.post_texmtx)):
            p = "post_" if name == "post" else ""
            for e in ents:
                for kind, lst in (("scale", e.scale), ("rot", e.rot), ("trans", e.trans)):
                    for t in lst:
                        yield p + kind, t
        for name, pre in (("colors", ""), ("tev_regs", "reg_"), ("tev_konst", "konst_")):
            for e in getattr(self, name):
                for t, c in zip(e.rgba, "rgba"):
                    yield pre + c, t

    def check(self) -> List[str]:
        """Every track inside its value table, known tangent mode, key times strictly increasing."""
        probs = []
        for tab, t in self.all_tracks():
            if t.tangent not in (0, 1):
                probs.append(f"{tab}: tangent mode {t.tangent}")
            n = len(self.tables.get(tab, []))
            if t.index + t.span() > n:
                probs.append(f"{tab}: track {t} runs past table end {n}")
                continue
            if t.count >= 2:
                times = [k[0] for k in t.keys(self.tables[tab])]
                if any(b <= a for a, b in zip(times, times[1:])):
                    probs.append(f"{tab}: key times not increasing {times}")
        self.problems = probs
        return probs

    def key_range(self) -> Tuple[float, float]:
        """Earliest and latest key time over all keyed tracks (keys may lie slightly outside 0..frames)."""
        times = [k[0] for tab, t in self.all_tracks() if t.count >= 2 for k in t.keys(self.tables[tab])]
        return (min(times), max(times)) if times else (0.0, 0.0)


# --------------------------------------------------------------------------------------------- parsing

def parse(data: bytes) -> J3DAnim:
    d = data
    if d[:4] != b"J3D1":
        raise J3DAnimError(f"bad magic {d[:8]!r}")
    magic = d[4:8]
    if magic in UNSUPPORTED:
        raise J3DAnimError(f"{magic.decode()} ({UNSUPPORTED[magic]}) is a full-frame format; none in this game")
    if magic not in KINDS:
        raise J3DAnimError(f"unknown animation type {magic!r}")
    o = 0x20
    tag = d[o:o + 4].decode("ascii", "replace")
    if tag != KINDS[magic]:
        raise J3DAnimError(f"{magic.decode()} with chunk {tag}")
    return {"ANK1": _ank1, "TTK1": _ttk1, "PAK1": _pak1, "TRK1": _trk1}[tag](d, o, magic.decode())


def _ank1(d: bytes, o: int, magic: str) -> J3DAnim:
    """fn_801C608C"""
    loop, frac, frames, nj, ns, nr, nt = struct.unpack_from(">BBhHHHH", d, o + 8)
    toff, soff, roff, troff = struct.unpack_from(">4I", d, o + 0x14)
    a = J3DAnim("ANK1", magic, loop, frames, frac)
    a.counts = {"scale": ns, "rot": nr, "trans": nt}
    a.tables = {"scale": _table(d, o, soff, ns, "f"), "rot": _table(d, o, roff, nr, "h"),
                "trans": _table(d, o, troff, nt, "f")}
    for j in range(nj):
        tr = _tracks(d, o + toff + 0x36 * j, 9)
        a.joints.append(JointTracks(tr[0::3], tr[1::3], tr[2::3]))
    return a


def _texmtx_block(d: bytes, o: int, hdr: int, post: bool, a: J3DAnim) -> List[TexMtxTracks]:
    ntr, ns, nr, nt = struct.unpack_from(">4H", d, o + hdr)
    toff, remap, names, ids, centers, soff, roff, troff = struct.unpack_from(">8I", d, o + hdr + 8)
    p = "post_" if post else ""
    a.counts.update({p + "scale": ns, p + "rot": nr, p + "trans": nt, p + "tracks": ntr})
    a.tables.update({p + "scale": _table(d, o, soff, ns, "f"), p + "rot": _table(d, o, roff, nr, "h"),
                     p + "trans": _table(d, o, troff, nt, "f")})
    n = ntr // 3                 # the header counts one per axis; the game divides by 3 (fn_801C97AC)
    nm = read_name_table(d, o + names) if names else []
    out = []
    for i in range(n):
        tr = _tracks(d, o + toff + 0x36 * i, 9)
        out.append(TexMtxTracks(nm[i] if i < len(nm) else f"#{i}", d[o + ids + i] if ids else 0xFF,
                                struct.unpack_from(">3f", d, o + centers + 12 * i) if centers else (0.0,) * 3,
                                tr[0::3], tr[1::3], tr[2::3]))
    return out


def _ttk1(d: bytes, o: int, magic: str) -> J3DAnim:
    """fn_801C6128: header +0x0C..+0x33 for texture matrices, +0x34..+0x5B for post texture matrices."""
    loop, frac, frames = struct.unpack_from(">BBh", d, o + 8)
    a = J3DAnim("TTK1", magic, loop, frames, frac)
    # the block layout is identical, just based at +0x0C (counts) / +0x34
    a.texmtx = _texmtx_block(d, o, 0x0C, False, a)
    a.post_texmtx = _texmtx_block(d, o, 0x34, True, a)
    return a


def _color_entries(d, o, toff, stride, n, names_off, has_reg) -> List[ColorTracks]:
    nm = read_name_table(d, o + names_off) if names_off else []
    out = []
    for i in range(n):
        e = o + toff + stride * i
        out.append(ColorTracks(nm[i] if i < len(nm) else f"#{i}", _tracks(d, e, 4), d[e + 0x18] if has_reg else 0))
    return out


def _pak1(d: bytes, o: int, magic: str) -> J3DAnim:
    """fn_801C631C: note the frame count is at +0x0C here (+0x0A in the other three)."""
    loop = d[o + 8]
    frames, n, nr, ng, nb, na = struct.unpack_from(">hH4H", d, o + 0xC)
    toff, remap, names, ro, go, bo, ao = struct.unpack_from(">7I", d, o + 0x18)
    a = J3DAnim("PAK1", magic, loop, frames)
    a.counts = dict(zip("rgba", (nr, ng, nb, na)))
    a.tables = {c: _table(d, o, off, cnt, "h") for c, off, cnt in zip("rgba", (ro, go, bo, ao), (nr, ng, nb, na))}
    a.colors = _color_entries(d, o, toff, 0x18, n, names, False)
    return a


def _trk1(d: bytes, o: int, magic: str) -> J3DAnim:
    """fn_801C6490"""
    loop, _pad, frames, nreg, nk = struct.unpack_from(">BBhHH", d, o + 8)
    rc = struct.unpack_from(">4H", d, o + 0x10)
    kc = struct.unpack_from(">4H", d, o + 0x18)
    rtab, ktab, _rremap, _kremap, rnames, knames = struct.unpack_from(">6I", d, o + 0x20)
    roffs = struct.unpack_from(">4I", d, o + 0x38)
    koffs = struct.unpack_from(">4I", d, o + 0x48)
    a = J3DAnim("TRK1", magic, loop, frames)
    for c, off, cnt in zip("rgba", roffs, rc):
        a.tables["reg_" + c] = _table(d, o, off, cnt, "h")
        a.counts["reg_" + c] = cnt
    for c, off, cnt in zip("rgba", koffs, kc):
        a.tables["konst_" + c] = _table(d, o, off, cnt, "h")
        a.counts["konst_" + c] = cnt
    a.tev_regs = _color_entries(d, o, rtab, 0x1C, nreg, rnames, True)
    a.tev_konst = _color_entries(d, o, ktab, 0x1C, nk, knames, True)
    return a


# --------------------------------------------------------------------------------------------- info

def _track_str(t: Track) -> str:
    if t.count == 0:
        return "-"
    if t.count == 1:
        return f"c@{t.index}"
    return f"{t.count}k@{t.index}{'' if t.tangent == 0 else 's'}"


def describe(a: J3DAnim, frame: Optional[float] = None) -> str:
    lines = [f"{a.magic} ({a.kind})  loop={a.loop} ({LOOP_MODES.get(a.loop, '?')})  frames={a.frames}"
             + (f"  rot_shift={a.frac}" if a.kind in ("ANK1", "TTK1") else "")]
    lines.append("tables: " + " ".join(f"{k}={len(v)}" for k, v in a.tables.items()))
    lines.append("tracks: '-' default, 'c@i' constant, 'Nk@i' N keys (s = separate in/out slopes)")
    for j, jt in enumerate(a.joints):
        lines.append(f"  joint[{j}] S " + " ".join(map(_track_str, jt.scale)) + " | R "
                     + " ".join(map(_track_str, jt.rot)) + " | T " + " ".join(map(_track_str, jt.trans)))
        if frame is not None:
            s, r, t = a.joint_transform(j, frame)
            lines.append(f"      @{frame}: S=({', '.join(f'{v:.4g}' for v in s)}) "
                         f"R=({', '.join(f'{v * 180 / 32768:.2f}' for v in r)} deg) "
                         f"T=({', '.join(f'{v:.4g}' for v in t)})")
    for post, ents in ((False, a.texmtx), (True, a.post_texmtx)):
        for i, e in enumerate(ents):
            lines.append(f"  {'post' if post else ''}texmtx[{i}] material={e.material!r} slot={e.mtx_id} "
                         f"center=({', '.join(f'{v:.3g}' for v in e.center)}) "
                         f"S {' '.join(map(_track_str, e.scale))} | R {' '.join(map(_track_str, e.rot))} | "
                         f"T {' '.join(map(_track_str, e.trans))}")
            if frame is not None:
                su, sv, r, tu, tv = a.tex_srt(i, frame, post)
                lines.append(f"      @{frame}: scale=({su:.4g}, {sv:.4g}) rot={r * 180 / 32768:.2f} deg "
                             f"trans=({tu:.4g}, {tv:.4g})")
    for which, label in (("colors", "matcolor"), ("tev_regs", "tevcolor"), ("tev_konst", "konst")):
        for i, e in enumerate(getattr(a, which)):
            reg = f" reg={e.reg}" if which != "colors" else ""
            lines.append(f"  {label}[{i}] material={e.material!r}{reg} RGBA " + " ".join(map(_track_str, e.rgba)))
            if frame is not None:
                lines.append(f"      @{frame}: {a.color(i, frame, which)}")
    probs = a.check()
    lines.append("check: " + ("ok" if not probs else "; ".join(probs)))
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sp = sub.add_parser("info")
    sp.add_argument("file")
    sp.add_argument("--frame", type=float)
    args = ap.parse_args()
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from j3d import load_bytes
    print(describe(parse(load_bytes(args.file)), args.frame))
    return 0


if __name__ == "__main__":
    import signal
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    sys.exit(main())
