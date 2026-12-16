#!/usr/bin/env python3
"""Luigi's Mansion texture-pattern animation (`.txp`).

A txp swaps the sampler a material layer uses, once per frame (eye blinks,
mouths, flickering flames, the staff-roll pictures). Two layouts share the
header; they are told apart by where the frame data starts:

  model layout (character archives `/txp`, staff roll): 0x0C-byte entries.
      Relocated by fn_8005C8E4, played by fn_8005C9E4 (advances the frame)
      or fn_8005CBBC (frame set by the caller), 16 slots per model instance.
  demo layout (Ajioka/ADemo cutscenes): 8-byte entries, one shared s16 pool.
      Relocated by fn_800F32BC, played by fn_800F3304.

Both write the s16 sample value to material[m] + 0x20 + 0x20*layer + 0x02,
the layer's sampler index (see docs/format_mdl.md). Details and validation
in docs/format_lm_anim.md.

Usage:
  txp.py info  FILE[:MEMBER] [--model ARCHIVE[:MEMBER]]
  txp.py dump  FILE[:MEMBER]
  txp.py stats DISC_FILES_DIR
"""

import argparse
import struct
import sys
from collections import Counter
from pathlib import Path
from typing import List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lmanim import AnimError, load_spec, run_stats  # noqa: E402

HEADER = 0x0C
WRAP_NAMES = {0: "run on (holds the last frame)", 1: "stop on the last frame", 2: "loop"}


class Txp:
    """Header: u16 type (1 = texture pattern), u16 wrap, u16 entry count,
    u16 frame count, u32 offset of the frame data.

    model entry (0x0C): u16 frame count, u16 material, u16 layer, u16 0,
        u32 offset of this entry's s16 sampler list (relocated in place).
    demo entry (0x08): u16 material, u16 layer, u32 index of the entry's first
        value in the s16 pool at header+0x08.
    """

    def __init__(self, data: bytes, name: str = "txp"):
        if len(data) < HEADER:
            raise AnimError(f"{name}: too short")
        self.data = data
        self.name = name
        self.type, self.wrap, self.count, self.frames, self.o_data = struct.unpack_from(">HHHHI", data, 0)
        if self.type != 1:
            raise AnimError(f"{name}: type {self.type} (only 1, texture pattern, occurs on the disc)")
        if self.count == 0:
            self.layout = "empty"
        elif self.o_data == HEADER + 0xC * self.count:
            self.layout = "model"
        elif self.o_data == HEADER + 8 * self.count:
            self.layout = "demo"
        else:
            raise AnimError(f"{name}: data offset {self.o_data:#x} fits neither entry size")
        # entries: (material, layer, list of sampler indices, extra fields)
        self.entries: List[Tuple[int, int, List[int], dict]] = []
        for i in range(self.count):
            if self.layout == "model":
                b = HEADER + 0xC * i
                n, mat, layer, pad, off = struct.unpack_from(">HHHHI", data, b)
                if off + 2 * n > len(data):
                    raise AnimError(f"{name}: entry {i} list outside the file")
                vals = list(struct.unpack_from(f">{n}h", data, off))
                self.entries.append((mat, layer, vals, {"count": n, "pad": pad, "offset": off}))
            else:
                b = HEADER + 8 * i
                mat, layer, first = struct.unpack_from(">HHI", data, b)
                o = self.o_data + 2 * first
                n = self.frames
                if o + 2 * n > len(data):
                    raise AnimError(f"{name}: entry {i} values outside the file")
                vals = list(struct.unpack_from(f">{n}h", data, o))
                self.entries.append((mat, layer, vals, {"first": first}))

    def check(self) -> List[str]:
        bad = []
        if self.layout == "model":
            for i, (_, _, vals, x) in enumerate(self.entries):
                if x["count"] not in (1, self.frames):
                    bad.append(f"entry {i}: {x['count']} values for {self.frames} frames")
                if x["pad"]:
                    bad.append(f"entry {i}: field +6 = {x['pad']}")
        return bad

    def frame_value(self, entry: int, frame: float) -> int:
        """The sampler index the game sets for `frame`.

        model layout (fn_8005C9E4): value[int(frame)], no bounds check (frames
        never exceed the stored count because of the wrap below).
        demo layout (fn_800F3304): the frame is clamped to 0..frames-1.
        """
        vals = self.entries[entry][2]
        if self.layout == "demo":
            f = 0 if frame < 0 else (self.frames - 1 if frame >= self.frames else int(frame))
        else:
            f = int(frame)
        return vals[min(f, len(vals) - 1)]

    def played_frames(self, steps: int) -> List[int]:
        """Frame indices shown on `steps` successive updates from frame 0.

        model (fn_8005C9E4): frame += 1, then if frame >= frames-1 it becomes 0,
            so indices run 1, 2, ..., frames-2, 0, 1, ... (the last stored
            frame is never shown).
        demo (fn_800F3304): show, then frame += 1; at frames wrap 2 subtracts
            the length, wrap 1 parks the frame at `frames`, wrap 0 lets it grow.
        """
        out = []
        f = 0.0
        for _ in range(steps):
            if self.layout == "model":
                f += 1.0
                if f >= self.frames - 1:
                    f = 0.0
                out.append(int(f))
            else:
                out.append(0 if f < 0 else (self.frames - 1 if f >= self.frames else int(f)))
                f += 1.0
                if f >= self.frames:
                    if self.wrap == 2:
                        f -= self.frames
                    elif self.wrap == 1:
                        f = float(self.frames)
        return out


