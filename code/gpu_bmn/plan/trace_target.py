"""Targeted use of the trace equations (2026-11-09): from each known cycle with 4 courts at 40-52 cards, walk the integer solutions
best-first toward 52 cards and near-equal hands, and rewind the 52-card cycles whose closest hand is at least n/2 - 8. Largest sources
first. Live log every 20 s, memory limit, 5 s per source, and a restart skips the sources already done. Equal deals are verified by
replay and compared with the master file. Run from the project root: trace_target.py OUT DONE"""
import collections, heapq, os, sys, time
import numpy as np
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from cycle_surgery import key
from trace_equations import E, PEN, const, segments, nullspace, reduce_basis, build, fp, rss_mb

TARGET, SOURCE_MIN, MAX_DECKS = 52, 40, 3000
MAX_SECONDS, MAX_MB, MAX_VISIT, MAX_REWIND = 5, 6000, 20000, 30
NEAR = TARGET // 2 - 8


def linearize(state, L):
    a, b, m = state
    A, xa = segments(a, 0); B, xb = segments(b, len(xa)); x = xa + xb
    start = (list(A), list(B)); h = [list(A), list(B)]; ineq, eq, sizes = [], [], []
    def size(hand):
        t = const(sum(1 for s in hand if isinstance(s, str)))
        for s in hand:
            if isinstance(s, E): t = t + s
        return t
    for _ in range(L):
        sizes.append((size(h[0]), size(h[1])))
        pile = [const(0)]; cur, oth = m, 1 - m; u, v = h[cur][0], h[oth][0]
        if u.val(x) <= v.val(x):
            ineq.append(v - u); blanks = u + u; h[oth][0] = v - u; h[cur].pop(0)
            court = h[cur].pop(0); P = cur
        else:
            ineq.append(u - v - const(1)); blanks = v + v + const(1); h[cur][0] = u - v - const(1); h[oth].pop(0)
            court = h[oth].pop(0); P = oth
        pile[-1] = pile[-1] + blanks; pile += [court, const(0)]; owed = PEN[court]
        while True:
            Q = 1 - P; t = h[Q][0]
            if t.val(x) >= owed:
                ineq.append(t - const(owed)); h[Q][0] = t - const(owed); pile[-1] = pile[-1] + const(owed); break
            ineq.append(const(owed - 1) - t); pile[-1] = pile[-1] + t; h[Q].pop(0)
            court = h[Q].pop(0); pile += [court, const(0)]; P = Q; owed = PEN[court]
        h[P][-1] = h[P][-1] + pile[0]; h[P] += pile[1:]; m = P
    for side in (0, 1):
        for s, f in zip(start[side], h[side]):
            if isinstance(s, E): eq.append(f - s)
    ca = "".join(s for s in A if isinstance(s, str)); cb = "".join(s for s in B if isinstance(s, str))
    return x, ineq, eq, ca, cb, len(xa), sizes


def matrix(exprs, n):
    M = np.zeros((len(exprs), n), dtype=object); c = np.zeros(len(exprs), dtype=object)
    for i, e in enumerate(exprs):
        c[i] = e.c
        for k, a in e.v.items(): M[i, k] = a
    return M, c


def walk(x0, ineq, eq, sizes, courts):
    """best-first over integer solutions: returns (closest, point) for points at TARGET cards with closest hand at least NEAR"""
    n = len(x0)
    basis = [b for b in reduce_basis(nullspace(eq, n)) if max(abs(z) for z in b) <= TARGET]
    if not basis: return [], 0
    M, c = matrix(ineq, n); A, ac = matrix([s[0] for s in sizes], n); B, bc = matrix([s[1] for s in sizes], n)
    def closest(q):
        o = q.astype(object)
        return int(np.minimum(A @ o + ac, B @ o + bc).max())
    steps = [np.array(b, dtype=np.int64) for b in basis]; steps += [-s for s in steps]
    start = np.array(x0, dtype=np.int64); seen = {tuple(x0)}; count = 0
    def score(q): return 2 * abs(int(q.sum()) + courts - TARGET) - closest(q)
    heap = [(score(start), 0, start)]; found = []; t0 = time.time()
    while heap and len(seen) < MAX_VISIT and time.time() - t0 < MAX_SECONDS:
        _, _, p = heapq.heappop(heap)
        if int(p.sum()) + courts == TARGET:
            h = closest(p)
            if h >= NEAR: found.append((h, tuple(p.tolist())))
        for s in steps:
            q = p + s; t = tuple(q.tolist())
            if t in seen or q.min() < 0 or q.sum() + courts > TARGET: continue
            seen.add(t)
            if (M @ q.astype(object) + c).min() >= 0:
                count += 1; heapq.heappush(heap, (score(q), count, q))
    return found, len(basis)


