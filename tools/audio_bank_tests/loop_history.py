import sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "formats"))
import aaf as A, aw as W
aaf = A.parse_aaf(Path(sys.argv[1]).read_bytes())
banks = Path(sys.argv[2])
c = collections.Counter(); ex = []
tail = 0; tailw = 0
for ws in aaf["wave_systems"]:
    g = ws["groups"][0]
    data = (banks / g["name"]).read_bytes()
    prev = None
    for w in g["waves"]:
        d = data[w["offset"]:w["offset"] + w["size"]]
        x = W.adpcm4_decode(d)
        h = (w["loop_hist1"], w["loop_hist2"])
        n = w["sample_count"]
        if w["loop"]:
            fs = w["loop_start"] & ~15
            c["looped"] += 1
            c["looped: hist == x[fs-1],x[fs-2]"] += h == ((x[fs - 1], x[fs - 2]) if fs else (0, 0))
            tail += n - w["loop_end"]; tailw += n > w["loop_end"]
            # is loop_end frame's state continuing? compare state at loop end with loop start region
        else:
            c["unlooped"] += 1
            c["unlooped: hist==0"] += h == (0, 0)
            c["unlooped: hist == x[n-1],x[n-2]"] += h == (x[n - 1], x[n - 2])
            c["unlooped: hist == x[N-1],x[N-2] full frames"] += h == (x[-1], x[-2])
            c["unlooped: hist == previous wave's"] += h == prev
            hits = [i for i in range(2, len(x) + 1) if (x[i - 1], x[i - 2]) == h]
            c["unlooped: hist found somewhere"] += bool(hits)
            if h != (0, 0) and len(ex) < 8: ex.append((g["name"], w["wave_id"], n, len(x), h, hits[:4], list(x[:4])))
        prev = h
print(dict(c))
for e in ex: print(e)
print("samples after loop_end:", tail, "in", tailw, "waves")
