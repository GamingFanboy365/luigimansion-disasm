#!/usr/bin/env python3
"""Luigi's Mansion vertex morph animation: `.sls` shapes and `.slk` weight keys.

An `.sls` holds alternative positions ("shapes") for groups of a 04B4
model's vertices (Luigi's face, cheeks, mouth...), an `.slk` of the same name
animates one weight per shape. They come in pairs in the character archives
(`/sls`, `/slk`, loaded by fn_80061C94) and in the opening cutscenes.

fn_80069CF4 picks the pair and advances the frame, fn_8005C760 runs the
eight morph slots of a model instance, and fn_8005C464 does the blend: for
each group it clears the group's vertices, adds weight * shape position for
each of the group's shapes and divides by the sum of the weights. Weights
come from fn_8005C374 (Hermite keys, as in .anm, time scale 1/60); a group
with a single shape always has weight 1.

See docs/format_lm_anim.md.

Usage:
  sls.py info  FILE[:MEMBER]          (.sls or .slk; the partner is found by name)
  sls.py dump  FILE[:MEMBER]
  sls.py stats DISC_FILES_DIR
"""

import argparse
import struct
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lmanim import AnimError, hermite, iter_disc, load_spec, siblings  # noqa: E402

Vec = Tuple[float, float, float]


class Sls:
    """Shapes.

    Header (0x30): u32 0, u32 0, u16 group count, u16 shape count, u16 position
    vector count, u16 normal vector count, then 8 u32 offsets:
      +0x10 groups (0x14 each)       +0x14 shapes (8 each)
      +0x18 position vectors (3 f32) +0x1C normal vectors (3 f32)
      +0x20 position codes (u16)     +0x24 (empty on the disc)
      +0x28 shape list (u16, one per (group, key))
      +0x2C vertex list (u16 model position indices, per group)
    Group: u16 index, u16 0, u16 extra shape (not read by the game), 10 bytes 0, u16 key count K,
      u16 vertex count N.
    Shape: u16 position count, u16 first position code, u16 normal count,
      u16 first normal code.
    Position code: bits 0-12 vector index, bit 15/14/13 negate X/Y/Z.
    """

    def __init__(self, data: bytes, name: str = "sls"):
        if len(data) < 0x30 or data[:8] != bytes(8):
            raise AnimError(f"{name}: not an .sls")
        self.data = data
        self.name = name
        self.groups_n, self.shapes_n, self.npos, self.nnrm = struct.unpack_from(">4H", data, 8)
        self.o = struct.unpack_from(">8I", data, 0x10)
        o = self.o
        if o[0] != 0x30 or any(x > len(data) for x in o) or list(o) != sorted(o):
            raise AnimError(f"{name}: bad section offsets")
        self.groups = []
        for g in range(self.groups_n):
            f = struct.unpack_from(">10H", data, o[0] + 0x14 * g)
            self.groups.append({"index": f[0], "rest": f[2], "other": f[1:2] + f[3:8], "keys": f[8], "verts": f[9]})
        self.shapes = [struct.unpack_from(">4H", data, o[1] + 8 * i) for i in range(self.shapes_n)]
        self.pos_vecs = [struct.unpack_from(">3f", data, o[2] + 12 * i) for i in range(self.npos)]
        self.nrm_vecs = [struct.unpack_from(">3f", data, o[3] + 12 * i) for i in range(self.nnrm)]
        self.pos_codes = struct.unpack_from(f">{(o[5] - o[4]) // 2}H", data, o[4])
        self.extra = data[o[5]:o[6]]
        nkeys = sum(g["keys"] for g in self.groups)
        self.shape_list = struct.unpack_from(f">{nkeys}H", data, o[6])
        nverts = sum(g["verts"] for g in self.groups)
        self.vert_list = struct.unpack_from(f">{nverts}H", data, o[7])
        self.tail = data[o[7] + 2 * nverts:]

    def position(self, code: int) -> Vec:
        x, y, z = self.pos_vecs[code & 0x1FFF]
        return (-x if code & 0x8000 else x, -y if code & 0x4000 else y, -z if code & 0x2000 else z)

    def group_vertices(self) -> List[Sequence[int]]:
        out, p = [], 0
        for g in self.groups:
            out.append(self.vert_list[p:p + g["verts"]])
            p += g["verts"]
        return out

    def group_shapes(self) -> List[Sequence[int]]:
        out, p = [], 0
        for g in self.groups:
            out.append(self.shape_list[p:p + g["keys"]])
            p += g["keys"]
        return out

    def shape_positions(self, shape: int) -> List[Vec]:
        n, first = self.shapes[shape][:2]
        return [self.position(c) for c in self.pos_codes[first:first + n]]

    def check(self, model_positions: Optional[int] = None) -> List[str]:
        bad = []
        if len(self.data) - self.o[7] - 2 * len(self.vert_list) > 3 or any(self.tail):
            bad.append(f"{len(self.tail)} bytes after the vertex list")
        if self.o[3] - self.o[2] != 12 * self.npos or self.o[4] - self.o[3] != 12 * self.nnrm:
            bad.append("vector section sizes do not match the header counts")
        if sum(s[0] for s in self.shapes) != len(self.pos_codes):
            bad.append("position-code count differs from the sum over shapes")
        if any((c & 0x1FFF) >= self.npos for c in self.pos_codes):
            bad.append("position code out of range")
        for gi, (g, shapes) in enumerate(zip(self.groups, self.group_shapes())):
            if g["index"] != gi or any(g["other"]):
                bad.append(f"group {gi}: unexpected header fields {g}")
            for s in list(shapes) + [g["rest"]]:
                if s >= self.shapes_n or self.shapes[s][0] != g["verts"]:
                    bad.append(f"group {gi}: shape {s} does not have {g['verts']} positions")
        if model_positions is not None and any(v >= model_positions for v in self.vert_list):
            bad.append("vertex index beyond the model's positions")
        return bad


