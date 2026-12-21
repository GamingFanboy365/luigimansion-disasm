"""Hypothesis tests for the wave bank codec. Usage: tests.py JaiInit.aaf BANKS_DIR"""
import sys, collections, struct
from array import array
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "formats"))
import aaf as A, aw as W

aaf = A.parse_aaf(Path(sys.argv[1]).read_bytes())
banks = Path(sys.argv[2])
files = {}
waves = []
for ws, g, info in W.iter_waves(aaf):
    if g["name"] not in files:
        files[g["name"]] = (banks / g["name"]).read_bytes()
    waves.append((ws, g, info, files[g["name"]][info["offset"]:info["offset"] + info["size"]]))
print("waves", len(waves))

# T1 sizes
c = collections.Counter()
for ws, g, info, d in waves:
    n = info["size"]
    c["size%9==0"] += n % 9 == 0
    fr = n // 9
    c["count<=frames*16"] += info["sample_count"] <= fr * 16
    c["count>(frames-1)*16"] += info["sample_count"] > (fr - 1) * 16
    c["offset%32==0"] += info["offset"] % 32 == 0
    if info["loop"]:
        c["looped"] += 1
        c["loop_start%16==0"] += info["loop_start"] % 16 == 0
        c["loop_end%16==0"] += info["loop_end"] % 16 == 0
        c["loop_end==count"] += info["loop_end"] == info["sample_count"]
        c["loop_end<=count"] += info["loop_end"] <= info["sample_count"]
        c["loop_start<loop_end"] += info["loop_start"] < info["loop_end"]
        c["flag==FFFFFFFF"] += info["loop_flag"] == 0xFFFFFFFF
    else:
        c["unlooped"] += 1
        c["unlooped: start==0"] += info["loop_start"] == 0
        c["unlooped: end==count"] += info["loop_end"] == info["sample_count"]
        c["unlooped: hist==0"] += info["loop_hist1"] == 0 and info["loop_hist2"] == 0
        c["unlooped: loop_end==0"] += info["loop_end"] == 0
print("T1", dict(c))
diff = collections.Counter(info["size"] // 9 * 16 - info["sample_count"] for ws, g, info, d in waves)
print("T1 frames*16 - sample_count:", sorted(diff.items()))

# T2 header nibble statistics
hi = collections.Counter(); lo = collections.Counter()
for ws, g, info, d in waves:
    for p in range(0, len(d) - 8, 9):
        hi[d[p] >> 4] += 1; lo[d[p] & 15] += 1
tot = sum(hi.values())
print("T2 frames", tot)
print("T2 high nibble:", [hi[i] for i in range(16)])
print("T2 low nibble: ", [lo[i] for i in range(16)])

NIB = W.ADPCM_NIBBLES; CO = W.ADPCM_COEFS
def dec(d, mode):
    """mode: 'A' hi=shift lo=coef hi-nibble-first; 'B' hi=coef lo=shift; 'C' like A, low nibble first.
    returns samples (unclamped python ints, wrapped like extsh) and overflow count"""
    out = []; h1 = h2 = 0; ovf = 0
    for p in range(0, len(d) - len(d) % 9, 9):
        hd = d[p]
        if mode == 'B': shift = hd & 15; c1, c2 = CO[hd >> 4]
        else: shift = hd >> 4; c1, c2 = CO[hd & 15]
        for b in d[p + 1:p + 9]:
            for code in ((b & 15, b >> 4) if mode == 'C' else (b >> 4, b & 15)):
                s = (NIB[code] << shift) + ((c1 * h1 + c2 * h2) >> 11)
                if not -32768 <= s <= 32767:
                    ovf += 1
                    s = ((s + 0x8000) & 0xFFFF) - 0x8000
                out.append(s); h2 = h1; h1 = s
    return out, ovf

def rough(x):
    """sum of squared first differences / sum of squares"""
    e = sum(v * v for v in x) or 1
    dd = sum((x[i] - x[i - 1]) ** 2 for i in range(1, len(x)))
    return dd / e

# T3 smoothness on a sample of waves (every 8th) for the ADPCM variants and PCM readings
agg = collections.defaultdict(lambda: [0.0, 0, 0])
sel = waves[::8]
for ws, g, info, d in sel:
    for mode in "ABC":
        x, ovf = dec(d, mode)
        agg[mode][0] += rough(x); agg[mode][1] += 1; agg[mode][2] += ovf
    x = [b - 256 if b > 127 else b for b in d]
    agg["pcm8 signed"][0] += rough(x); agg["pcm8 signed"][1] += 1
    x = [b - 128 for b in d]
    agg["pcm8 unsigned"][0] += rough(x); agg["pcm8 unsigned"][1] += 1
    n = len(d) // 2
    x = list(struct.unpack(">%dh" % n, d[:n * 2]))
    agg["pcm16 BE"][0] += rough(x); agg["pcm16 BE"][1] += 1
    x = list(struct.unpack("<%dh" % n, d[:n * 2]))
    agg["pcm16 LE"][0] += rough(x); agg["pcm16 LE"][1] += 1
print("T3 mean roughness (sum d^2 / sum x^2) over", len(sel), "waves; lower is smoother; overflow count")
for k, (s, n, o) in agg.items():
    print("   %-14s %.4f  overflows %d" % (k, s / n, o))

# T4 loop history, and overflow count on all waves with mode A
match = collections.Counter(); ovf_total = 0; ovf_waves = 0
bad = []
for ws, g, info, d in waves:
    x, ovf = dec(d, 'A')
    ovf_total += ovf; ovf_waves += ovf > 0
    assert list(W.adpcm4_decode(d)) == x or ovf
    if info["loop"]:
        ls = info["loop_start"]
        h1 = x[ls - 1] if ls >= 1 else 0
        h2 = x[ls - 2] if ls >= 2 else 0
        ok = (h1, h2) == (info["loop_hist1"], info["loop_hist2"])
        match["A hist1=x[ls-1],hist2=x[ls-2]"] += ok
        match["A swapped"] += (h2, h1) == (info["loop_hist1"], info["loop_hist2"])
        match["looped"] += 1
        match["loop_start==0"] += ls == 0
        match["hist nonzero"] += (info["loop_hist1"], info["loop_hist2"]) != (0, 0)
        if not ok: bad.append((g["name"], info["wave_id"], ls, h1, h2, info["loop_hist1"], info["loop_hist2"]))
        for mode in "BC":
            y, _ = dec(d[: (ls // 16 + 1) * 9], mode)
            match[mode + " hist match"] += (y[ls - 1] if ls else 0, y[ls - 2] if ls > 1 else 0) == (info["loop_hist1"], info["loop_hist2"])
print("T4", dict(match))
print("T4 mismatches", bad[:10])
print("overflow: %d samples in %d waves (mode A, all waves)" % (ovf_total, ovf_waves))

# T5 gaps are zero
for name, data in files.items():
    grp = [g for ws, g, info in W.iter_waves(aaf) if g["name"] == name][0]
    cov = W.coverage(grp, len(data))
    nz = sum(1 for s, e in cov["gaps"] if any(data[s:e]))
    print("T5", name, "gaps", len(cov["gaps"]), "max gap", max(e - s for s, e in cov["gaps"]), "non-zero gaps", nz, "uncovered", cov["uncovered"], "overlaps", cov["overlaps"])
