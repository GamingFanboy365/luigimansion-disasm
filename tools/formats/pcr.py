#!/usr/bin/env python3
"""Decode the game's particle effects (.pcr, folders kh_effect in Game/ and Map/).

usage: pcr.py info FILE.pcr [...]            one line per file
       pcr.py dump FILE.pcr [...]            every field as readable text
       pcr.py json FILE.pcr|DIR OUT [...]    every field as JSON (a folder keeps its layout)
       pcr.py build FILE.json OUT.pcr        the JSON back to the game's file
       pcr.py check DIR                      parse, test and rebuild every .pcr below DIR

Layout, big endian; read by ParticleMgr_Emit (0x8015FE9C):

    +00 char[4] "1-00", "1-01" or "1-02" (no code reads it)
    +04 u16 offset of the motion block   +06 u8 1 billboard, 0 oriented quad   +07 u8 0
    +08 look block, LPSDrawBbm_SetResource (0x80161618) / LPSDrawOrm_SetResource (0x80161ECC):
        oriented only: f32 stretch, f32 offset
        u8 colour mode, u8 loop length, u8 time and quad bits, u8 keys n
        f32 time[n], RGBA colour[n], RGBA second colour[n] (colour mode 2 and 3 only)
    motion block, LPSDynamics_SetResource (0x8015EE98):
        +00 u32 flags                    +04 f32[3] position      +10 f32[3] direction
        +1C f32[3] extent                +28 f32 cone             +2C curve rate
        then f32 rate random, f32 inner, curve radius, curve speed, 0x48 bytes of
        fixed fields (FIXED below) and one block per flag bit, in the order of BLOCKS

A curve is one f32, or, when one of its two flag bits is set, u8 n, 3 bytes of 0,
f32 time[n], f32 value[n]. The file ends with the last block; there is no padding.
See docs/format_pcr.md.
"""
import argparse
import json
import struct
import sys
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

MAGICS = ("1-00", "1-01", "1-02")
COLOUR_MODES = ("colour to white by texture", "texture x colour", "second colour to colour by texture",
                "texture x colour + second colour", "colour, texture gives alpha only")
SHAPES = {1: "sphere", 2: "box", 0: "cylinder", 3: "cylinder"}
AIMS = {("sphere", 1): "outward", ("sphere", 2): "cone", ("sphere", 0): "ring", ("sphere", 3): "ring",
        ("cylinder", 2): "along the axis"}  # any other cylinder: from the axis; any box: along the direction
FACTORS = ("ZERO", "ONE", "%sCLR", "INV%sCLR", "SRCALPHA", "INVSRCALPHA", "DSTALPHA", "INVDSTALPHA")
COMPARE = ("NEVER", "LESS", "EQUAL", "LEQUAL", "GREATER", "NEQUAL", "GEQUAL", "ALWAYS")

# name, step bit, linear bit
CURVES = {"rate": (0x40, 0x80), "radius": (0x100, 0x200), "speed": (0x400, 0x800)}
MAX_SPEED = 0x10
CHILD_COLOUR = 0x4000
# +00 of the 0x48 bytes after the speed curve
FIXED: List[Tuple[str, str]] = [
    ("speed_random", "f"), ("drag", "f"), ("drag_random", "f"), ("max_speed", "f"),
    ("size_in_end", "f"), ("size_out_start", "f"), ("size_first", "f"), ("size_last", "f"),
    ("size", "f"), ("size_random", "f"),
    ("alpha_in_end", "f"), ("alpha_out_start", "f"), ("alpha_flicker", "f"), ("life_random", "f"),
    ("spin", "h"), ("spin_random", "h"), ("angle_random", "h"), ("life", "h"), ("cycle", "h"),
    ("field_delay", "B"), ("phase_random", "B"), ("cycles", "B"), ("blend", "B"), ("depth", "B"), ("pad", "B")]
# flag bit, name, fields; "3f" is a vector
BLOCKS: List[Tuple[int, str, List[Tuple[str, str]]]] = [
    (0x10000, "gravity", [("accel", "3f")]),
    (0x20000, "drift", [("offset", "3f")]),
    (0x40000, "vortex", [("axis", "3f"), ("turn", "f"), ("spread", "f"), ("core_gain", "f"), ("core_size", "f")]),
    (0x80000, "goto", [("target", "3f"), ("factor", "f")]),
    (0x100000, "spring", [("target", "3f"), ("factor", "f")]),
    (0x200000, "noise", [("strength", "3f"), ("cell_shift", "B"), ("map", "B"), ("distance", "B"), ("pad", "B")]),
    (0x400000, "shake", [("strength", "f")]),
    (0x800000, "flow", [("axis", "3f"), ("along", "f"), ("outward", "f")]),
    (0x2000, "children", [("size", "f"), ("alpha", "f"), ("scatter", "f"), ("colour", "4B"),
                          ("life", "B"), ("interval", "B"), ("pad", "2B")])]