class Slk:
    """Weight keys.

    Header (0x20): u32 0, u16 frame count, u16 hold (0 loop, 1 stop at the end),
    u16 group count, u16 0, u32 0, then u32 offsets of the f32 key pool, of the
    u32 first-float table and of the u16 key-code table (one per track, i.e.
    per (group, key)), and of the u16 first-track table (one per group).
    Key code: bits 0-14 key count, bit 15 set = 4 floats a key (time, value,
    in, out), clear = 3 (time, value, tangent).
    """

    def __init__(self, data: bytes, name: str = "slk"):
        if len(data) < 0x20 or data[:4] != bytes(4):
            raise AnimError(f"{name}: not an .slk")
        self.data = data
        self.name = name
        self.frames, self.hold, self.groups_n, self.zero = struct.unpack_from(">4H", data, 4)
        self.o = struct.unpack_from(">4I", data, 0x10)
        o = self.o
        if o[0] != 0x20 or list(o) != sorted(o) or o[3] > len(data):
            raise AnimError(f"{name}: bad offsets")
        self.pool = struct.unpack_from(f">{(o[1] - o[0]) // 4}f", data, o[0])
        ntracks = (o[2] - o[1]) // 4
        self.starts = struct.unpack_from(f">{ntracks}I", data, o[1])
        self.codes = struct.unpack_from(f">{ntracks}H", data, o[2])
        self.group_first = struct.unpack_from(f">{self.groups_n}H", data, o[3])

    def track_keys(self, t: int) -> List[Tuple[float, ...]]:
        stride = 4 if self.codes[t] & 0x8000 else 3
        n = self.codes[t] & 0x7FFF
        s = self.starts[t]
        if n == 1:
            return [tuple(self.pool[s:s + 2])]
        return [tuple(self.pool[s + i * stride:s + (i + 1) * stride]) for i in range(n)]

    def weight(self, t: int, frame: float) -> float:
        """fn_8005C374: hold before the first and after the last key, else Hermite."""
        keys = self.track_keys(t)
        if frame <= keys[0][0]:
            return keys[0][1]
        if frame >= keys[-1][0]:
            return keys[-1][1]
        i = 0
        while i + 1 < len(keys) and frame >= keys[i + 1][0]:
            i += 1
        a, b = keys[i], keys[i + 1]
        return hermite(frame, a[0], a[1], a[3] if len(a) == 4 else a[2], b[0], b[1], b[2], 1 / 60)

    def next_frame(self, frame: float) -> float:
        """fn_80069CF4: +1, then wrap (hold 0) or stop at `frames` (hold 1)."""
        frame += 1.0
        if frame >= self.frames:
            frame = float(self.frames) if self.hold else frame - self.frames
        return frame

    def check(self, sls: Optional[Sls] = None) -> List[str]:
        bad = []
        for t in range(len(self.codes)):
            n = self.codes[t] & 0x7FFF
            stride = 4 if self.codes[t] & 0x8000 else 3
            size = 2 if n == 1 else n * stride
            if n < 1 or self.starts[t] + size > len(self.pool) + (1 if n == 1 else 0):
                bad.append(f"track {t}: keys outside the pool")
            elif n > 1:
                times = [k[0] for k in self.track_keys(t)]
                if times != sorted(times):
                    bad.append(f"track {t}: times not sorted")
        if sls is not None:
            if self.groups_n != sls.groups_n:
                bad.append(f"{self.groups_n} groups, the .sls has {sls.groups_n}")
            else:
                p = 0
                for gi, g in enumerate(sls.groups):
                    if self.group_first[gi] != p:
                        bad.append(f"group {gi}: first track {self.group_first[gi]}, expected {p}")
                    p += g["keys"]
                if p != len(self.codes):
                    bad.append(f"{len(self.codes)} tracks, the .sls has {p} (group, key) pairs")
        return bad


