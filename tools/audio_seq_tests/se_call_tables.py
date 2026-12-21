"""Sound-effect sequence (archive entry 0): call tables against the sound table.

usage: se_call_tables.py JaiInit.aaf JaiArcS.arc

Each sound-effect category has a handler in the sequence that reads the
sound's index from port 4 and calls entry [index] of a table of 3-byte
offsets. Proves that there is one table per non-empty category, in category
order, that each table ends exactly where its lowest target starts, and
that every table entry is a subroutine that returns to the handler (one
entry loops forever instead) and never ends the handler track.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "formats"))
import jaiseq as J

fails = 0
def check(ok, text):
    global fails
    print(("PASS " if ok else "FAIL ") + text)
    fails += 0 if ok else 1

aaf, arc, barc, table = J.load(sys.argv[1], sys.argv[2])
data = J.entry_data(barc, arc, 0)
w = J.walk_sequence(data)
tables = J.se_tables(data)
cats = [c for c in range(16) if table["categories"][c]["count"]]
check(len(tables) == len(cats), "%d call tables, %d sound-effect categories with entries" % (len(tables), len(cats)))
users = {}
for pc, ins in w.code.items():
    tg = ins.f.get("target")
    if tg and tg[0] == "table":
        users.setdefault(tg[2], []).append((pc, ins.cmd, ins.f["cond"], tg[1]))
for t, cat in zip(tables, cats):
    n = table["categories"][cat]["count"]
    check(t["ends_at_first_target"], "table @%06X: %d entries end exactly at its lowest target" % (t["offset"], t["count"]))
    check(t["count"] >= n, "table @%06X has %d entries for the %d sounds of category %d%s" % (
        t["offset"], t["count"], n, cat, "" if t["count"] == n else " (%d entries no sound id selects)" % (t["count"] - n)))
    u = users.get(t["offset"], [])
    check(len(u) == 1 and u[0][1] == 0xC4 and u[0][2] == 0 and u[0][3] == 4,
          "table @%06X is used by one unconditional call indexed by register 4" % t["offset"])
    # every entry: following fall-through and both sides of jumps (calls are
    # stepped over), a return is reached and the track never ends
    bad = 0
    noret = []
    for tg in sorted(set(t["targets"])):
        seen, work, rets, ends = set(), [tg], 0, 0
        while work:
            pc = work.pop()
            if pc in seen:
                continue
            seen.add(pc)
            ins = w.code.get(pc)
            if ins is None:
                ends += 1
                continue
            if ins.cmd == 0xC8 and ins.f["target"][0] == "abs":
                work.append(ins.f["target"][1])
            if ins.flow == "ret" or ins.cmd == 0xC6:
                rets += 1
            if ins.flow in ("end", "iret"):
                ends += 1
            if ins.flow == "next":
                work.append(pc + ins.size)
        bad += bool(ends)
        if not rets:
            noret.append("@%06X (entry %d)" % (tg, t["targets"].index(tg)))
    check(bad == 0, "table @%06X: none of the %d distinct targets ends the handler track" % (t["offset"], t["distinct"]))
    check(len(noret) <= 1, "table @%06X: targets that loop instead of returning: %s" % (t["offset"], noret or "none"))
# the handler reads the index: read_port 4 -> r04 right before the call
for off, u in sorted(users.items()):
    pc = u[0][0]
    prev = [i for p, i in w.code.items() if p + i.size == pc]
    ok = bool(prev) and prev[0].name == "read_port" and [a[1] for a in prev[0].args] == [4, 4]
    check(ok, "call through table @%06X at %06X follows 'read_port 4 4'" % (off, pc))
sys.exit(1 if fails else 0)