KNOWN = 0x1F | 0xC0 | 0x300 | 0xC00 | CHILD_COLOUR | sum(b[0] for b in BLOCKS)


def shape(flags: int) -> str:
    """How LPSDynamics_EmitParticles places and aims new particles (flag bits 0-1 and 2-3)."""
    kind = SHAPES[flags & 3]
    return kind + ", " + AIMS.get((kind, flags >> 2 & 3), "along the direction" if kind == "box" else "from the axis")


def short(x: float) -> float:
    """The shortest decimal that gives the same f32 again."""
    for n in range(6, 10):
        y = float("%.*g" % (n, x))
        if struct.pack(">f", y) == struct.pack(">f", x):
            return y
    return x


class Reader:
    def __init__(self, data: bytes, pos: int = 0):
        self.data, self.pos = data, pos

    def get(self, fmt: str):
        size = struct.calcsize(">" + fmt)
        if self.pos + size > len(self.data):
            raise ValueError("file ends inside a field at 0x%X" % self.pos)
        v = [short(x) if isinstance(x, float) else x for x in struct.unpack_from(">" + fmt, self.data, self.pos)]
        self.pos += size
        return v[0] if len(v) == 1 else v

    def fields(self, table: List[Tuple[str, str]]) -> Dict:
        return {name: self.get(fmt) for name, fmt in table}

    def many(self, n: int, fmt: str) -> List:
        return [self.get(fmt) for _ in range(n)]


def parse(data: bytes) -> Dict:
    r = Reader(data)
    magic = r.get("4s").decode("latin-1")
    if magic not in MAGICS:
        raise ValueError("not a particle effect: starts with %r" % magic)
    offset, kind, pad = r.get("H"), r.get("B"), r.get("B")
    look: Dict = {}
    if kind == 0:
        look.update(r.fields([("stretch", "f"), ("offset", "f")]))
    look.update(r.fields([("colour_mode", "B"), ("loop", "B"), ("bits", "B")]))
    n = r.get("B")
    look["times"] = r.many(n, "f")
    look["colours"] = r.many(n, "4B")
    if look["colour_mode"] & 2:
        look["second_colours"] = r.many(n, "4B")
    if r.pos != offset:
        raise ValueError("look block ends at 0x%X, header says 0x%X" % (r.pos, offset))
    flags = r.get("I")
    m: Dict = {"flags": flags}
    m.update(r.fields([("position", "3f"), ("direction", "3f"), ("extent", "3f"), ("cone", "f")]))

    def curve(name: str) -> None:
        if not flags & sum(CURVES[name]):
            m[name] = r.get("f")
            return
        k = r.get("B")
        if r.get("3B") != [0, 0, 0]:
            raise ValueError("%s: bytes after the key count are not 0" % name)
        m[name] = {"times": r.many(k, "f"), "values": r.many(k, "f")}

    curve("rate")
    m.update(r.fields([("rate_random", "f"), ("inner", "f")]))
    curve("radius")
    curve("speed")
    m.update(r.fields(FIXED))
    for bit, name, table in BLOCKS:
        if flags & bit:
            m[name] = r.fields(table)
    if r.pos != len(data):
        raise ValueError("last block ends at 0x%X, file at 0x%X" % (r.pos, len(data)))
    return {"magic": magic, "billboard": kind, "pad": pad, "look": look, "motion": m}


def build(e: Dict) -> bytes:
    """The file for a parsed effect."""
    out: List[bytes] = []

    def put(fmt: str, v) -> None:
        out.append(struct.pack(">" + fmt, *(v if isinstance(v, (list, tuple)) else (v,))))

    def fields(src: Dict, table: List[Tuple[str, str]]) -> None:
        for name, fmt in table:
            put(fmt, src[name])

    look, m = e["look"], e["motion"]
    if not e["billboard"]:
        fields(look, [("stretch", "f"), ("offset", "f")])
    fields(look, [("colour_mode", "B"), ("loop", "B"), ("bits", "B")])
    lists = [look["colours"]] + ([look["second_colours"]] if look["colour_mode"] & 2 else [])
    if any(len(c) != len(look["times"]) for c in lists):
        raise ValueError("as many colours as times are needed")
    put("B", len(look["times"]))
    put("%df" % len(look["times"]), look["times"])
    for c in (c for part in lists for c in part):
        put("4B", c)
    offset = 8 + sum(map(len, out))
    fields(m, [("flags", "I"), ("position", "3f"), ("direction", "3f"), ("extent", "3f"), ("cone", "f")])

    def curve(name: str) -> None:
        c = m[name]
        if isinstance(c, dict) != bool(m["flags"] & sum(CURVES[name])):
            raise ValueError("%s: keys and flag bits do not agree" % name)
        if isinstance(c, dict):
            put("B3x", len(c["times"]))
            put("%df" % len(c["times"]), c["times"])
            put("%df" % len(c["times"]), c["values"])
        else:
            put("f", c)

    curve("rate")
    fields(m, [("rate_random", "f"), ("inner", "f")])
    curve("radius")
    curve("speed")
    fields(m, FIXED)
    for bit, name, table in BLOCKS:
        if m["flags"] & bit:
            fields(m[name], table)
    head = e["magic"].encode("latin-1") + struct.pack(">HBB", offset, e["billboard"], e["pad"])
    return head + b"".join(out)


