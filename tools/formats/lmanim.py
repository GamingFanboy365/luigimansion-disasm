#!/usr/bin/env python3
"""Luigi's Mansion keyframe animation files: `.anm`, `.tmb` and `.clk`.

All three store Hermite curves: keys of (time, value, tangent) or
(time, value, in-tangent, out-tangent), evaluated with the same cubic.
They differ in what they drive:

  .anm  room / furniture / door node transforms (scale, rotation, translation
        per node of the paired room-format `.bin` model). fn_8001DE90 builds the
        runtime state, fn_8001E04C evaluates one node, fn_8001DF3C interpolates.
  .tmb  named float curves ("Lfoot_timing", "disjoin_timing", ...) read next to
        character motions, by name, through fn_800F4184 (value at a frame) and
        fn_800F4270 (peak between two frames). Interpolator fn_800F1C58.
  .clk  material colour (RGBA) animation for 04B4 models. fn_8005C920
        relocates it, fn_8005C7AC plays it, fn_800F2090 / fn_800F1E1C
        evaluate the four s16 channels.

See docs/format_lm_anim.md. The texture-pattern (`txp.py`) and morph
(`sls.py`) decoders reuse the container and curve helpers below.

Usage:
  lmanim.py info  FILE[:MEMBER[:MEMBER]]
  lmanim.py dump  FILE[:MEMBER] [--frames]
  lmanim.py plot  FILE[:MEMBER] OUT.png
  lmanim.py stats DISC_FILES_DIR
"""

import argparse
import struct
import sys
from collections import Counter
from pathlib import Path
from typing import Callable, Dict, Iterator, List, Optional, Sequence, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rarc  # noqa: E402
import yay0  # noqa: E402


class AnimError(Exception):
    pass


# -- containers ---------------------------------------------------------------

def _unpack(data: bytes) -> bytes:
    return yay0.decompress(data) if yay0.is_yay0(data) else data


def archive_members(data: bytes, prefix: str = "") -> Iterator[Tuple[str, bytes]]:
    """Every file of a (Yay0-compressed, possibly nested) RARC archive.

    A file inside a nested archive is named `outer/path.arc:inner/path`.
    Non-archive data yields itself under `prefix`.
    """
    data = _unpack(data)
    if data[:4] != b"RARC":
        yield prefix, data
        return
    arc = rarc.Rarc(data)
    for p, e in arc.walk():
        blob = _unpack(arc.read(e))
        if blob[:4] == b"RARC":
            for q, b in archive_members(blob, p):
                yield f"{p}:{q}", b
        else:
            yield p, blob


def iter_disc(root: Path) -> Iterator[Tuple[str, bytes]]:
    """(name, bytes) for every file under `root`, archive members included.

    Names are `relative/path` or `relative/path:member[:member]`.
    """
    root = Path(root)
    files = sorted(root.rglob("*")) if root.is_dir() else [root]
    for f in files:
        if not f.is_file():
            continue
        rel = f.relative_to(root).as_posix() if root.is_dir() else f.name
        data = f.read_bytes()
        inner = _unpack(data) if yay0.is_yay0(data) else data
        if inner[:4] == b"RARC":
            for name, blob in archive_members(inner):
                yield f"{rel}:{name}", blob
        else:
            yield rel, inner


def load_spec(spec: str) -> Tuple[str, bytes]:
    """Read `FILE`, or `FILE:MEMBER[:MEMBER...]` from an archive.

    A member matches its full archive path, a path tail (`txp/doll1.txp`) or
    a bare file name, case-insensitively.
    """
    parts = spec.split(":")
    path = Path(parts[0])
    if not path.is_file():
        raise AnimError(f"{parts[0]}: no such file")
    data = path.read_bytes()
    if len(parts) == 1:
        return spec, _unpack(data)
    want = ":".join(parts[1:]).lower()
    members = list(archive_members(data))
    hits = [(n, b) for n, b in members
            if n.lower() == want or n.lower().endswith("/" + want) or n.lower().split("/")[-1] == want]
    if not hits:
        raise AnimError(f"{want!r} not found in {path}")
    if len(hits) > 1:
        raise AnimError(f"{want!r} is ambiguous in {path}: " + ", ".join(n for n, _ in hits[:8]))
    return f"{path}:{hits[0][0]}", hits[0][1]


