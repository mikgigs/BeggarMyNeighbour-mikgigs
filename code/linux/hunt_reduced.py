"""Find infinite equal deals at sizes beyond the complete searches, for packs with reduced ranks, the way the full-pack
cycles were found: grow loops one blank at a time from known cycles (odd sizes as stepping stones), keep the most even
ones, rewind them to equal deals, and replay every deal to a repeated position.

Usage: python3 hunt_reduced.py C RANKS FROM_SIZE TO_SIZE [BEAM]
  seeds are the verified infinite deals in inf/C_RANKS_n.txt for n <= FROM_SIZE (and hunt/C_RANKS_n.txt found earlier)
Writes hunt/C_RANKS_n.txt (verified equal deals) and appends to hunt/report.txt.
"""
import os, sys, time, glob
from multiprocessing import Pool
sys.path.insert(0, "./gpu_bmn")
from cycles import cycle_of, canon, trick

def play_loop(st, maxt=3000):
    seen = {}; seq = []
    while st is not None and st not in seen:
        seen[st] = len(seq); seq.append(st)
        if len(seq) > maxt: return None
        st = trick(*st)
    return None if st is None else seq[seen[st]:]

def closest(c): return max(min(len(a), len(b)) for a, b, _ in c)

def grow_one(args):
    """All loops reached by inserting (d=+1) or removing (d=-1) one blank in one hand of one position."""
    cyc, d = args
    out = {}
    for a, b, m in cyc:
        for hi in (0, 1):
            h = (a, b)[hi]
            if d == 2:
                cands = {h[:i] + "-" + h[i:j] + "-" + h[j:] for i in range(len(h) + 1) for j in range(i, len(h) + 1)}
            elif d > 0:
                cands = {h[:i] + "-" + h[i:] for i in range(len(h) + 1)}
            else:
                cands = {h[:i] + h[i + 1:] for i in range(len(h)) if h[i] == "-"}
            for nh in cands:
                if len(nh) < 2: continue
                st = (nh, b, m) if hi == 0 else (a, nh, m)
                c = play_loop(st)
                if c:
                    out.setdefault(canon(c), c)
        if d == 2:   # one blank in each hand
            for i in range(len(a) + 1):
                for j in range(len(b) + 1):
                    c = play_loop((a[:i] + "-" + a[i:], b[:j] + "-" + b[j:], m))
                    if c: out.setdefault(canon(c), c)
    return out

def rew(args):
    cyc, half = args
    deals, complete = ps.rewind([(a, b, m) for a, b, m in cyc], half, 30)
    good = []
    for d in deals:
        dd = d[:half] + "/" + d[half:]
        if cycle_of(dd, 200000): good.append(dd)
    return good, complete

def main():
    C, R, n0, n1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    beam = int(sys.argv[5]) if len(sys.argv) > 5 else 150
    os.makedirs("hunt", exist_ok=True)
    rep = open("hunt/report.txt", "a")
    say = lambda s: (print(s, flush=True), rep.write(time.strftime("%m-%d %H:%M ") + s + "\n"), rep.flush())
    frontier = {}
    for path in glob.glob(f"inf/{C}_{R}_*.txt") + glob.glob(f"hunt/{C}_{R}_*.txt"):
        n = int(path.rsplit("_", 1)[1].split(".")[0])
        if n > n0 and "inf/" in path: continue
        for line in open(path):
            c = cycle_of(line.strip(), 200000)
            if c: frontier.setdefault(n, {})[canon(c)] = c
    have = sorted(frontier)
    if not have:
        say(f"c={C} {R}: no seeds"); return
    start = max(n for n in have if n <= n0) if any(n <= n0 for n in have) else have[0]
    say(f"c={C} {R}: seeds at sizes {have}, growing from {start} to {n1}, beam {beam}")
    sizes = {n: dict(v) for n, v in frontier.items() if n <= start}
    top = lambda d: sorted(d.values(), key=lambda c: -closest(c))[:beam]
    with Pool(26) as pool:
        for n in range(start + 1, n1 + 1):
            jobs = [(c, 1) for c in top(sizes.get(n - 1, {}))] + [(c, 2) for c in top(sizes.get(n - 2, {}))]
            new = dict(frontier.get(n, {}))
            for res in pool.imap_unordered(grow_one, jobs):
                new.update(res)
            sizes[n] = new
            if not new:
                say(f"  c={C} {R} n={n}: no loop from n-1 or n-2"); continue
            if n % 2 == 0 and n > n0:
                half = n // 2
                cand = [c for c in top(new) if closest(c) >= half - 9][:120]
                deals, cut = set(), 0
                for good, complete in pool.imap_unordered(rew, [(c, half) for c in cand]):
                    deals.update(good); cut += not complete
                if deals:
                    with open(f"hunt/{C}_{R}_{n}.txt", "w") as f:
                        f.write("".join(d + "\n" for d in sorted(deals)))
                say(f"  c={C} {R} n={n}: {len(new)} loops, best closest hand {max(map(closest, new.values()))}, "
                    f"rewound {len(cand)} (cut short {cut}), EQUAL DEALS {len(deals)}")
            else:
                say(f"  c={C} {R} n={n}: {len(new)} loops, best closest hand {max(map(closest, new.values()))}")

if __name__ == "__main__":
    main()
