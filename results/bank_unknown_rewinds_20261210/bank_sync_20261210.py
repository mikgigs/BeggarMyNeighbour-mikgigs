"""Bank sync with the bank rebuild of 2026-12-10 (code/linux/bank_sync).
Compares gpu_bmn/plan/cycle_bank.jsonl with the export results/cycle_bank/bank_*.txt.gz (key pack n tricks reach):
  - cycles in the export, missing here: added (tricks from the export; smallest/closest by replay, cycle_bank.keyinfo)
  - label differs: unknown -> yes/no/odd taken from the export; a yes/no conflict is NOT changed, only reported
  - cycles here, missing in the export: reported (kept)
Writes cycle_bank.jsonl via a .part file (atomic replace); report in gpu_bmn/plan/bank_sync_20261210.txt.
Usage (project root): python -u gpu_bmn/plan/bank_sync_20261210.py [dry]"""
import glob, gzip, json, os, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
import cycle_bank
J = "gpu_bmn/plan/cycle_bank.jsonl"; EX = "./results/cycle_bank"
REP = "gpu_bmn/plan/bank_sync_20261210.txt"; DRY = len(sys.argv) > 1 and sys.argv[1] == "dry"
t0 = time.time()
def say(m):
    print(f"{time.time() - t0:7.0f} s  {m}", flush=True)

ex = {}
for f in sorted(glob.glob(f"{EX}/bank_*.txt.gz")):
    for l in gzip.open(f, "rt"):
        if l.startswith("#") or not l.strip(): continue
        k, p, n, t, r = l.split()
        ex["".join(sorted(p)) + " " + k] = (int(t) if t.isdigit() else None, r)
    say(f"export {f[-14:]}: {len(ex):,} cycles")
here = {}
for i, l in enumerate(open(J), 1):
    a = l.index('"key": "') + 8; k = l[a:l.index('"', a)]
    a = l.index('"pack": "') + 9; p = l[a:l.index('"', a)]
    a = l.index('"reach": ') + 9; r = l[a:a + 12].split('"')[1] if l[a] == '"' else "unknown"
    here[p + " " + k] = r
    if i % 2000000 == 0: say(f"master {i:,} lines")
say(f"master: {len(here):,} cycles, export {len(ex):,}")
add = [pk for pk in ex if pk not in here]; extra = [pk for pk in here if pk not in ex]
rel, conf = {}, []
for pk, r in here.items():
    if pk in ex and ex[pk][1] != r:
        if r == "unknown" or (r in ("yes", "no") and ex[pk][1] == "odd"): rel[pk] = ex[pk][1]
        elif ex[pk][1] == "unknown": pass   # ours is stronger: keep
        else: conf.append((pk, r, ex[pk][1]))
say(f"to add {len(add):,}, relabel {len(rel):,}, conflicts {len(conf):,}, only here {len(extra):,}")
with open(REP, "w") as o:
    o.write(f"# bank sync 2026-12-10: master {len(here):,}, export {len(ex):,}; add {len(add):,}, relabel {len(rel):,}, conflicts {len(conf):,}, only here {len(extra):,}\n")
    for pk, a, b in conf: o.write(f"CONFLICT {pk} here {a} export {b}\n")
    for pk in extra: o.write(f"ONLY_HERE {pk} {here[pk]}\n")
    for pk, r in rel.items(): o.write(f"RELABEL {pk} {here[pk]} -> {r}\n")
    for pk in add: o.write(f"ADD {pk} {ex[pk][1]}\n")
if DRY: say("dry run, nothing written"); sys.exit(0)
del here
with open(J + ".part", "w") as o:
    for l in open(J):
        if rel:
            a = l.index('"key": "') + 8; k = l[a:l.index('"', a)]
            a = l.index('"pack": "') + 9; p = l[a:l.index('"', a)]
            pk = p + " " + k
            if pk in rel:
                e = json.loads(l); e["reach"] = rel[pk]; e["sources"].append("linux_rebuild_20261210"); l = json.dumps(e) + "\n"
        o.write(l)
    for i, pk in enumerate(add, 1):
        p, k = pk.split(" "); x, y = k.split("/"); r = cycle_bank.keyinfo(x, y)
        o.write(json.dumps(dict(pack=p, n=len(x) + len(y), key=k, tricks=ex[pk][0], smallest=r[2] if r else None,
                                closest=r[3] if r else None, reach=ex[pk][1], sources=["linux_rebuild_20261210"])) + "\n")
        if i % 1000 == 0: say(f"added {i:,}")
os.replace(J + ".part", J)
say(f"written: {sum(1 for _ in open(J)):,} lines")