def main():
    out_path, done_path = sys.argv[1:3]
    bk = collections.defaultdict(list); master = set()
    for l in open("ALL_INFINITE_DECKS_MASTER.txt", errors="replace"):
        p = l.split()
        if len(p) < 4 or p[0] != "4" or not p[1].isdigit() or int(p[1]) < SOURCE_MIN: continue
        n = int(p[1])
        if n == TARGET: master.add(p[3])
        if len(bk[n]) < MAX_DECKS or n == TARGET: bk[n].append(p[3])
    src = {}
    for n in sorted(bk, reverse=True):
        for d in bk[n]:
            x, y = d.split("/"); st = ps.loop_of((x, y, 0))
            if st: src.setdefault((n, key(st)), st)
    done = set(open(done_path).read().split()) if os.path.exists(done_path) else set()
    print(time.strftime("%H:%M:%S"), f"{len(src)} source cycles, {len(done)} already done, master decks at {TARGET}: {len(master)}", flush=True)
    seen = set(); stats = collections.Counter(); per = collections.defaultdict(collections.Counter); t0 = last = time.time()
    fo = open(out_path, "a"); fd = open(done_path, "a"); stopped = False
    for i, ((n, kk), st) in enumerate(src.items()):
        cid = str(fp((n, kk)))
        if cid in done: continue
        try:
            x, ineq, eq, ca, cb, na, sizes = linearize(st[0], len(st))
            found, d = walk(x, ineq, eq, sizes, len(ca) + len(cb))
        except (IndexError, KeyError):
            stats["bad"] += 1; found = []
        per[n]["sources"] += 1; stats["points"] += len(found)
        found.sort(reverse=True)
        tried = 0
        for h, t in found:
            if tried >= MAX_REWIND: break
            a, b = build(ca, cb, list(t), na); s2 = ps.loop_of((a, b, st[0][2]))
            if not s2 or len(s2) != len(st):
                stats["bad"] += 1; continue
            q = fp(key(s2))
            if q in seen: continue
            seen.add(q); tried += 1; per[n]["cycles at 52"] += 1; stats["cycles"] += 1
            got, _ = ps.rewind(s2, TARGET // 2, 20)
            good = [z[:26] + "/" + z[26:] for z in got if ps.loop_of((z[:26], z[26:], 0))]
            fresh = [z for z in good if z not in master]
            if good: per[n]["reachable"] += 1; stats["reachable"] += 1
            stats["deals"] += len(good); stats["new"] += len(fresh); per[n]["new deals"] += len(fresh)
            for z in fresh: fo.write(f"{n} {len(s2)} {h} {z}\n")
            fo.flush()
            if time.time() - last >= 20:
                last = time.time()
                print(time.strftime("%H:%M:%S"), f"source {i + 1} of {len(src)}, source size {n}, rewinding, cycles at 52 rewound {stats['cycles']}, reachable {stats['reachable']}, equal deals {stats['deals']}, NEW deals {stats['new']}, memory {rss_mb():.0f} MB", flush=True)
        fd.write(cid + "\n"); fd.flush()
        now = time.time()
        if now - last >= 20:
            last = now; mem = rss_mb()
            print(time.strftime("%H:%M:%S"), f"source {i + 1} of {len(src)}, source size {n}, {now - t0:.0f} s, candidates {stats['points']}, cycles at 52 rewound {stats['cycles']}, reachable {stats['reachable']}, equal deals {stats['deals']}, NEW deals {stats['new']}, bad {stats['bad']}, memory {mem:.0f} MB", flush=True)
            if mem > MAX_MB:
                print("STOPPED: memory limit; restart to continue", flush=True); stopped = True; break
    for k in sorted(per, reverse=True): print(k, dict(per[k]), flush=True)
    print("STOPPED" if stopped else "FINISHED", dict(stats), flush=True)


if __name__ == "__main__":
    main()
