"""Test B: local search towards near-repeats (not game length). CPU, minutes; results appended to OUT (resumable).

Score of an equal deal: play up to MAXT tricks; d = smallest number of differing cards between two positions of the
game with the same hand sizes and mover (0 = the game repeats = infinite deal). Hill climbing with random swaps of
two different cards, accept if d does not increase; restart after STALL non-improving steps. Each worker runs for
SECONDS; every infinite deal found is written to OUT. Random equal deals at 30 cards, 3 courts hit an infinite deal
about once in 7e10, so any hit in minutes means the score guides the search.
Usage (project root): python -u gpu_bmn/plan/nearrepeat_test.py N COURTS SECONDS WORKERS OUT
"""
import multiprocessing, os, random, sys, time
from collections import deque, defaultdict
sys.path.insert(0, os.path.abspath("gpu_bmn"))
import process_skeleton as ps

PEN = {"-": 0, "J": 1, "Q": 2, "K": 3, "A": 4}
MAXT, STALL = 400, 400


def score(deal, half):
    a, b, p = deque(deal[:half]), deque(deal[half:]), 0
    seen = defaultdict(list); best = 99
    for _ in range(MAXT):
        if not a or not b:
            return best, False
        s = "".join(a) + "|" + "".join(b)
        key = (len(a), p)
        for t in seen[key][-30:]:
            d = sum(u != v for u, v in zip(s, t))
            if d == 0:
                return 0, True
            best = min(best, d)
        seen[key].append(s)
        hands = (a, b); pile = []; battle, tp = False, 1
        while tp > 0:
            h = hands[p]
            if not h:
                return best, False
            c = h.popleft(); pile.append(c)
            if c == "-":
                if battle:
                    tp -= 1
                else:
                    p ^= 1
            else:
                battle, tp = True, PEN[c]; p ^= 1
        p ^= 1
        hands[p].extend(pile)
    return best, False


def worker(args):
    n, courts, secs, seed = args
    rnd = random.Random(seed); half = n // 2
    deck = list(courts + "-" * (n - len(courts)))
    hits, evals, t0 = [], 0, time.time()
    while time.time() - t0 < secs:
        rnd.shuffle(deck); cur = "".join(deck)
        sc, inf = score(cur, half); evals += 1; stall = 0
        while not inf and stall < STALL and time.time() - t0 < secs:
            i, j = rnd.randrange(n), rnd.randrange(n)
            if cur[i] == cur[j]:
                continue
            t = list(cur); t[i], t[j] = t[j], t[i]; t = "".join(t)
            s2, inf2 = score(t, half); evals += 1
            if inf2:
                cur, inf = t, True
                break
            if s2 <= sc:
                stall = 0 if s2 < sc else stall + 1
                cur, sc = t, s2
            else:
                stall += 1
        if inf:
            st = ps.loop_of((cur[:half], cur[half:], 0))
            if st:
                hits.append((cur[:half] + "/" + cur[half:], len(st), "/".join(min(ps.norm(q) for q in st))))
    return hits, evals


def main():
    n, courts, secs, workers, out = int(sys.argv[1]), sys.argv[2], float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    t0 = time.time()
    with multiprocessing.Pool(workers) as pool:
        res = pool.map(worker, [(n, courts, secs, 1000 + i) for i in range(workers)])
    hits = [h for r in res for h in r[0]]; evals = sum(r[1] for r in res)
    with open(out, "a") as f:
        for d, T, k in hits:
            f.write(f"{d} {T} {k}\n")
    cyc = {k for _, _, k in hits}
    print(f"n={n} {courts}: {evals:,} deals scored in {time.time() - t0:.0f} s on {workers} workers; "
          f"infinite deals found {len(hits)} ({len(set(d for d, _, _ in hits))} distinct), cycles {len(cyc)}", flush=True)
    for k in sorted(cyc):
        print("  cycle", k, flush=True)


if __name__ == "__main__":
    main()