def blend(sls: Sls, slk: Optional[Slk], frame: float, positions: List[Vec]) -> Tuple[List[Vec], List[List[float]]]:
    """fn_8005C464 on a copy of the model positions; also returns the weights used."""
    pos = list(positions)
    weights = []
    verts = sls.group_vertices()
    for gi, (g, shapes) in enumerate(zip(sls.groups, sls.group_shapes())):
        for v in verts[gi]:
            pos[v] = (0.0, 0.0, 0.0)
        total = 0.0
        ws = []
        for k, s in enumerate(shapes):
            w = 1.0 if g["keys"] == 1 or slk is None else slk.weight(slk.group_first[gi] + k, frame)
            ws.append(w)
            for v, p in zip(verts[gi], sls.shape_positions(s)):
                a = pos[v]
                pos[v] = (a[0] + w * p[0], a[1] + w * p[1], a[2] + w * p[2])
            total += w
        for v in verts[gi]:
            a = pos[v]
            pos[v] = (a[0] / total, a[1] / total, a[2] / total) if total else (float("nan"),) * 3
        weights.append(ws)
    return pos, weights


def partner(spec: str, name: str, data: bytes) -> Tuple[Optional[Sls], Optional[Slk]]:
    """The .sls and .slk with the same stem in the same archive."""
    stem = name.lower().rsplit("/", 1)[-1][:-4]
    sls = slk = None
    for n, b in [(name, data)] + siblings(spec):
        nl = n.lower().rsplit("/", 1)[-1]
        if nl == stem + ".sls" and sls is None:
            sls = Sls(b, n)
        elif nl == stem + ".slk" and slk is None:
            slk = Slk(b, n)
    return sls, slk


