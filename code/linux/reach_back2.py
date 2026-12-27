"""Backward trees of known reachable cycles (words/full.json): from every cycle position, predecessors NOT on the cycle
(entry branches), then full backward BFS to depth DMAX. Records per cycle: n, closest, number of entry branches, the
small-hand size at entry positions, max backward depth, depth of the first equal split, and the largest |A|-|B|
imbalance change per backward step. Usage: NPROC=8 python3 reach_back.py DMAX -> reach/back.jsonl"""
import json, ast, os, sys, collections
from multiprocessing import Pool
from cycles import cycle_of
from reach_pred import pred
DMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 10
def go(key):
    a, b, m = ast.literal_eval(key); c = cycle_of(f"{a}/{b}" if m == 0 else f"{b}/{a}", 200000)
    cyc = set(c); n = len(c[0][0]) + len(c[0][1]); half = n // 2
    entries = []
    for i, s in enumerate(c):
        for x in pred(s):
            if x not in cyc: entries.append((i, s, x))
    closest = max(min(len(x), len(y)) for x, y, _ in c)
    # BFS backward from the off-cycle predecessors
    frontier = {x for _, _, x in entries}; seen = set(frontier); depth = 1 if frontier else 0; first_eq = None
    if any(len(x[0]) == half for x in frontier): first_eq = 1
    if any(len(x) == half for x, y, _ in c): first_eq = 0
    while frontier and depth < DMAX:
        nxt = set()
        for s in frontier:
            for x in pred(s):
                if x not in seen and x not in cyc: seen.add(x); nxt.add(x)
        if not nxt: break
        depth += 1; frontier = nxt
        if first_eq is None and any(len(x[0]) == half for x in nxt): first_eq = depth
    entry_small = sorted({min(len(s[0]), len(s[1])) for _, s, _ in entries})
    jsmall = min(min(len(x), len(y)) for x, y, _ in c)
    return dict(key=key, n=n, T=len(c), closest=closest, smallest=jsmall, entries=len(entries),
                entry_positions=len({i for i, _, _ in entries}), entry_small=entry_small, depth=depth,
                exhausted=not frontier or depth < DMAX, first_equal=first_eq, tree=len(seen))
if __name__ == "__main__":
    os.makedirs("reach", exist_ok=True)
    W = json.load(open(os.environ.get("WORDS", "words/full.json"))); jobs = [(lab, r["key"]) for lab, v in W.items() for r in v]
    with Pool(int(os.environ.get("NPROC", "8"))) as p, open(os.environ.get("OUT", "reach/back.jsonl"), "w") as f:
        for (lab, _), r in zip(jobs, p.imap(go, [k for _, k in jobs], chunksize=4)):
            r["label"] = lab; f.write(json.dumps(r) + "\n")
