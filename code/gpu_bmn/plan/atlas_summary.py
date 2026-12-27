"""Summary of a C++ atlas directory (gpu_bmn/atlas.exe): cycles per size, and which are reachable.

Reachable at even n: the cycle is in ALL_INFINITE_DECKS_MASTER.txt (complete equal-deal searches) or entered from
an equal deal (checked directly here by playing all equal deals is too slow, so the master is used when the
pack's equal-deal search is complete). Odd n: no equal deals; each cycle is tested from the nearest splits.
Usage: python gpu_bmn/plan/atlas_summary.py DIR COURTS_PER_RANK [NEAR_SAMPLES]
"""
import collections, glob, os, random, re, sys
sys.path.insert(0, os.path.abspath("gpu_bmn"))
import process_skeleton as ps

d, c = sys.argv[1], sys.argv[2]
cyc = collections.defaultdict(list); done = collections.Counter(); chunks = collections.Counter()
for f in glob.glob(f"{d}/n*_c*.txt"):
    n = int(re.match(r"n(\d+)_c", os.path.basename(f)).group(1)); chunks[n] += 1
    for l in open(f):
        if l.startswith("#") or not l.strip():
            continue
        k, T, mn, mx = l.split(); cyc[n].append((k, int(T), int(mn), int(mx)))
for f in glob.glob(f"{d}/n*_c*.done"):
    done[int(re.match(r"n(\d+)_c", os.path.basename(f)).group(1))] += 1
master = collections.defaultdict(set)
for l in open("ALL_INFINITE_DECKS_MASTER.txt"):
    w = l.split()
    if len(w) > 3 and w[0] == c:
        x, y = w[3].split("/"); st = ps.loop_of((x, y, 0))
        if st:
            master[int(w[1])].add("/".join(min(((a, b) if p == 0 else (b, a)) for a, b, p in st)))
print(f"{'n':>3} {'chunks':>7} {'cycles':>6} {'in master':>9} {'not in master':>13}  tricks (count)  smallest hand (count)")
for n in sorted(chunks):
    v = cyc[n]; km = {k for k, *_ in v}
    inm = len(km & master[n]); miss = len(master[n] - km)
    tr = sorted(collections.Counter(T for _, T, _, _ in v).items())
    sm = sorted(collections.Counter(mn for _, _, mn, _ in v).items())
    print(f"{n:>3} {done[n]:>3}/{chunks[n]:<3} {len(v):>6} {inm:>9} {len(v) - inm:>13}  {tr}  {sm}"
          + (f"   MASTER CYCLES MISSING: {miss}" if miss else ""))
