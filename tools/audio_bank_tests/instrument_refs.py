import sys, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "formats"))
import aaf as A, aw as W
aaf = A.parse_aaf(Path(sys.argv[1]).read_bytes())
refs = W.referenced_waves(aaf)
print("id maps", A.id_maps(aaf))
for ws in aaf["wave_systems"]:
    ids = [w["wave_id"] for w in ws["groups"][0]["waves"]]
    print("wsys", ws["index"], "id", ws["id"], "waves", len(ids), "unique ids", len(set(ids)), "id range", min(ids), max(ids),
          "referenced", sum(1 for i in ids if (ws["index"], i) in refs),
          "dangling refs", sorted(k[1] for k in refs if k[0] == ws["index"] and k[1] not in set(ids))[:10])
    sc = ws["scenes"][0]
    print("   scene link_flag", sc["link_flag"], "deps", sc["dependencies"], "cdf", len(sc["cdf"]), "cex", len(sc["cex"]), "cst", len(sc["cst"]), "cdf scene fields", set(e["scene"] for e in sc["cdf"]))
    by = collections.Counter()
    for i in ids:
        for r in refs.get((ws["index"], i), []): by[r["bank_id"]] += 1
    print("   refs by bank id", dict(by))
unres = collections.Counter()
for b in aaf["banks"]:
    for r in A.bank_wave_refs(b):
        if A.resolve_wave_system(aaf, b, r["wave_system"]) is None: unres[(b["id"], r["wave_system"])] += 1
print("unresolved", dict(unres))
# instrument field statistics
st = collections.defaultdict(collections.Counter)
for b in aaf["banks"]:
    for p, inst in b["instruments"].items():
        st["tag"][inst["tag"]] += 1
        st["flags"][hex(inst["flags"])] += 1
        st["volume"][inst["volume"]] += 1
        st["pitch"][inst["pitch"]] += 1
        st["nkeys"][len(inst["key_regions"])] += 1
        for i in range(2):
            o = inst["oscillators"][i]
            st["osc%d" % i][None if o is None else (o["target"], o["rate"], o["scale"], o["bias"], bool(o["attack"]), bool(o["release"]))] += 1
            r = inst["random_effects"][i]; st["rand%d" % i][None if r is None else r["target"]] += 1
            s = inst["sense_effects"][i]; st["sense%d" % i][None if s is None else (s["target"], s["source"], s["centre"])] += 1
        for k in inst["key_regions"]:
            st["nvel"][len(k["velocity_regions"])] += 1
            st["maxkey"][k["max_key"]] += 1
            for v in k["velocity_regions"]:
                st["maxvel"][v["max_velocity"]] += 1; st["vvol"][v["volume"]] += 1; st["vpitch"][v["pitch"]] += 1
    for p, perc in b["percussion"].items():
        st["perc"][(b["id"], p, len(perc["keys"]))] += 1
        for k, e in perc["keys"].items():
            st["pvol"][e["volume"]] += 1; st["ppitch"][e["pitch"]] += 1; st["ppan"][e["pan"]] += 1; st["prel"][e["release"]] += 1
            st["pnvel"][len(e["velocity_regions"])] += 1
            st["prand"][tuple(None if r is None else r["target"] for r in e["random_effects"])] += 1
for k, v in st.items():
    print(k, dict(v) if len(v) <= 14 else "%d distinct, top %s" % (len(v), v.most_common(6)))
# an example instrument
import json
print(json.dumps(aaf["banks"][0]["instruments"][0], indent=None)[:1500])
