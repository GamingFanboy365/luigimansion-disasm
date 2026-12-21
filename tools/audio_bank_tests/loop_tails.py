import sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "formats"))
import aaf as A, aw as W
aaf = A.parse_aaf(Path(sys.argv[1]).read_bytes())
rows = []
for ws, g, w in W.iter_waves(aaf):
    if w["loop"]:
        rows.append((w["sample_count"] - w["loop_end"], g["name"], w["wave_id"], w["loop_start"], w["loop_end"], w["sample_count"], w["sample_rate"]))
rows.sort(reverse=True)
for r in rows[:25]: print(r, "tail %.2fs" % (r[0] / r[6]))
import statistics
print("median tail", statistics.median(r[0] for r in rows), "tails > 1000 samples:", sum(1 for r in rows if r[0] > 1000), " > 0.5 s:", sum(1 for r in rows if r[0] / r[6] > 0.5))
print(sum(r[0] for r in rows if r[0]/r[6] > 0.5))