def describe(sls: Optional[Sls], slk: Optional[Slk], full: bool = False) -> str:
    out = []
    if sls is not None:
        out.append(f"{sls.name}: {sls.groups_n} groups, {sls.shapes_n} shapes, {sls.npos} position vectors, "
                   f"{sls.nnrm} normal vectors, {len(sls.pos_codes)} position codes, "
                   f"{len(sls.vert_list)} morphed vertices")
        for gi, (g, shapes) in enumerate(zip(sls.groups, sls.group_shapes())):
            out.append(f"  group {gi}: {g['verts']} vertices, shapes {list(shapes)} (extra shape {g['rest']}, not read)")
        if full:
            for i, s in enumerate(sls.shapes):
                out.append(f"  shape {i}: {s[0]} positions from code {s[1]}, {s[2]} normals from code {s[3]}")
        bad = sls.check()
        out.append("  check: " + ("ok" if not bad else "; ".join(bad[:4])))
    if slk is not None:
        out.append(f"{slk.name}: {slk.frames} frames, {'stop at the end' if slk.hold else 'loop'}, "
                   f"{slk.groups_n} groups, {len(slk.codes)} tracks, first track per group {list(slk.group_first)}")
        for t in range(len(slk.codes)):
            keys = slk.track_keys(t)
            if len(keys) > 1 or full:
                shown = keys if full else keys[:8]
                out.append(f"  track {t}: {len(keys)} keys " + " ".join(
                    "(" + ",".join(f"{v:g}" for v in k) + ")" for k in shown)
                    + (" ..." if len(shown) < len(keys) else ""))
        bad = slk.check(sls)
        out.append("  check: " + ("ok" if not bad else "; ".join(bad[:4])))
    return "\n".join(out)


def stats(root: Path) -> int:
    sls: Dict[str, Sls] = {}
    slk: Dict[str, Slk] = {}
    failed = []
    for name, data in iter_disc(root):
        n = name.lower()
        # pair by archive and file stem: `arc:x/sls/a.sls` goes with `arc:x/slk/a.slk`
        key = (name.rsplit(":", 1)[0] if ":" in name else "") + ":" + n.rsplit("/", 1)[-1][:-4]
        try:
            if n.endswith(".sls"):
                sls[key] = Sls(data, name)
            elif n.endswith(".slk"):
                slk[key] = Slk(data, name)
        except (AnimError, struct.error) as e:
            failed.append(f"{name}: {e}")
    paired = 0
    for stem in sorted(set(sls) | set(slk)):
        a, b = sls.get(stem), slk.get(stem)
        bad = (a.check() if a else ["no .sls"]) + (b.check(a) if b else ["no .slk"])
        if bad:
            failed.append(f"{stem}: {'; '.join(bad[:3])}")
        else:
            paired += 1
    for f in failed:
        print("FAIL", f)
    keys = Counter(g["keys"] for a in sls.values() for g in a.groups)
    strides = Counter((4 if c & 0x8000 else 3) if c & 0x7FFF > 1 else 1 for b in slk.values() for c in b.codes)
    negs = Counter(c >> 13 for a in sls.values() for c in a.pos_codes)
    print(f"sls: {len(sls)} files, {sum(a.groups_n for a in sls.values())} groups, keys per group {dict(keys)}, "
          f"normal vectors in {sum(1 for a in sls.values() if a.nnrm)} files, "
          f"non-empty +0x24 section in {sum(1 for a in sls.values() if a.extra)}")
    print(f"  sign bits (x,y,z negate) {dict(sorted(negs.items()))}")
    print(f"slk: {len(slk)} files, hold {dict(Counter(b.hold for b in slk.values()))}, "
          f"key layouts {dict(strides)} (1 = single-key placeholder)")
    print(f"{paired} complete pairs, {len(failed)} problems")
    return 1 if failed else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for cmd in ("info", "dump"):
        a = sub.add_parser(cmd)
        a.add_argument("spec")
    a = sub.add_parser("stats")
    a.add_argument("root")
    args = ap.parse_args()
    if args.cmd == "stats":
        return stats(Path(args.root))
    name, data = load_spec(args.spec)
    if not name.lower().endswith((".sls", ".slk")):
        raise AnimError(f"{name}: expected an .sls or .slk")
    a, b = partner(args.spec, name, data)
    print(describe(a, b, full=args.cmd == "dump"))
    if args.cmd == "dump" and a is not None and b is not None:
        for f in range(0, b.frames + 1, max(1, b.frames // 12)):
            _, ws = blend(a, b, f, [(0.0, 0.0, 0.0)] * (max(a.vert_list, default=0) + 1))
            print(f"  frame {f}: weights " + " | ".join(",".join(f"{w:.2f}" for w in g) for g in ws))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AnimError as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)
