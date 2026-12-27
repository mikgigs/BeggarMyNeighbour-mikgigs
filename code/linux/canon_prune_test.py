"""Measure the GPU-time effect of two proved pruning rules on random junction positions of one part:
  A (current GPU rule): play until return to start, small hand < m, game end, or CAP cards.
  B (+ canonical junction rule): also stop at the first junction q != p (small hand exactly m cards) with q < p
     (lexicographic on small+'/'+big); such a cycle is found from its smallest junction, so nothing is lost.
  C (B + dead prefix check is implicit: dead positions end fast either way).
Reports mean cards per game (proportional to GPU time) and the outcome mix.
Usage: python3 canon_prune_test.py N PACK SMALL TAIL SAMPLES [CAP]"""
import sys, random, os, collections
from multiprocessing import Pool
PEN = {"J": 1, "Q": 2, "K": 3, "A": 4}

def play(big, small, cap, canon):
    from collections import deque
    h = [deque(big), deque(small)]; m = len(small); mover = 0; cards = 0
    start = small + "/" + big
    while True:
        pile = []; owed, pay = 1, False
        while owed > 0:
            if not h[mover]: return "end", cards
            c = h[mover].popleft(); pile.append(c); cards += 1
            if c in PEN: owed, pay = PEN[c], True; mover ^= 1
            elif pay: owed -= 1
            else: mover ^= 1
        mover ^= 1; h[mover].extend(pile)
        if not h[0] or not h[1]: return "end", cards
        lo = min(len(h[0]), len(h[1]))
        if lo < m: return "below m", cards
        if lo == m:
            s = "".join(h[0] if len(h[0]) == m else h[1]); b = "".join(h[1] if len(h[0]) == m else h[0])
            key = s + "/" + b
            if key == start: return "loop", cards
            if canon and key < start: return "smaller junction", cards
        if cards > cap: return "cap", cards

def job(args):
    seed, n_s, N, pack, S, T, cap = args
    rnd = random.Random(seed); out = []
    rest = list(pack)
    for ch in S + T:
        if ch != "-": rest.remove(ch)
    L = N - len(S) - len(T)
    for _ in range(n_s):
        body = rest + ["-"] * (L - len(rest)); rnd.shuffle(body); big = "".join(body) + T
        a = play(big, S, cap, False); b = play(big, S, cap, True)
        out.append((a, b))
    return out

if __name__ == "__main__":
    N, pack, S, T, ns = int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
    cap = int(sys.argv[6]) if len(sys.argv) > 6 else 20000
    P = int(os.environ.get("NPROC", "8"))
    with Pool(P) as pool:
        res = [r for chunk in pool.map(job, [(i, ns // P, N, pack, S, T, cap) for i in range(P)]) for r in chunk]
    for name, idx in (("A current rule", 0), ("B + canonical junction", 1)):
        cards = [r[idx][1] for r in res]; why = collections.Counter(r[idx][0] for r in res)
        print(f"{name:24}: mean cards per game {sum(cards) / len(cards):.1f}; outcomes {dict(why)}")
    a = sum(r[0][1] for r in res); b = sum(r[1][1] for r in res)
    print(f"GPU work ratio B/A = {b / a:.3f}  ->  {100 * (1 - b / a):.1f}% less work, {len(res)} random positions")
