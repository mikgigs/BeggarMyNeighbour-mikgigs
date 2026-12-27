"""What separates reachable cycles from unreachable ones, and what each block costs in cards.

For each exact cycle: tricks, block words, cards played per cycle, plays per card, closest hand in the cycle, and in the
rewind tree its size, depth and closest hand. Usage: reach_analysis.py SIZE HITS OUT.json
"""
import collections
import json
import multiprocessing as mp
import os
import sys
import time
from collections import deque

sys.path.insert(0, "gpu_bmn")
import process_skeleton as ps  # noqa: E402

C = {"J": "J", "Q": "Q", "K": "H", "A": "H"}


def info(st):
    out = []
    for a, b, p in st:
        H = (deque(a), deque(b))
        n = 0
        battle, to = False, 1
        last = None
        while to > 0:
            c = H[p].popleft()
            n += 1
            if c == "-":
                if battle:
                    to -= 1
                else:
                    p ^= 1
            else:
                battle, to = True, ps.PEN[c]
                last = c
                p ^= 1
        out.append((p ^ 1, C[last], n))
    return out


def blocks(st):
    I = info(st)
    n = len(st)
    ch = [int(I[i][0] != I[i - 1][0]) for i in range(n)]
    j = [i for i in range(n) if min(len(st[i][0]), len(st[i][1])) == 2]
    res = []
    for k, s in enumerate(j):
        e = j[(k + 1) % len(j)]
        idx = [(s + m) % n for m in range(((e - s - 1) % n) + 1)]
        res.append(("".join(str(ch[i]) for i in idx), "".join(I[i][1] for i in idx), sum(I[i][2] for i in idx)))
    return res, sum(x[2] for x in I)


def tree(st, half, seconds=5):
    seen = set(st)
    frontier = set(st)
    t = time.time()
    depth = 0
    best = max(min(len(s[0]), len(s[1])) for s in st)
    while frontier and time.time() - t < seconds and len(seen) < 300000:
        nxt = set()
        for s in frontier:
            for x in ps.predecessors(s):
                if x not in seen:
                    seen.add(x)
                    nxt.add(x)
                    m = min(len(x[0]), len(x[1]))
                    if m > best:
                        best = m
        frontier = nxt
        if nxt:
            depth += 1
    return len(seen) - len(st), depth, best, not frontier


def one(job):
    st, half = job
    bl, cards = blocks(st)
    size, depth, best, complete = tree(st, half)
    return {"tricks": len(st), "words": sorted({x[0] for x in bl}), "nblocks": len(bl), "cards": cards,
            "closest": max(min(len(s[0]), len(s[1])) for s in st), "tree": size, "depth": depth, "best": best,
            "reach": best == half, "complete": complete, "block_cards": sorted({(x[0], x[2]) for x in bl}),
            "state": st[0][0] + "/" + st[0][1]}


def main():
    size, hits, out = int(sys.argv[1]), sys.argv[2], sys.argv[3]
    half = size // 2
    loops = {}
    for line in open(hits):
        for w in line.split():
            if "/" in w:
                x, y = ps.real_deck(w).split("/")
                st = ps.loop_of((x, y, 0))
                if st:
                    loops.setdefault(min(ps.norm(s) for s in st), st)
    with mp.Pool(6) as pool:
        rows = pool.map(one, [(st, half) for st in loops.values()], chunksize=8)
    json.dump(rows, open(out, "w"))
    print(f"size {size}: cycles {len(rows)}, reachable {sum(r['reach'] for r in rows)}, rewind cut at limit {sum(not r['complete'] for r in rows)}")
    fam = collections.defaultdict(lambda: [0, 0, 0, 0, 0])
    for r in rows:
        k = (r["tricks"], tuple(r["words"]))
        f = fam[k]
        f[0] += 1
        f[1] += r["reach"]
        f[2] += r["tree"]
        f[3] = max(f[3], r["best"])
        f[4] += r["depth"]
    print(" tricks | blocks | cycles | reachable | mean tree | mean depth | best hand reached")
    for k, f in sorted(fam.items(), key=lambda z: -z[1][0])[:16]:
        print(f" {k[0]} | {' '.join(k[1])[:70]} | {f[0]} | {f[1]} | {f[2] / f[0]:.1f} | {f[4] / f[0]:.1f} | {f[3]}")
    by = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        by[r["closest"]][0] += 1
        by[r["closest"]][1] += r["reach"]
    print(" closest hand in cycle: cycles, reachable", sorted((k, v[0], v[1]) for k, v in by.items()))
    by = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        by[min(r["depth"], half)][0] += 1
        by[min(r["depth"], half)][1] += r["reach"]
    print(" rewind depth: cycles, reachable", sorted((k, v[0], v[1]) for k, v in by.items())[:30])
    cards = collections.Counter((r["tricks"], r["cards"], round(r["cards"] / size, 3)) for r in rows)
    print(" tricks, cards per cycle, plays per card", cards.most_common(10))
    words = collections.defaultdict(collections.Counter)
    for r in rows:
        for w, c in r["block_cards"]:
            words[w][c] += 1
    print(" cards per block word:")
    for w, c in sorted(words.items(), key=lambda z: len(z[0]))[:14]:
        print(f"   {w}: {sorted(c.items())[:10]}")


if __name__ == "__main__":
    main()
