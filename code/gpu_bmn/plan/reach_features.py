"""What makes a cycle reachable? Compares cycles that reach an equal deal with those that do not, on features of the cycle and of its
backward tree. Labelled data: new cycles from trace_equations.py at 4 courts 38 and 52 cards, plus the known 52-card cycles.
One thread, live log every 20 s, memory limit, 20 s per cycle. Run from the project root: reach_features.py OUT"""
import collections, os, statistics, sys, time
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from cycle_surgery import key
from trace_equations import rss_mb

MAX_MB, MAX_S, MAX_STATES = 4000, 20, 300000
PER_SIZE = 2500


def features(st, n):
    half = n // 2; on = set(st); L = len(st); sizes = [min(len(a), len(b)) for a, b, _ in st]
    entries = sum(1 for s in st for x in ps.predecessors(s) if x not in on)
    frontier, seen = set(st), set(st); depth = 0; best = max(sizes); equal_at = None; t0 = time.time(); widest = 0
    if max(sizes) == half: equal_at = 0
    while frontier and time.time() - t0 < MAX_S and len(seen) < MAX_STATES:
        nxt = set()
        for s in frontier:
            for x in ps.predecessors(s):
                if x not in seen:
                    seen.add(x); nxt.add(x)
        frontier = nxt
        if frontier:
            depth += 1; widest = max(widest, len(frontier))
            m = max(min(len(x[0]), len(x[1])) for x in frontier); best = max(best, m)
            if m == half and equal_at is None: equal_at = depth
    close = max(sizes)
    near = sum(1 for s in sizes if s >= close - 1)
    return {"label": equal_at is not None, "L": L, "closest": close, "gap": half - close, "positions near closest": near, "share near closest": near / L,
            "mean small hand": sum(sizes) / L, "entries": entries, "entries per position": entries / L, "tree size": len(seen) - L, "tree depth": depth,
            "widest level": widest, "best balance in tree": best, "balance gained by tree": best - close, "complete": not frontier, "equal_at": equal_at}


def auc(pos, neg):
    """chance that a reachable cycle has a larger value than an unreachable one (0.5 = no information)"""
    all_v = sorted((v, i) for i, v in enumerate(pos + neg)); ranks = {}; j = 0
    while j < len(all_v):
        k = j
        while k + 1 < len(all_v) and all_v[k + 1][0] == all_v[j][0]: k += 1
        for m in range(j, k + 1): ranks[all_v[m][1]] = (j + k) / 2 + 1
        j = k + 1
    rp = sum(ranks[i] for i in range(len(pos)))
    return (rp - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def main():
    out = sys.argv[1]; rows = collections.defaultdict(list); items = []
    seen_by = collections.Counter()
    for l in open("gpu_bmn/plan/trace_new_cycles.txt"):
        w = l.split()
        if len(w) == 7 and w[0] == "4" and w[1] in ("38", "52") and seen_by[w[1]] < PER_SIZE:
            seen_by[w[1]] += 1; items.append((int(w[1]), w[4], int(w[5])))
    known = {}
    for l in open("ALL_INFINITE_DECKS_MASTER.txt", errors="replace"):
        p = l.split()
        if len(p) >= 4 and p[0] == "4" and p[1] == "52":
            x, y = p[3].split("/"); st = ps.loop_of((x, y, 0))
            if st: known.setdefault(key(st), st)
    print(time.strftime("%H:%M:%S"), f"{len(items)} cycles from the equations, {len(known)} known 52-card cycles", flush=True)
    t0 = last = time.time(); total = len(items) + len(known); done = 0
    def add(n, st, src):
        f = features(st, n); f["source"] = src; rows[n].append(f)
    for n, deck, m in items:
        a, b = deck.split("/"); st = ps.loop_of((a, b, m))
        if st: add(n, st, "equations")
        done += 1
        if time.time() - last >= 20:
            last = time.time(); print(time.strftime("%H:%M:%S"), f"{done} of {total}, {last - t0:.0f} s, labelled reachable {sum(r['label'] for v in rows.values() for r in v)}, memory {rss_mb():.0f} MB", flush=True)
            if rss_mb() > MAX_MB: print("STOPPED: memory limit", flush=True); break
    for st in known.values():
        add(52, st, "known"); done += 1
    with open(out, "w") as f:
        for n in sorted(rows):
            for r in rows[n]: f.write(f"{n} {r}\n")
    for n in sorted(rows):
        pos = [r for r in rows[n] if r["label"]]; neg = [r for r in rows[n] if not r["label"]]
        print(f"\nsize {n}: reachable {len(pos)}, unreachable {len(neg)}, incomplete trees {sum(not r['complete'] for r in rows[n])}", flush=True)
        if not pos or not neg: continue
        print(f"{'feature':26}{'reachable median':>18}{'unreachable median':>20}{'AUC':>8}")
        for k in ("L", "closest", "gap", "positions near closest", "share near closest", "mean small hand", "entries", "entries per position", "tree size", "tree depth", "widest level", "best balance in tree", "balance gained by tree"):
            a = [float(r[k]) for r in pos]; b = [float(r[k]) for r in neg]
            print(f"{k:26}{statistics.median(a):18.2f}{statistics.median(b):20.2f}{auc(a, b):8.3f}", flush=True)
        c = collections.Counter(r["closest"] for r in pos); d = collections.Counter(r["closest"] for r in neg)
        print("by closest hand (reachable/unreachable):", [(h, c[h], d[h]) for h in sorted(set(c) | set(d))], flush=True)
        print("first equal deal at backward depth:", sorted(collections.Counter(r["equal_at"] for r in pos).items()), flush=True)
    print("FINISHED", flush=True)


if __name__ == "__main__":
    main()
