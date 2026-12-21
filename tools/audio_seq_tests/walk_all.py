"""Walk every sequence of the archive: decoding problems and byte coverage.

usage: walk_all.py JaiInit.aaf JaiArcS.arc

Proves that every byte the walk reaches decodes with the command table of
jaiseq.py, and that the bytes it does not reach are zero padding, end/return
commands behind unconditional jumps, or code nothing refers to.
"""
import sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "formats"))
import jaiseq as J

fails = 0
def check(ok, text):
    global fails
    print(("PASS " if ok else "FAIL ") + text)
    fails += 0 if ok else 1

aaf, arc, barc, table = J.load(sys.argv[1], sys.argv[2])
tot = Counter()
unknown = past = bad = unresolved = undecoded = 0
overlap_entries = []
sum_ok = True
for e in J.distinct_entries(barc):
    r = J.check_entry(arc[e["offset"]:e["offset"] + e["size"]])
    unknown += len(r["unknown"])
    past += len(r["past_end"])
    bad += len(r["bad_targets"])
    unresolved += len(r["unresolved"])
    undecoded += r["by_kind"]["undecoded"]
    if r["overlaps"]:
        overlap_entries.append((e["name"], ["%X" % x for x in r["overlaps"]]))
    sum_ok &= r["code"] + r["table"] + r["data"] + r["padding"] + r["unreached"] == r["size"]
    for k in ("size", "code", "table", "data", "padding", "unreached"):
        tot[k] += r[k]
    for k, v in r["by_kind"].items():
        tot["u_" + k] += v
    tot["n"] += 1
    tot["cmds"] += len(r["walk"].code)
    tot["dyn"] += sum(1 for i in r["walk"].code.values() if i.name == "cmd_from_reg")
check(tot["n"] == len(J.distinct_entries(barc)) > 0, "all %d sequences walked" % tot["n"])
check(unknown == 0, "no unknown command reached (%d)" % unknown)
check(past == 0, "no command runs past the end of its file (%d)" % past)
check(bad == 0, "no track, call, jump or table target lies outside its file (%d)" % bad)
check(unresolved == 0, "no call or jump takes its target from a register (%d)" % unresolved)
check(tot["dyn"] == 0, "no command number is read from a register (B8..BF)")
check(sum_ok, "per file: commands + tables + data + end padding + unreached = size")
check(undecoded == 0, "every unreached range decodes as commands or is zero (%d bytes do not)" % undecoded)
print("INFO bytes: total %d, commands %d (%d commands), call tables %d, referenced data %d, "
      "zero padding at ends %d, unreached %d" % (tot["size"], tot["code"], tot["cmds"], tot["table"],
                                                  tot["data"], tot["padding"], tot["unreached"]))
print("INFO unreached: end/return commands %d, other commands %d, zero %d, undecoded %d" % (
    tot["u_terminators"], tot["u_commands"], tot["u_zero"], tot["u_undecoded"]))
check(len(overlap_entries) <= 1, "commands decoded inside another command occur in at most one file: %s"
      % overlap_entries)
sys.exit(1 if fails else 0)
