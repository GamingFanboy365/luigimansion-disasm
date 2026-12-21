"""Banks and programs the sequences select, against the instrument banks of JaiInit.aaf.

usage: program_refs.py JaiInit.aaf JaiArcS.arc [folder with aaf.py]

Needs tools/formats/aaf.py (the bank parser). Register 6 of a track holds
bank id (high byte) and program (low byte). Proves that every bank id and
program a note command can play with exists (one known exception, Mario.com,
is reported), and lists bank contents no sequence selects.
"""
import sys
from collections import defaultdict
from pathlib import Path
here = Path(__file__).resolve().parent.parent / "formats"
sys.path.insert(0, str(here))
if len(sys.argv) > 3:
    sys.path.insert(0, sys.argv[3])
import jaiseq as J
try:
    import aaf as A
except ImportError:
    print("SKIP aaf.py not found (pass its folder as third argument)")
    sys.exit(0)

fails = 0
def check(ok, text):
    global fails
    print(("PASS " if ok else "FAIL ") + text)
    fails += 0 if ok else 1

raw, arc, barc, table = J.load(sys.argv[1], sys.argv[2])
banks = {b["id"]: b for b in A.parse_aaf(raw)["banks"]}
used = defaultdict(set)          # bank id -> programs
users = defaultdict(set)
unknown_notes = 0
for e in J.distinct_entries(barc):
    w = J.walk_sequence(arc[e["offset"]:e["offset"] + e["size"]])
    for (bank, prog), n in J.trace_programs(w).items():
        if bank is None or prog is None:
            unknown_notes += n
            continue
        used[bank].add(prog)
        users[(bank, prog)].add(e["index"])
check(set(used) <= set(banks), "bank ids selected %s all exist (banks in the init file: %s)" % (
    sorted(used), sorted(banks)))
check(unknown_notes == 0, "no note command plays with a bank or program taken from a register (%d)" % unknown_notes)
missing = defaultdict(set)       # entry index -> (bank, program) without a bank entry
for bid, progs in sorted(used.items()):
    b = banks.get(bid)
    if b is None:
        continue
    for p in sorted(progs):
        if p >= 240:
            continue             # plain oscillator, no bank entry
        if p not in b["instruments"] and p not in b["percussion"]:
            for who in users[(bid, p)]:
                missing[who].add((bid, p))
names = {e["index"]: e["name"] for e in barc["entries"]}
check(set(missing) <= {5}, "every selected program below 240 has an entry in its bank, in all sequences except: %s"
      % ([names[i] for i in sorted(missing)] or "none"))
for i in sorted(missing):
    print("INFO %s (entry %d) selects programs its bank does not define (bank, program): %s" % (
        names[i], i, sorted(missing[i])))
music = defaultdict(set)
for (bid, p), who in users.items():
    if who - {0}:
        music[bid].add(p)
for bid, b in sorted(banks.items()):
    have = set(b["instruments"]) | set(b["percussion"])
    unused = sorted(have - used.get(bid, set()))
    print("INFO bank id %d: %d programs defined, %d selected by sequences (%d by music), never selected: %s" % (
        bid, len(have), len(have & used.get(bid, set())), len(have & music.get(bid, set())),
        " ".join(map(str, unused)) or "-"))
osc = sorted((b, p) for b in used for p in used[b] if p >= 240)
print("INFO programs 240 and above selected (bank, program): %s" % osc)
sys.exit(1 if fails else 0)