def blend_name(b: int) -> str:
    def factor(i: int, other: str) -> str:
        name = FACTORS[i] if i < 8 else "?%d" % i
        return "GX_BL_" + (name % other if "%" in name else name)
    return "%s, %s" % (factor(b & 15, "DST"), factor(b >> 4, "SRC"))


def depth_name(z: int) -> str:
    return "test %s (GX_%s), write %s" % ("on" if z & 8 else "off", COMPARE[z & 7], "on" if z >> 4 else "off")


def number(v) -> str:
    if isinstance(v, dict):
        return " ".join("%g:%g" % p for p in zip(v["times"], v["values"]))
    return " ".join("%g" % x for x in v) if isinstance(v, list) else "%g" % v


def degrees(a: int) -> str:
    return "%g deg" % round(a * 360 / 65536, 2)


def dump(e: Dict) -> str:
    look, m, f = e["look"], e["motion"], e["motion"]["flags"]
    out = ["version %s, %s" % (e["magic"], "billboard" if e["billboard"] else "oriented quad"), "look"]

    def line(name: str, text: str) -> None:
        out.append("  %-16s %s" % (name, text))

    if not e["billboard"]:
        line("quad", "%s, along the %s" % ("two crossed" if look["bits"] & 2 else "one",
                                           "offset from the emitter" if look["bits"] & 4 else "velocity"))
        line("stretch", number(look["stretch"]))
        line("offset", number(look["offset"]))
    mode = look["colour_mode"]
    line("colour mode", "%d: %s" % (mode, COLOUR_MODES[mode] if mode < 5 else "not handled"))
    line("colour time", "particle life" if look["bits"] & 1 else "loop of %d frames" % look["loop"])
    for i, t in enumerate(look["times"]):
        second = "  second %02X%02X%02X" % tuple(look["second_colours"][i][:3]) if mode & 2 else ""
        line("  %g" % t, "%02X%02X%02X alpha %d" % tuple(look["colours"][i]) + second)
    out.append("motion, flags %06X" % f)
    line("shape", shape(f))
    for name in ("position", "direction", "extent", "cone"):
        line(name, number(m[name]))
    for name in CURVES:
        kind = " (step)" if f & CURVES[name][0] else " (linear)" if f & CURVES[name][1] else ""
        line(name, number(m[name]) + kind)
    line("rate_random", number(m["rate_random"]))
    line("inner", number(m["inner"]))
    for name, _ in FIXED[:-1]:
        text = number(m[name])
        if name in ("spin", "spin_random", "angle_random"):
            text += " (%s)" % degrees(m[name])
        elif name == "blend":
            text = "%02X: %s" % (m[name], blend_name(m[name]))
        elif name == "depth":
            text = "%02X: %s" % (m[name], depth_name(m[name]))
        elif name == "max_speed" and not f & MAX_SPEED:
            text += " (off)"
        elif name == "cycles" and not m[name]:
            text += " (no end)"
        line(name, text)
    for bit, name, table in BLOCKS:
        if f & bit:
            line(name, ", ".join("%s %s" % (k, number(m[name][k])) for k, _ in table if k != "pad"))
    if f & 0x2000:
        line("", "children take the %s" % ("particle's colour" if f & CHILD_COLOUR else "colour above"))
    return "\n".join(out)


def info(e: Dict) -> str:
    m = e["motion"]
    return "%s %s, %s, life %d, cycle %d x %s, %d colours%s" % (
        e["magic"], "billboard" if e["billboard"] else "oriented", shape(m["flags"]),
        m["life"], m["cycle"], m["cycles"] or "endless", len(e["look"]["times"]),
        "".join(", " + name for bit, name, _ in BLOCKS if m["flags"] & bit))


def keys_ok(times: List[float]) -> bool:
    """0 to 1, never back; six files repeat a time, which is a jump or a key that is never reached."""
    return len(times) >= 2 and times[0] == 0 and times[-1] == 1 and all(a <= b for a, b in zip(times, times[1:]))


