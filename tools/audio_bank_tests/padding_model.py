import sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "formats"))
import aaf as A, aw as W
aaf = A.parse_aaf(Path(sys.argv[1]).read_bytes())
banks = Path(sys.argv[2])
for ws in aaf["wave_systems"]:
    g = ws["groups"][0]
    data = (banks / g["name"]).read_bytes()
    wl = g["waves"]
    c = collections.Counter()
    hw = b""   # high-water buffer model: buffer keeps bytes of earlier waves
    buf = bytearray()
    unexplained = []
    for i, w in enumerate(wl):
        d = data[w["offset"]:w["offset"] + w["size"]]
        e = w["offset"] + w["size"]
        nxt = wl[i + 1]["offset"] if i + 1 < len(wl) else len(data)
        gap = data[e:nxt]
        # model: a single reused buffer; wave written at 0, old bytes beyond remain
        buf[:len(d)] = d
        if len(buf) < len(d) + len(gap):
            buf.extend(bytes(len(d) + len(gap) - len(buf)))
        model = bytes(buf[len(d):len(d) + len(gap)])
        if not gap: c["nogap"] += 1; continue
        c["gaps"] += 1
        if not any(gap): c["zero"] += 1
        if gap == model: c["model match"] += 1
        else:
            c["model mismatch"] += 1
            unexplained.append((i, w["wave_id"], gap.hex(), model.hex()))
        # the padded bytes are part of the buffer too (written out), keep them
    print(g["name"], dict(c))
    for u in unexplained[:5]: print("   ", u)