def sampler_textures(spec: Optional[str]):
    """Optional: map (material, layer, sampler) to a texture index with mdl.py."""
    if not spec:
        return None
    import mdl
    name, data = load_spec(spec)
    models = mdl.models_from_bytes(data, name)
    if not models:
        raise AnimError(f"{spec}: no 04B4 model")
    return models[0]


def describe(t: Txp, model=None, full: bool = False) -> str:
    out = [f"{t.name}: txp {t.layout} layout, {t.count} entries, {t.frames} frames, wrap {t.wrap}"
           + (f" ({WRAP_NAMES.get(t.wrap, '?')}; used by the demo player only)" if t.layout == "demo" else "")]
    for i, (mat, layer, vals, x) in enumerate(t.entries):
        distinct = sorted(set(vals))
        line = f"  material {mat} layer {layer}: {len(vals)} values, samplers {distinct}"
        if model is not None:
            tex = []
            for s in distinct:
                ok = 0 <= s < len(model.samplers)
                tex.append(f"{s}->tex{model.samplers[s].texture}" if ok else f"{s}->?")
            cur = None
            if mat < len(model.materials) and layer < len(model.materials[mat].layers):
                cur = model.materials[mat].layers[layer].sampler
            line += f"  [{', '.join(tex)}; model default sampler {cur}]"
        out.append(line)
        if full:
            runs = []
            start = 0
            for f in range(1, len(vals) + 1):
                if f == len(vals) or vals[f] != vals[start]:
                    runs.append(f"{start}-{f - 1}:{vals[start]}" if f - 1 > start else f"{start}:{vals[start]}")
                    start = f
            out.append("    frames " + " ".join(runs))
    bad = t.check()
    out.append("  check: " + ("ok" if not bad else "; ".join(bad)))
    return "\n".join(out)


def summarise(objs) -> None:
    lay = Counter(o.layout for o in objs)
    wrap = Counter((o.layout, o.wrap) for o in objs)
    ents = Counter(len(o.entries) for o in objs)
    counts = Counter("frames" if x.get("count") == o.frames else x.get("count")
                     for o in objs if o.layout == "model" for _, _, _, x in o.entries)
    print(f"txp: {len(objs)} files, layouts {dict(lay)}, (layout, wrap) {dict(wrap)}")
    print(f"  entries per file {dict(sorted(ents.items()))}; model-entry value counts {dict(counts)}")
    print(f"  max frames {max((o.frames for o in objs), default=0)}, "
          f"max sampler index {max((max(v) for o in objs for _, _, v, _ in o.entries if v), default=0)}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for cmd in ("info", "dump"):
        a = sub.add_parser(cmd)
        a.add_argument("spec")
        a.add_argument("--model", help="04B4 model (archive[:member]) to show which texture each sampler uses")
    a = sub.add_parser("stats")
    a.add_argument("root")
    args = ap.parse_args()
    if args.cmd == "stats":
        return run_stats(Path(args.root), (".txp",), lambda n, d: Txp(d, n), summarise)
    name, data = load_spec(args.spec)
    t = Txp(data, name)
    print(describe(t, sampler_textures(args.model), full=args.cmd == "dump"))
    if args.cmd == "dump":
        print("  first 2x(frames) updates show frames:", t.played_frames(2 * max(t.frames, 1))[:120])
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except AnimError as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)
