"""Loop history test for three frame layouts. Usage: loop_history_variants.py JaiInit.aaf BANKS_DIR"""
import sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "formats"))
import aaf as A, aw as W
NIB = W.ADPCM_NIBBLES; CO = W.ADPCM_COEFS


def dec(d, mode):
    out = []; h1 = h2 = 0
    for p in range(0, len(d) - len(d) % 9, 9):
        hd = d[p]
        if mode == 'B': shift = hd & 15; c1, c2 = CO[hd >> 4]
        else: shift = hd >> 4; c1, c2 = CO[hd & 15]
        for b in d[p + 1:p + 9]:
            for code in ((b & 15, b >> 4) if mode == 'C' else (b >> 4, b & 15)):
                s = (NIB[code] << shift) + ((c1 * h1 + c2 * h2) >> 11)
                s = ((s + 0x8000) & 0xFFFF) - 0x8000
                out.append(s); h2 = h1; h1 = s
    return out


aaf = A.parse_aaf(Path(sys.argv[1]).read_bytes())
c = collections.Counter(); mx = 0
files = {}
for ws, g, w in W.iter_waves(aaf):
    if not w["loop"]: continue
    data = files.setdefault(g["name"], (Path(sys.argv[2]) / g["name"]).read_bytes())
    fs = w["loop_start"] & ~15
    mx = max(mx, w["loop_start"])
    want = (w["loop_hist1"], w["loop_hist2"])
    c["looped"] += 1; c["history non-zero"] += want != (0, 0)
    raw = data[w["offset"]:w["offset"] + fs // 16 * 9]
    for mode, name in (("A", "A: high nibble shift, low nibble coefficient, high code first"),
                       ("B", "B: nibbles of the header swapped"), ("C", "C: low code nibble first")):
        x = dec(raw, mode)
        got = (x[fs - 1], x[fs - 2]) if fs >= 2 else (0, 0)
        c[name] += got == want
for k, v in c.items(): print(v, k)
print("largest loop start", mx)
