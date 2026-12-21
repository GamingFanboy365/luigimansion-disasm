"""Byte coverage of WSYS and IBNK chunks: which non-zero bytes does the parser never reach?"""
import sys, struct, collections
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent.parent / "formats"))
import aaf as A
d = open(sys.argv[1], "rb").read()
a = A.parse_aaf(d)
u32 = lambda o: struct.unpack_from(">I", d, o)[0]

def report(name, base, size, marks):
    used = bytearray(size)
    for o, n in marks:
        assert base <= o and o + n <= base + size, (name, hex(o), n)
        used[o - base:o - base + n] = b"\1" * n
    runs = []; i = 0
    while i < size:
        if not used[i]:
            j = i
            while j < size and not used[j]: j += 1
            if any(d[base + i:base + j]): runs.append((base + i, j - i))
            i = j
        else: i += 1
    print(name, "size %X" % size, "parsed bytes", sum(used), "unparsed", size - sum(used), "unparsed non-zero runs", len(runs))
    for o, n in runs[:12]: print("    %05X +%X %s" % (o, n, d[o:o + min(n, 24)].hex()))
    return runs

for ws in a["wave_systems"]:
    b = ws["offset"]; m = [(b, 0x20)]
    winf = ws["winf_offset"]; m.append((winf, 8 + 4 * len(ws["groups"])))
    for g in ws["groups"]:
        m.append((g["offset"], 0x74 + 4 * len(g["waves"])))
        for w in g["waves"]: m.append((w["info_offset"], 0x2C))
    wbct = ws["wbct_offset"]; m.append((wbct, 0xC + 4 * len(ws["scenes"])))
    for s in ws["scenes"]:
        m.append((s["offset"], 0x18 + 4 * len(s["dependencies"])))
        for k, off in (("cdf", 0xC), ("cex", 0x10), ("cst", 0x14)):
            lo = b + u32(s["offset"] + off)
            m.append((lo, 8 + 4 * len(s[k])))
            for e in s[k]: m.append((e["entry_offset"], 0x38))
    report("WSYS id %d" % ws["id"], b, ws["list_size"], m)

envs = collections.Counter()
for bank in a["banks"]:
    b = bank["offset"]; m = [(b, 0x20), (b + 0x20, 0x3C4)]
    def vel(v): m.append((v["offset"], 0x10))
    def osc(o):
        if o is None: return
        m.append((o["offset"], 0x18))
        for key in ("attack", "release"):
            if o[key] is not None:
                m.append((b + o[key + "_offset"], 6 * len(o[key])))
                envs[tuple(map(tuple, o[key]))] += 1
    def eff(e, n):
        if e is not None: m.append((e["offset"], n))
    for inst in bank["instruments"].values():
        m.append((inst["offset"], 0x2C + 4 * len(inst["key_regions"])))
        for o in inst["oscillators"]: osc(o)
        for e in inst["random_effects"]: eff(e, 0xC)
        for e in inst["sense_effects"]: eff(e, 0xC)
        for k in inst["key_regions"]:
            m.append((k["offset"], 8 + 4 * len(k["velocity_regions"])))
            for v in k["velocity_regions"]: vel(v)
    for perc in bank["percussion"].values():
        m.append((perc["offset"], 0x408))
        for e in perc["keys"].values():
            m.append((e["offset"], 0x14 + 4 * len(e["velocity_regions"])))
            for r in e["random_effects"]: eff(r, 0xC)
            for v in e["velocity_regions"]: vel(v)
    runs = report("IBNK id %d" % bank["id"], b, bank["list_size"], m)
    # PER2 bytes 4..0x87
    for p, perc in bank["percussion"].items():
        print("    PER2 prog", p, "bytes 4..0x88:", d[perc["offset"] + 4:perc["offset"] + 0x88].hex()[:80], "nonzero" if any(d[perc["offset"] + 4:perc["offset"] + 0x88]) else "all zero")
print("distinct envelope tables", len(envs)); 
for e, n in envs.most_common(5): print("   ", n, e)
