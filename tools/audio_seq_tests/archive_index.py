"""Sequence archive index: BARC chunk of JaiInit.aaf against JaiArcS.arc and the sound table.

usage: archive_index.py JaiInit.aaf JaiArcS.arc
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
ents = barc["entries"]
check(barc["archive_name"] == Path(sys.argv[2]).name,
      "index names the archive file: '%s'" % barc["archive_name"])
own = [e for e in ents if e["alias"] == 0xFFFF]
# entries with their own data tile the archive file without gap or overlap
pos = 0
tiled = True
for e in sorted(own, key=lambda e: e["offset"]):
    tiled &= e["offset"] == pos
    pos = e["offset"] + e["size"]
check(tiled and pos == len(arc),
      "%d entries with own data tile the archive exactly (0..0x%X, file 0x%X)" % (len(own), pos, len(arc)))
alias = [e for e in ents if e["alias"] != 0xFFFF]
ok = all(e["alias"] < len(ents) and ents[e["alias"]]["alias"] == 0xFFFF for e in alias)
check(ok, "%d alias entries each point at an entry with own data: %s" % (
    len(alias), " ".join("%d->%d" % (e["index"], e["alias"]) for e in alias)))
ok = all(e["offset"] == ents[e["alias"]]["offset"] and e["size"] == ents[e["alias"]]["size"]
         and e["name"] == ents[e["alias"]]["name"] for e in alias)
check(ok, "alias entries repeat name, offset and size of their target")
check(all(e["size"] % 0x20 == 0 and e["offset"] % 0x20 == 0 for e in ents),
      "every offset and size is a multiple of 0x20")
check(all(e["name"].endswith((".bms", ".com")) or len(e["name"]) == 13 for e in ents),
      "names end in .bms/.com or are cut at 13 characters")
check(ents[0]["name"] == "LuigiSe.bms" and all(not e["name"].endswith(".bms") for e in ents[1:]),
      "entry 0 is the only .bms file")
vals = sorted({(e["word10"], e["word14"]) for e in ents})
print("INFO words 0x10/0x14 take the values %s (entry 0: %s)" % (vals, (ents[0]["word10"], ents[0]["word14"])))
check(table is not None, "init file has a sound table (command id 1)")
if table:
    cats = table["categories"]
    check(sum(c["count"] for c in cats) == table["total"],
          "category counts add up to the entry total %d" % table["total"])
    check(0x50 + table["total"] * 0x10 == table["size"],
          "header + 16-byte entries fill the chunk exactly (0x%X)" % table["size"])
    # categories tile the entry array
    spans = sorted((c["first"], c["count"]) for c in cats if c["count"])
    pos = 0
    tiled = True
    for first, count in spans:
        tiled &= first == pos
        pos += count
    check(tiled and pos == table["total"], "categories tile the entry array without gap or overlap")
    check(cats[J.CAT_SEQUENCE]["count"] == barc["count"],
          "sequence category has one entry per archive entry (%d)" % barc["count"])
sys.exit(1 if fails else 0)
