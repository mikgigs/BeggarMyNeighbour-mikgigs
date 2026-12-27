"""Elastic test: resize blank runs in positions of known c=3 cycles, see which pack sizes still loop."""
import sys, re, itertools
from collections import defaultdict
from multiprocessing import Pool
sys.path.insert(0, ".")
from cycles import cycle_of, canon, trick

def play_loop(a, b, m, maxt=4000):
    st = (a, b, m); seen = {}; seq = []
    while st is not None and st not in seen:
        seen[st] = len(seq); seq.append(st)
        if len(seq) > maxt: return None
        st = trick(*st)
    if st is None: return None
    return seq[seen[st]:]

def runs(h):
    return [(m.start(), m.end()) for m in re.finditer(r"-+", h)]

def resize(h, r, d):
    s, e = r
    L = e - s + d
    if L < 1: return None
    return h[:s] + "-" * L + h[e:]

def variants(pos, deltas, pairs):
    a, b, m = pos
    hands = [a, b]
    out = []
    for hi in (0, 1):
        h = hands[hi]; rs = runs(h)
        for r in rs:
            for d in deltas:
                nh = resize(h, r, d)
                if nh: out.append((hi, nh, None))
        if pairs:
            for r1, r2 in itertools.combinations(rs, 2):
                for d1 in range(-pairs, pairs + 1):
                    for d2 in range(-pairs, pairs + 1):
                        if d1 == 0 or d2 == 0: continue
                        # apply later run first so indices stay valid
                        nh = resize(h, r2, d2)
                        if nh is None: continue
                        nh = resize(nh, r1, d1)
                        if nh: out.append((hi, nh, None))
    res = []
    for hi, nh, _ in out:
        na, nb = (nh, b) if hi == 0 else (a, nh)
        res.append((na, nb, m))
    return res

def work(args):
    pos, deltas, pairs, targets = args
    hits = []
    for na, nb, m in variants(pos, deltas, pairs):
        n = len(na) + len(nb)
        if n not in targets: continue
        cyc = play_loop(na, nb, m)
        if cyc:
            closest = max(min(len(x), len(y)) for x, y, _ in cyc)
            hits.append((n, len(cyc), closest, canon(cyc)))
    return hits

if __name__ == "__main__":
    src, pairs = sys.argv[1], int(sys.argv[2])
    targets = set(int(x) for x in sys.argv[3].split(","))
    cycles = {}
    for line in open(src):
        n, d = line.split()
        c = cycle_of(d)
        cycles.setdefault(canon(c), c)
    positions = [p for c in cycles.values() for p in c]
    print(len(cycles), "source cycles,", len(positions), "positions", flush=True)
    deltas = [d for d in range(-12, 13) if d]
    found = defaultdict(dict)
    with Pool() as pool:
        for hits in pool.imap_unordered(work, [(p, deltas, pairs, targets) for p in positions], chunksize=4):
            for n, L, cl, k in hits:
                found[n][k] = (L, cl)
    for n in sorted(found):
        cl = defaultdict(int)
        for L, c in found[n].values(): cl[(L, c)] += 1
        best = max(c for L, c in found[n].values())
        print(f"n={n}: {len(found[n])} distinct cycles, best closest hand={best}, (len,closest):count", dict(sorted(cl.items(), key=lambda t: -t[0][1])[:12]))
    import pickle
    pickle.dump({n: dict(v) for n, v in found.items()}, open(f"elastic_{pairs}.pkl", "wb"))