def siblings(spec: str) -> List[Tuple[str, bytes]]:
    """All members of the archive that `spec` names a member of (for pairing files)."""
    parts = spec.split(":")
    if len(parts) == 1:
        return []
    return list(archive_members(Path(parts[0]).read_bytes()))


# -- curves ---------------------------------------------------------------------

def hermite(frame: float, t0: float, v0: float, out0: float, t1: float, v1: float, in1: float,
            scale: float) -> float:
    """The cubic shared by every evaluator in this file.

    Times are multiplied by `scale` (1/30 for tmb/clk, 1/60 for anm/slk),
    so tangents are in value units per (1/scale) frames:
      s = (frame - t0) / (t1 - t0),  d = (t1 - t0) * scale
      v = h00 v0 + h01 v1 + d (h10 out0 + h11 in1)
    """
    d = (t1 - t0) * scale
    if d == 0:
        return v1
    s = (frame - t0) / (t1 - t0)
    s2, s3 = s * s, s * s * s
    return ((2 * s3 - 3 * s2 + 1) * v0 + (3 * s2 - 2 * s3) * v1
            + d * (s3 - 2 * s2 + s) * out0 + d * (s3 - s2) * in1)


class Track:
    """A curve: `count` keys of `stride` values starting at `first` in a value array.

    stride 1: constant (one value), 2: (time, value) with no tangent (sls/slk
    placeholder tracks), 3: (time, value, tangent), 4: (time, value, in, out).
    """

    def __init__(self, values: Sequence[float], count: int, first: int, stride: int):
        self.values = values
        self.count = count
        self.first = first
        self.stride = stride

    def keys(self) -> List[Tuple[float, ...]]:
        if self.stride == 1:
            return [(self.values[self.first],)]
        return [tuple(self.values[self.first + i * self.stride:self.first + (i + 1) * self.stride])
                for i in range(self.count)]

    def end(self) -> int:
        """One past the last value used."""
        if self.stride == 1:
            return self.first + 1
        return self.first + self.count * self.stride

    def out_tangent(self, k: Tuple[float, ...]) -> float:
        return k[3] if self.stride == 4 else k[2]


def eval_ge(track: Track, frame: float, scale: float = 1 / 30) -> float:
    """fn_800F1C58 (floats) / fn_800F1E1C (s16): key search `time >= frame`.

    Before the first key the first value holds, after the last the last value.
    """
    if track.stride == 1:
        return track.values[track.first]
    keys = track.keys()
    i = 0
    while i < len(keys) and not keys[i][0] >= frame:
        i += 1
    if i == 0:
        return keys[0][1]
    if i == len(keys):
        return keys[-1][1]
    a, b = keys[i - 1], keys[i]
    return hermite(frame, a[0], a[1], track.out_tangent(a), b[0], b[1], b[2], scale)


# -- .anm ---------------------------------------------------------------------

ANM_TRACK_NAMES = ("sx", "sy", "sz", "rx", "ry", "rz", "tx", "ty", "tz")
ANM_NODE_SIZE = 0x36


