"""Lazy-rank (skeleton) search, prototype. Positions use anonymous courts 'C'; a court's rank is revealed only when the
rules ask for it: after k blanks paid to the active court, "is its payment complete?". If its rank is unknown and
k >= its lower bound lb, branch: yes (rank with pen = k, if one is left) / no (lb = k + 1). Branches must stay
feasible (the ranks left can still meet every lower bound). Cycle detection on the symbolic position (each card:
'-', a revealed rank, or its lower bound; mover; ranks left). A cycle found is a skeleton with some ranks fixed; every
completion of the unrevealed courts with pen >= lb is a real cycle (per-card exchange lemma).
Usage: lazy.py PACK N  -> compares with every cycle of the bank for that pack and size."""
import sys, time, collections, gzip, glob
import multiprocessing as mp
from itertools import combinations
from math import factorial
sys.path.insert(0, './code/gpu_bmn')
import process_skeleton as ps
PEN = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}
RANK_OF = {1: 'J', 2: 'Q', 3: 'K', 4: 'A'}
CAP = 4000
key = lambda st: min(((a, b) if p == 0 else (b, a)) for a, b, p in st)


def feasible(rank, lb, left):
    lbs = [lb[c] for c in range(len(rank)) if rank[c] is None]
    for t in (2, 3, 4):
        if sum(1 for b in lbs if b >= t) > sum(left[r] for r in 'JQKA' if PEN[r] >= t): return False
    return len(lbs) <= sum(left.values())


def trick_all(h, mover, rank, lb, left):
    """every outcome of one trick: None (game ends) or (h, winner, rank, lb, left)"""
    res = []
    def go(h, mover, rank, lb, left, pile, active, k):
        while True:
            if not h[mover]: res.append(None); return
            c = h[mover].pop(0); pile.append(c)
            if rank[c] != '-':                                  # a court: it becomes active, the other pays
                active = c; k = 0; mover ^= 1; continue
            if active is None: mover ^= 1; continue             # free lead: alternate
            k += 1
            r = rank[active]
            if r is not None:
                if PEN[r] == k: w = mover ^ 1; h[w] += pile; res.append((h, w, rank, lb, left)); return
                continue
            if k < lb[active]: continue                         # cannot be complete yet
            rk = RANK_OF[k]
            if left[rk] > 0:                                    # yes: pen = k
                r2 = list(rank); r2[active] = rk; l2 = dict(left); l2[rk] -= 1
                if feasible(r2, lb, l2):
                    hh = [list(h[0]), list(h[1])]; w = mover ^ 1; hh[w] += pile
                    res.append((hh, w, r2, list(lb), l2))
            if k < 4:                                           # no: pen > k
                lb2 = list(lb); lb2[active] = k + 1
                if feasible(rank, lb2, left):
                    go([list(h[0]), list(h[1])], mover, list(rank), lb2, dict(left), list(pile), active, k)
            return
    go([list(h[0]), list(h[1])], mover, list(rank), list(lb), dict(left), [], None, 0)
    return res


def sym(h, mover, rank, lb, left):
    tok = lambda c: rank[c] if rank[c] is not None else str(lb[c])
    return (''.join(tok(c) for c in h[0]), ''.join(tok(c) for c in h[1]), mover, tuple(sorted(left.items())))


def run(start):
    A, B = start; n = len(A) + len(B)
    rank = [None if ch == 'C' else '-' for ch in A + B]; lb = [1] * n
    out = set(); paths = 0; capped = 0
    stack = [([list(range(len(A))), list(range(len(A), n))], 0, rank, lb, dict(LEFT), {}, 0)]
    while stack:
        h, mover, rank, lb, left, seen, t = stack.pop()
        while True:
            if not h[0] or not h[1]: paths += 1; break
            s = sym(h, mover, rank, lb, left)
            if s in seen: paths += 1; out.add(s); break
            if t >= CAP: paths += 1; capped += 1; break
            seen = dict(seen); seen[s] = t
            res = trick_all(h, mover, rank, lb, left)
            live = [x for x in res if x is not None]
            paths += len(res) - len(live)
            if not live: break
            t += 1
            for x in live[1:]: stack.append((x[0], x[1], x[2], x[3], x[4], seen, t))
            h, mover, rank, lb, left = live[0]
    return out, paths, capped


def expand(s):
    A, B, mover, left = s; left = dict(left); toks = list(A + B); cut = len(A)
    idx = [i for i, x in enumerate(toks) if x.isdigit()]; out = set()
    def rec(k):
        if k == len(idx):
            t = ''.join(toks); st = ps.loop_of((t[:cut], t[cut:], mover))
            out.add(key(st) if st else ('NOT A CYCLE', t)); return
        b = int(A_B[idx[k]])
        for r in 'JQKA':
            if left[r] and PEN[r] >= b:
                left[r] -= 1; toks[idx[k]] = r; rec(k + 1); left[r] += 1
        toks[idx[k]] = A_B[idx[k]]
    A_B = list(A + B); rec(0); return out


def init(left):
    global LEFT
    LEFT = left


def main():
    pack, N = sys.argv[1], int(sys.argv[2])
    left = dict(collections.Counter(pack)); nC = len(pack)
    starts = []
    for pos in combinations(range(N), nC):
        s = ['-'] * N
        for p in pos: s[p] = 'C'
        s = ''.join(s)
        for cut in range(1, N): starts.append((s[:cut], s[cut:]))
    t0 = time.time(); cyc = set(); paths = 0; capped = 0
    with mp.Pool(4, initializer=init, initargs=(left,)) as pool:
        for out, p, c in pool.imap_unordered(run, starts, chunksize=256):
            cyc |= out; paths += p; capped += c
    real = set()
    for s in cyc: real |= expand(s)
    bad = [x for x in real if x[0] == 'NOT A CYCLE']; real -= set(bad)
    nassign = factorial(nC)
    for r in set(pack): nassign //= factorial(pack.count(r))
    print(f'{pack} N={N}: symbolic starts {len(starts)}; lazy game paths {paths} (capped {capped}); ranked positions '
          f'{len(starts) * nassign} -> {len(starts) * nassign / max(paths, 1):.1f}x fewer games; symbolic cycle states {len(cyc)}; '
          f'real cycles {len(real)}; expansions that are not cycles {len(bad)}; {time.time() - t0:.0f}s', flush=True)
    bank = set(); P = ''.join(sorted(pack))
    for f in sorted(glob.glob('./results/cycle_bank/bank_0*.txt.gz')):
        for l in gzip.open(f, 'rt'):
            x = l.split()
            if x[1] == P and int(x[2]) == N:
                a, b = x[0].split('/'); st = ps.loop_of((a, b, 0))
                if st: bank.add(key(st))
    print(f'bank cycles {len(bank)}; found by the lazy search {len(bank & real)}; bank cycles missed {len(bank - real)}; '
          f'lazy cycles not in the bank {len(real - bank)}')


if __name__ == '__main__':
    main()
