"""Extend the pack/size map (GAPS.md) from current knowledge: growth vectors of every reduced-pack cycle program seen at
2+ sizes (extrapolate_h.job: same court order, blank-run vector v = runs(n2) - runs(n1), applied k = -KMAX..KMAX times,
half steps, all K/A placements), keep loops at that pack's OPEN or UNTRIED sizes, rewind near-even ones to equal deals.
Usage: NPROC=16 python3 extend_maps.py [KMAX] [--count]
Progress: extend/progress.txt; log: extend/report.txt; deals: extend/DEALS_<c>_<ranks>_<n>.txt (verified infinite)."""
import sys, os, json, time, collections, itertools
from multiprocessing import Pool
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from extrapolate_h import job, rew, junctions

KMAX = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 4
# map status: has / proven none / open, same sources as gap_table.py
has, comp = set(), set()
for l in open("results_subsets.tsv"):
    f = l.rstrip("\n").split("\t")
    if f[0] == "c": continue
    k = (int(f[0]), f[1], int(f[2])); comp.add(k)
    if int(f[4]) > 0: has.add(k)
import glob as _g, re as _r
for f in _g.glob("extend/DEALS_*.txt"):
    m = _r.match(r"extend/DEALS_(\d)_(\w+)_(\d+)\.txt", f)
    if m: has.add((int(m.group(1)), m.group(2), int(m.group(3))))
for l in open("hunt_sample.tsv"):
    f = l.rstrip("\n").split("\t")
    if f[0] != "pass" and int(f[6]) > 0: has.add((int(f[1]), f[2], int(f[3])))
def targets(c, S):
    lo = c * len(S) + 2   # at least one blank per hand; reduced packs only (never JQKA)
    return set() if S == "JQKA" else {n for n in range(lo + lo % 2, 53, 2) if (c, S, n) not in has and (c, S, n) not in comp}

W = json.load(open(os.environ.get("WORDS", "words/reduced_all.json")))
packs = collections.defaultdict(lambda: collections.defaultdict(dict))
for lab, v in W.items():
    c, S, n = lab.split("_"); c = int(c)
    for r in v: packs[(c, S)][r["program"]].setdefault(r["n"], r)
plan = []
for (c, S), fam in sorted(packs.items()):
    T = targets(c, S)
    if not T: continue
    jobs = []
    for prog, d in fam.items():
        ns = sorted(d)
        for i in range(len(ns)):
            for j in range(i + 1, len(ns)):
                for p in junctions(d[ns[i]]):
                    for q in junctions(d[ns[j]]): jobs.append((p, q, KMAX))
    if jobs: plan.append(((c, S), sorted(T), jobs))
total = sum(len(j) for _, _, j in plan)
os.makedirs("extend", exist_ok=True)
rep = open("extend/report.txt", "a")
say = lambda s: (print(s, flush=True), rep.write(s + "\n"), rep.flush())
say(f"{time.strftime('%m-%d %H:%M')} KMAX={KMAX}: {len(plan)} packs with open sizes and programs at 2+ sizes, {total} junction pairs")
for (c, S), T, jobs in plan: say(f"   {c}_{S}: {len(jobs)} pairs, target sizes {T}")
if "--count" in sys.argv: sys.exit()
done = 0; t0 = time.time(); found = collections.Counter()
with Pool(int(os.environ.get("NPROC", "16"))) as pool:
    for pi, ((c, S), T, jobs) in enumerate(plan):
        loops = {}
        for res in pool.imap_unordered(job, jobs, chunksize=4):
            done += 1
            for A, B, n, Tt, cl, key in res:
                if n in T: loops.setdefault(key, (A, B, n, Tt, cl))
            if done % 50 == 0 or done == total:
                el = time.time() - t0
                open("extend/progress.txt", "w").write(
                    f"pack {pi + 1}/{len(plan)} ({c}_{S}), pairs {done}/{total} ({100 * done / total:.1f}%), "
                    f"{done / el:.1f} pairs/s, new deals so far {sum(found.values())}, elapsed {el / 60:.1f} min, "
                    f"remaining about {(total - done) / (done / el) / 60:.1f} min\n")
        by = collections.defaultdict(list)
        for key, (A, B, n, Tt, cl) in loops.items(): by[n].append((cl, f"{A}/{B}"))
        line = f"{time.strftime('%H:%M')} {c}_{S}: loops at target sizes {dict((n, len(v)) for n, v in sorted(by.items()))}"
        for n, v in sorted(by.items()):
            half = n // 2
            cand = [p for cl, p in sorted(v, reverse=True) if cl >= half - 9][:80]
            deals = set()
            for good, complete in pool.imap_unordered(rew, [(p, half) for p in cand]): deals.update(good)
            if deals:
                found[(c, S, n)] = len(deals)
                open(f"extend/DEALS_{c}_{S}_{n}.txt", "a").write("".join(d + "\n" for d in sorted(deals)))
                line += f" | n={n}: EQUAL DEALS {len(deals)}"
        say(line)
say(f"{time.strftime('%m-%d %H:%M')} finished: new (pack, size) with equal deals: {dict(found)}")
