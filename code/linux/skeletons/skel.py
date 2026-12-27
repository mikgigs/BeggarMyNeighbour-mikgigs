"""Skeleton decomposition of BMN cycles (read-only on the repo).

Free court: a labelled court whose payment is never completed in the labelled period; d = max blanks paid to it.
Per-card exchange lemma: reassigning ranks to free courts with pen(new) > d keeps every play identical.
Skeleton = rank state with free courts replaced by wildcards. Skeleton period p_s; tau = induced permutation of
free labels after p_s tricks. Rank period T must equal p_s * (orbit length of the actual assignment under tau).
"""
import sys
from collections import deque, Counter
from itertools import permutations
from cyc import load, PEN


def run_labelled(P, Q, lead, ntr=None):
    s = P + Q
    rank = list(s)
    n = len(s)
    h = [deque(range(len(P))), deque(range(len(P), n))]
    dmax = [0] * n
    done = [False] * n
    seqs = []          # labelled layout before each trick: (tuple h0, tuple h1, lead)
    start = (tuple(h[0]), tuple(h[1]), lead)
    t = 0
    while True:
        seqs.append((tuple(h[0]), tuple(h[1]), lead))
        # one trick, tracking payments per court play
        pile = []
        cur = lead
        last = None   # label of last court
        paid = 0
        while True:
            c = h[cur].popleft()
            pile.append(c)
            if rank[c] in PEN:
                if last is not None:
                    dmax[last] = max(dmax[last], paid)
                last = c
                paid = 0
                cur ^= 1
            elif last is None:
                cur ^= 1
            else:
                paid += 1
                if paid == PEN[rank[last]]:
                    done[last] = True
                    dmax[last] = max(dmax[last], paid)
                    w = cur ^ 1
                    h[w].extend(pile)
                    lead = w
                    break
        t += 1
        if (tuple(h[0]), tuple(h[1]), lead) == start:
            return rank, seqs, dmax, done


def decompose(r):
    rank, seqs, dmax, done = run_labelled(r['P'], r['Q'], r['lead'])
    n = len(rank)
    free = [c for c in range(n) if rank[c] in PEN and not done[c]]
    fs = set(free)

    def skel(sq):
        return (tuple('*' if c in fs else rank[c] for c in sq[0]),
                tuple('*' if c in fs else rank[c] for c in sq[1]), sq[2])
    s0 = skel(seqs[0])
    ps = next(t for t in range(1, len(seqs) + 1) if t == len(seqs) or skel(seqs[t]) == s0)
    # tau: label at position i at time ps -> label at position i at time 0 (on free positions)
    lay0 = seqs[0][0] + seqs[0][1]
    layp = (seqs[ps][0] + seqs[ps][1]) if ps < len(seqs) else lay0
    tau = {}
    for a, b in zip(lay0, layp):
        if a in fs:
            tau[a] = b       # new assignment f'(a) = f(b)
    return dict(rank=rank, free=free, d={c: dmax[c] for c in free}, ps=ps, tau=tau, kT=len(seqs), seqs=seqs)


def orbit_len(f, tau):
    g = dict(f)
    L = 0
    while True:
        g = {a: g[tau[a]] for a in g}
        L += 1
        if g == f:
            return L


if __name__ == '__main__':
    stats = Counter()
    bad = []
    for r in load(sys.argv[1]):
        D = decompose(r)
        f = {c: D['rank'][c] for c in D['free']}
        ol = orbit_len(f, D['tau']) if f else 1
        fam = r['label'].split('_')[0]
        ok = D['ps'] * ol == r['T']
        stats[(fam, ok)] += 1
        if not ok and len(bad) < 5:
            bad.append((r['label'], r['key'], r['T'], D['ps'], ol))
    for k, v in sorted(stats.items()):
        print(k, v)
    for b in bad:
        print('FAIL', b)
