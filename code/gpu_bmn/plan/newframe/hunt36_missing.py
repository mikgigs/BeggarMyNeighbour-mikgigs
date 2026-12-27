"""Bank cycles of one rank-blind smallest-hand class at 36 that the FOLLOW hunt did not find (check 2026-12-26).
Usage (project root): hunt36_missing.py OUTFILE CLASS   e.g. hunt36/HHJ.out H-H-J--J-"""
import json, sys, collections, time
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan"); sys.path.insert(0, "gpu_bmn/plan/newframe")
import cycle_bank, map_smallest
out, cls = sys.argv[1], sys.argv[2]
found = set()
for l in open(out):
    if l.startswith("C "):
        x, y = l.split()[1].split("/"); r = cycle_bank.keyinfo(x, y)
        if r: found.add(r[0])
print(f"hunt keys {len(found):,}", flush=True)
miss = []; t0 = time.time(); n = 0
for l in open(cycle_bank.BANK):
    if '"AAAAJJJJKKKKQQQQ"' in l and '"n": 36,' in l:
        e = json.loads(l)
        if e["smallest"] < 3 or e["key"] in found: continue
        w = map_smallest.smallest(e["key"]); n += 1
        if "".join("H" if c in "QKA" else c for c in w) == cls: miss.append((w, e))
        if n % 2000 == 0: print(f"  checked {n:,} other bank cycles, {len(miss)} missing so far, {time.time()-t0:.0f} s", flush=True)
print(f"missing in class {cls}: {len(miss)}")
print("words:", collections.Counter(w for w, e in miss).most_common())
print("sources:", collections.Counter(s.split('/')[0][:40] for w, e in miss for s in e["sources"]).most_common(8))
print("tricks:", collections.Counter(e["tricks"] for w, e in miss).most_common(6), " reach:", collections.Counter(e["reach"] for w, e in miss))
for w, e in miss[:3]: print("  e.g.", w, e["key"], e["tricks"], e["sources"][:2])