class AnmTrack(Track):
    """One .anm curve: s16 count, s16 first index, s16 mode (0: 3 floats a key, else 4)."""

    def __init__(self, values, count, first, mode):
        super().__init__(values, count, first, 1 if count == 1 else (3 if mode == 0 else 4))
        self.mode = mode

    def eval(self, frame: float) -> Tuple[float, bool]:
        """fn_8001E04C: the first key with time > frame ends the segment.

        Returns (value, in_range). Outside the keys the game reads past the
        segment (index -1, or stale registers); we hold the end value instead.
        """
        if self.count == 1:
            return self.values[self.first], True
        keys = self.keys()
        for i, k in enumerate(keys):
            if k[0] > frame:
                if i == 0:
                    return k[1], False
                a = keys[i - 1]
                return hermite(frame, a[0], a[1], self.out_tangent(a), k[0], k[1], k[2], 1 / 60), True
        return keys[-1][1], False


class Anm:
    """Room/furniture/door node animation (`anm/*.anm`, `/iwamoto/Door/*.anm`).

    Header (0x18): u8 version (1 doors, 2 rooms), u8 loop, u16 0, u32 frame count,
    u32 offsets of the scale, rotation and translation float pools and of the
    per-node track table (always 0x18). Each node has 9 descriptors of 3 s16.
    """

    def __init__(self, data: bytes, name: str = "anm"):
        if len(data) < 0x18 or data[0] not in (1, 2) or data[2:4] != b"\0\0":
            raise AnimError(f"{name}: not an .anm (header {data[:4].hex()})")
        self.data = data
        self.name = name
        self.version, self.loop = data[0], data[1]
        (self.frames, self.o_scale, self.o_rot, self.o_trans,
         self.o_tracks) = struct.unpack_from(">5I", data, 4)
        pools = (self.o_scale, self.o_rot, self.o_trans)
        if any(o > len(data) or o % 4 for o in pools) or self.o_tracks != 0x18:
            raise AnimError(f"{name}: bad offsets")
        first_pool = min(pools)
        self.node_count = (first_pool - self.o_tracks) // ANM_NODE_SIZE
        self.padding = data[self.o_tracks + self.node_count * ANM_NODE_SIZE:first_pool]
        bounds = sorted(set(pools) | {len(data)})
        self.pools = []
        for o in pools:
            end = next((b for b in bounds if b > o), o)    # a pool runs to the next one
            self.pools.append(struct.unpack_from(f">{(end - o) // 4}f", data, o))
        self.nodes: List[List[AnmTrack]] = []
        for n in range(self.node_count):
            row = []
            for t in range(9):
                c, f, m = struct.unpack_from(">3h", data, self.o_tracks + n * ANM_NODE_SIZE + 6 * t)
                row.append(AnmTrack(self.pools[t // 3], c, f, m))
            self.nodes.append(row)

    def check(self) -> List[str]:
        """Consistency problems (empty list if none)."""
        bad = []
        if any(self.padding):
            bad.append("non-zero padding after the track table")
        for n, row in enumerate(self.nodes):
            for t, tr in enumerate(row):
                if tr.count < 1 or tr.first < 0 or tr.end() > len(tr.values):
                    bad.append(f"node {n} {ANM_TRACK_NAMES[t]}: keys outside the pool")
                    continue
                keys = tr.keys()
                if tr.count > 1:
                    times = [k[0] for k in keys]
                    if times != sorted(times):
                        bad.append(f"node {n} {ANM_TRACK_NAMES[t]}: times not sorted")
        return bad

    def coverage(self) -> Tuple[int, int]:
        """(tracks whose keys cover frames 0..frames-1, multi-key tracks)."""
        ok = total = 0
        for row in self.nodes:
            for tr in row:
                if tr.count > 1:
                    total += 1
                    k = tr.keys()
                    if k[0][0] <= 0 and k[-1][0] > self.frames - 1:
                        ok += 1
        return ok, total

    def pose(self, node: int, frame: float) -> Tuple[Tuple[float, ...], Tuple[float, ...], Tuple[float, ...]]:
        """(scale xyz, rotation xyz in degrees, translation xyz) of a node."""
        v = [tr.eval(frame)[0] for tr in self.nodes[node]]
        return tuple(v[0:3]), tuple(v[3:6]), tuple(v[6:9])

    def clamp_frame(self, frame: float) -> float:
        """Frame handling of fn_8001EE28: past frames-1 a looping anm restarts at 0, else holds."""
        if frame > self.frames - 1:
            return 0.0 if self.loop else float(self.frames - 1)
        return frame


# -- .tmb ---------------------------------------------------------------------

class Tmb:
    """Named float curves (`tmb/*.tmb`).

    Header: u16 curve count, u16 frame count, u32 offset of the curve table.
    The float pool starts at +0x08. Curve (0x24): char name[0x1E], then
    u16 key count, u16 first float, u16 floats per key (1, 3 or 4).
    """

    def __init__(self, data: bytes, name: str = "tmb"):
        if len(data) < 8:
            raise AnimError(f"{name}: too short")
        self.data = data
        self.name = name
        self.count, self.frames, self.o_table = struct.unpack_from(">HHI", data, 0)
        if self.o_table < 8 or self.o_table + 0x24 * self.count > len(data) or self.o_table % 4:
            raise AnimError(f"{name}: bad curve table offset {self.o_table:#x}")
        self.values = struct.unpack_from(f">{(self.o_table - 8) // 4}f", data, 8)
        self.curves: List[Tuple[str, Track]] = []
        for i in range(self.count):
            b = self.o_table + 0x24 * i
            raw = data[b:b + 0x1E]
            nm = raw.split(b"\0")[0].decode("ascii", "replace")
            c, f, s = struct.unpack_from(">3H", data, b + 0x1E)
            self.curves.append((nm, Track(self.values, c, f, s)))
        self.tail = data[self.o_table + 0x24 * self.count:]

    def check(self) -> List[str]:
        bad = []
        for nm, tr in self.curves:
            if tr.stride not in (1, 3, 4) or tr.count < 1 or tr.end() > len(tr.values):
                bad.append(f"curve {nm!r}: count {tr.count} first {tr.first} stride {tr.stride} out of range")
            elif tr.stride > 1:
                times = [k[0] for k in tr.keys()]
                if times != sorted(times):
                    bad.append(f"curve {nm!r}: times not sorted")
        if any(self.tail):
            bad.append("non-zero bytes after the curve table")
        return bad

    def value(self, name: str, frame: float) -> float:
        """fn_800F4184: a curve's value at a frame (0 if the name is missing)."""
        for nm, tr in self.curves:
            if nm == name:
                return eval_ge(tr, frame, 1 / 30)
        return 0.0

    @staticmethod
    def peak(tr: Track, f0: float, f1: float) -> Tuple[float, float]:
        """fn_800F2124: largest key value with a time in [f0, f1) and the value of the key before it."""
        if tr.count <= 1:
            return 0.0, 0.0
        keys = tr.keys()
        i0 = next((i for i, k in enumerate(keys) if k[0] >= f0), len(keys))
        i1 = next((i for i, k in enumerate(keys) if k[0] >= f1), len(keys)) - 1
        i1 = min(i1, len(keys) - 1)
        best = prev = 0.0
        for i in range(max(i0, 0), i1 + 1):
            if best < keys[i][1]:
                best = keys[i][1]
                prev = keys[i - 1][1] if i >= 1 else 0.0
        return best, prev


# -- .clk ---------------------------------------------------------------------

class Clk:
    """Material colour animation (`clk/*.clk`).

    Header: u16 type (1), u16 hold (0 loop, 1 stop on the last frame), u16 entry
    count, u16 frame count, u32 offset of the s16 value pool. Entry (0x20):
    u16 frame count, u16 material, 4 x (u16 key count, u16 first, u16 stride)
    for R, G, B, A, u32 pool pointer (0 on disc; fn_8005C920 stores the pool
    address there).
    """

    def __init__(self, data: bytes, name: str = "clk"):
        if len(data) < 0xC:
            raise AnimError(f"{name}: too short")
        self.data = data
        self.name = name
        self.type, self.hold, self.count, self.frames, self.o_pool = struct.unpack_from(">HHHHI", data, 0)
        if self.type != 1 or self.o_pool != 0xC + 0x20 * self.count or self.o_pool > len(data):
            raise AnimError(f"{name}: not a .clk (type {self.type}, pool {self.o_pool:#x})")
        self.values = struct.unpack_from(f">{(len(data) - self.o_pool) // 2}h", data, self.o_pool)
        self.entries = []
        for i in range(self.count):
            b = 0xC + 0x20 * i
            frames, mat = struct.unpack_from(">HH", data, b)
            tracks = [Track(self.values, *struct.unpack_from(">3H", data, b + 4 + 6 * c)) for c in range(4)]
            ptr = struct.unpack_from(">I", data, b + 0x1C)[0]
            self.entries.append((frames, mat, tracks, ptr))

    def check(self) -> List[str]:
        bad = []
        for i, (frames, mat, tracks, ptr) in enumerate(self.entries):
            if ptr:
                bad.append(f"entry {i}: pool pointer {ptr:#x} not 0")
            if frames != self.frames:
                bad.append(f"entry {i}: {frames} frames, header {self.frames}")
            for c, tr in enumerate(tracks):
                if tr.stride not in (1, 3, 4) or tr.count < 1 or tr.end() > len(self.values):
                    bad.append(f"entry {i} channel {'RGBA'[c]}: out of range")
        return bad

    def rgba(self, entry: int, frame: float) -> Tuple[int, int, int, int]:
        """fn_800F2090: each channel truncated to int, then stored as a byte (no clamping)."""
        return tuple(int(eval_ge(tr, frame, 1 / 30)) & 0xFF for tr in self.entries[entry][2])

    def next_frame(self, frame: float) -> float:
        """fn_8005C7AC after drawing: +1, then hold on frames-1 or wrap."""
        frame += 1.0
        if frame >= self.frames:
            frame = self.frames - 1.0 if self.hold else frame - self.frames
        return frame


# -- detection and CLI ----------------------------------------------------------

def kind_of(name: str) -> Optional[str]:
    n = name.lower()
    for ext in ("anm", "tmb", "clk"):
        if n.endswith("." + ext):
            return ext
    return None


def parse(name: str, data: bytes):
    kind = kind_of(name)
    if kind == "anm":
        return Anm(data, name)
    if kind == "tmb":
        return Tmb(data, name)
    if kind == "clk":
        return Clk(data, name)
    raise AnimError(f"{name}: unknown extension (expected .anm, .tmb or .clk)")


def fmt_keys(tr: Track, limit: int = 0) -> str:
    keys = tr.keys()
    shown = keys if not limit else keys[:limit]
    s = " ".join("(" + ",".join(f"{v:g}" for v in k) + ")" for k in shown)
    if limit and len(keys) > limit:
        s += f" ... +{len(keys) - limit}"
    return s


def info(obj, full: bool = False) -> str:
    out = []
    limit = 0 if full else 6
    if isinstance(obj, Anm):
        cov, multi = obj.coverage()
        out.append(f"{obj.name}: anm v{obj.version}, {obj.frames} frames, loop {obj.loop}, "
                   f"{obj.node_count} nodes, pools S/R/T {len(obj.pools[0])}/{len(obj.pools[1])}/"
                   f"{len(obj.pools[2])} floats, {multi} animated tracks ({cov} cover the frame range)")
        for n, row in enumerate(obj.nodes):
            anim = [(ANM_TRACK_NAMES[t], tr) for t, tr in enumerate(row) if tr.count > 1]
            const = {ANM_TRACK_NAMES[t]: tr.values[tr.first] for t, tr in enumerate(row) if tr.count == 1}
            out.append(f"  node {n}: " + ("animated " + ",".join(a for a, _ in anim) if anim else "static")
                       + "  const " + " ".join(f"{k}={v:g}" for k, v in const.items()))
            if full or anim:
                for a, tr in anim:
                    out.append(f"    {a} [{tr.count} keys, {tr.stride}/key] {fmt_keys(tr, limit)}")
    elif isinstance(obj, Tmb):
        out.append(f"{obj.name}: tmb, {obj.count} curves, {obj.frames} frames, {len(obj.values)} floats")
        for nm, tr in obj.curves:
            out.append(f"  {nm!r}: {tr.count} keys, {tr.stride}/key @ {tr.first}: {fmt_keys(tr, limit)}")
    elif isinstance(obj, Clk):
        out.append(f"{obj.name}: clk, {obj.count} materials, {obj.frames} frames, "
                   f"{'hold last frame' if obj.hold else 'loop'}")
        for i, (frames, mat, tracks, _) in enumerate(obj.entries):
            out.append(f"  material {mat} ({frames} frames)")
            for c, tr in enumerate(tracks):
                out.append(f"    {'RGBA'[c]}: {tr.count} keys, {tr.stride}/key: {fmt_keys(tr, limit)}")
    bad = obj.check()
    out.append("  check: " + ("ok" if not bad else "; ".join(bad[:5])))
    return "\n".join(out)


def sample(obj) -> Dict[str, List[float]]:
    """Curves sampled at every frame, for dumps and plots."""
    curves: Dict[str, List[float]] = {}
    if isinstance(obj, Anm):
        for n, row in enumerate(obj.nodes):
            for t, tr in enumerate(row):
                if tr.count > 1:
                    curves[f"node{n}.{ANM_TRACK_NAMES[t]}"] = [tr.eval(f)[0] for f in range(obj.frames)]
    elif isinstance(obj, Tmb):
        for nm, tr in obj.curves:
            curves[nm] = [eval_ge(tr, f) for f in range(max(obj.frames, 1))]
    elif isinstance(obj, Clk):
        for i, (_, mat, tracks, _) in enumerate(obj.entries):
            for c in range(4):
                curves[f"mat{mat}.{'RGBA'[c]}"] = [obj.rgba(i, f)[c] for f in range(obj.frames)]
    return curves


def plot_curves(curves: Dict[str, List[float]], out: Path, title: str = "", width: int = 900,
                height: int = 420) -> None:
    """Small dependency-light line plot (PIL)."""
    from PIL import Image, ImageDraw
    palette = [(66, 133, 244), (219, 68, 55), (244, 180, 0), (15, 157, 88), (171, 71, 188),
               (0, 172, 193), (255, 112, 67), (158, 157, 36), (92, 107, 192), (240, 98, 146)]
    img = Image.new("RGB", (width, height), (255, 255, 255))
    d = ImageDraw.Draw(img)
    left, right, top, bottom = 60, width - 170, 24, height - 30
    vals = [v for c in curves.values() for v in c] or [0.0]
    lo, hi = min(vals), max(vals)
    if hi - lo < 1e-9:
        lo, hi = lo - 1, hi + 1
    n = max((len(c) for c in curves.values()), default=1)
    d.rectangle([left, top, right, bottom], outline=(180, 180, 180))
    for frac in (0.0, 0.5, 1.0):
        y = bottom - frac * (bottom - top)
        d.text((4, y - 6), f"{lo + frac * (hi - lo):.3g}", fill=(80, 80, 80))
        d.line([left, y, right, y], fill=(235, 235, 235))
    d.text((left, bottom + 8), "frame 0", fill=(80, 80, 80))
    d.text((right - 60, bottom + 8), f"frame {n - 1}", fill=(80, 80, 80))
    d.text((left, 4), title, fill=(0, 0, 0))
    for i, (nm, c) in enumerate(curves.items()):
        col = palette[i % len(palette)]
        pts = [(left + (right - left) * f / max(n - 1, 1), bottom - (v - lo) / (hi - lo) * (bottom - top))
               for f, v in enumerate(c)]
        if len(pts) > 1:
            d.line(pts, fill=col, width=2)
        if i < 24:
            d.text((right + 8, top + 14 * i), nm[:26], fill=col)
    img.save(out)


def run_stats(root: Path, kinds: Sequence[str], parser: Callable, summarise: Callable) -> int:
    """Parse every member of the given kinds under `root`; print failures and a summary."""
    ok = 0
    failed = []
    objs = []
    for name, data in iter_disc(root):
        if not any(name.lower().endswith(k) for k in kinds):
            continue
        try:
            obj = parser(name, data)
            bad = obj.check()
        except (AnimError, struct.error, ValueError, IndexError) as e:
            failed.append(f"{name}: {e}")
            continue
        if bad:
            failed.append(f"{name}: {'; '.join(bad[:3])}")
        else:
            ok += 1
        objs.append(obj)
    for line in failed:
        print("FAIL", line)
    summarise(objs)
    print(f"{ok} ok, {len(failed)} with problems")
    return 1 if failed else 0


def summarise(objs) -> None:
    by = Counter(type(o).__name__ for o in objs)
    print("parsed:", dict(by))
    anms = [o for o in objs if isinstance(o, Anm)]
    if anms:
        hdr = Counter((o.version, o.loop) for o in anms)
        cov = [o.coverage() for o in anms]
        modes = Counter(tr.stride for o in anms for row in o.nodes for tr in row)
        anim = Counter(ANM_TRACK_NAMES[t] for o in anms for row in o.nodes for t, tr in enumerate(row)
                       if tr.count > 1)
        print(f"anm: {len(anms)} files, (version, loop) {dict(hdr)}, nodes {sum(o.node_count for o in anms)}, "
              f"floats per key {dict(modes)}, animated tracks by channel {dict(anim)}; "
              f"{sum(c for c, _ in cov)}/{sum(t for _, t in cov)} multi-key tracks cover 0..frames-1")
    tmbs = [o for o in objs if isinstance(o, Tmb)]
    if tmbs:
        names = Counter(nm for o in tmbs for nm, _ in o.curves)
        strides = Counter(tr.stride for o in tmbs for _, tr in o.curves)
        print(f"tmb: {len(tmbs)} files, {sum(o.count for o in tmbs)} curves, floats per key {dict(strides)}")
        print("  most common curve names: " + ", ".join(f"{n} x{c}" for n, c in names.most_common(15)))
    clks = [o for o in objs if isinstance(o, Clk)]
    if clks:
        print(f"clk: {len(clks)} files, hold {dict(Counter(o.hold for o in clks))}, "
              f"materials {sum(o.count for o in clks)}, "
              f"floats per key {dict(Counter(t.stride for o in clks for e in o.entries for t in e[2]))}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("info", help="header and curve summary")
    a.add_argument("spec")
    a = sub.add_parser("dump", help="every key; --frames adds per-frame values")
    a.add_argument("spec")
    a.add_argument("--frames", action="store_true")
    a = sub.add_parser("plot", help="plot the animated curves to a PNG")
    a.add_argument("spec")
    a.add_argument("out")
    a = sub.add_parser("stats", help="parse every .anm/.tmb/.clk under a folder (archives included)")
    a.add_argument("root")
    args = ap.parse_args()

    if args.cmd == "stats":
        return run_stats(Path(args.root), (".anm", ".tmb", ".clk"), parse, summarise)
    name, data = load_spec(args.spec)
    obj = parse(name, data)
    if args.cmd == "info":
        print(info(obj))
    elif args.cmd == "dump":
        print(info(obj, full=True))
        if args.frames:
            for nm, c in sample(obj).items():
                print(f"{nm}: " + " ".join(f"{v:.4g}" for v in c))
    elif args.cmd == "plot":
        plot_curves(sample(obj), Path(args.out), Path(name).name)
        print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AnimError as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)