def problems(data: bytes) -> List[str]:
    """Test the reading of the format on one file; every rule holds for every file on the disc."""
    try:
        e = parse(data)
    except (ValueError, struct.error) as err:
        return [str(err)]
    look, m, f = e["look"], e["motion"], e["motion"]["flags"]
    unit = [m[b]["axis"] for b in ("vortex", "flow") if b in m] + ([m["direction"]] if any(m["direction"]) else [])
    limits = [m[k] for k in ("size_in_end", "size_out_start", "alpha_in_end", "alpha_out_start")]
    floats: List[float] = []

    def collect(v) -> None:
        if isinstance(v, float):
            floats.append(v)
        elif isinstance(v, (dict, list)):
            for x in v.values() if isinstance(v, dict) else v:
                collect(x)

    collect(e)
    rules = {
        "the rebuilt file differs": build(e) == data,
        "draw type is not 0 or 1": e["billboard"] in (0, 1),
        "a padding byte is not 0": not (e["pad"] or m["pad"] or m.get("noise", {}).get("pad", 0) or
                                        any(m.get("children", {}).get("pad", [0]))),
        "a flag bit no code tests": not f & ~KNOWN,
        "a step bit and a linear bit together": all(f & a == 0 or f & b == 0 for a, b in CURVES.values()),
        "colour mode above 4": look["colour_mode"] <= 4,
        "look bits above 7, or quad bits on a billboard": look["bits"] <= (1 if e["billboard"] else 7),
        "key times do not run from 0 to 1": keys_ok(look["times"]) and
        all(keys_ok(m[c]["times"]) for c in CURVES if isinstance(m[c], dict)),
        "a value that is not a sane number": all(x == 0 or 1e-7 < abs(x) < 1e6 for x in floats),
        "a direction or axis is not a unit vector": all(abs(sum(x * x for x in v) - 1) < 1e-3 for v in unit),
        "fade limits not in 0..1 or in the wrong order":
        0 <= limits[0] <= limits[1] <= 1 and 0 <= limits[2] <= limits[3] <= 1,
        "life or cycle not positive": m["life"] > 0 and m["cycle"] > 0,
        "noise map above 5": m.get("noise", {}).get("map", 0) <= 5,
        "blend factor above 7 or depth test above 1F": m["blend"] & 0x88 == 0 and m["depth"] <= 0x1F,
        "child interval 0": m.get("children", {}).get("interval", 1) > 0}
    return [name for name, good in rules.items() if not good]


def find(path: Path) -> List[Path]:
    return sorted(path.rglob("*.pcr")) if path.is_dir() else [path]


def to_text(e: Dict) -> str:
    """JSON with every short list on one line."""
    def fmt(v, pad: str) -> str:
        if isinstance(v, dict) and any(isinstance(x, (dict, list)) for x in v.values()):
            inner = ",\n".join('%s  "%s": %s' % (pad, k, fmt(x, pad + "  ")) for k, x in v.items())
            return "{\n%s\n%s}" % (inner, pad)
        return json.dumps(v)
    return fmt(e, "") + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Decode the game's particle effects (.pcr).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("info", "dump"):
        sub.add_parser(name).add_argument("files", nargs="+", type=Path)
    p = sub.add_parser("json")
    p.add_argument("source", type=Path)
    p.add_argument("out", type=Path)
    p = sub.add_parser("build")
    p.add_argument("source", type=Path)
    p.add_argument("out", type=Path)
    sub.add_parser("check").add_argument("dir", type=Path)
    a = ap.parse_args()

    if a.cmd in ("info", "dump"):
        for f in a.files:
            text = (info if a.cmd == "info" else dump)(parse(f.read_bytes()))
            print("%s: %s" % (f.name, text) if a.cmd == "info" else "%s\n%s" % (f, text))
    elif a.cmd == "json":
        for f in find(a.source):
            out = a.out / f.relative_to(a.source).with_suffix(".json") if a.source.is_dir() else a.out
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(to_text(parse(f.read_bytes())))
    elif a.cmd == "build":
        a.out.write_bytes(build(json.loads(a.source.read_text())))
    else:
        files = find(a.dir)
        bad = 0
        kinds: Counter = Counter()
        for f in files:
            data = f.read_bytes()
            found = problems(data)
            if found:
                bad += 1
                print("%s: %s" % (f, "; ".join(found)))
            else:
                kinds["billboard" if data[6] else "oriented"] += 1
        print("%d files, %d with problems (%s)" % (len(files), bad,
                                                   ", ".join("%d %s" % (n, k) for k, n in sorted(kinds.items()))))
        return 1 if bad or not files else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
