"""Labelled replay of known BMN cycles. Read-only on the repo; prints/writes only to the scratch folder."""
import ast, json, sys
from collections import deque, Counter
from math import gcd

PEN = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}


def load(path):
    for line in open(path):
        r = json.loads(line)
        p, q, lead = ast.literal_eval(r['key'])
        r['P'], r['Q'], r['lead'] = p, q, lead
        yield r


def trick(h, rank, lead):
    """Play one trick in place on labelled hands h[0], h[1]. Returns (winner, pile) or None if game ends."""
    pile = []
    cur = lead
    owed = 0          # cards cur still has to pay
    payer_of = None   # player who played last court
    while True:
        if not h[cur]:
            return None
        c = h[cur].popleft()
        pile.append(c)
        r = rank[c]
        if r in PEN:
            payer_of = cur
            owed = PEN[r]
            cur ^= 1
        elif payer_of is None:
            cur ^= 1
        else:
            owed -= 1
            if owed == 0:
                w = payer_of
                h[w].extend(pile)
                return w, pile


def state(h, rank, lead):
    return (''.join(rank[c] for c in h[0]), ''.join(rank[c] for c in h[1]), lead)


def analyse(r):
    s = r['P'] + r['Q']
    rank = list(s)
    n = len(s)
    h = [deque(range(len(r['P']))), deque(range(len(r['P']), n))]
    lead = r['lead']
    start = state(h, rank, lead)
    start_lab = (tuple(h[0]), tuple(h[1]), lead)
    T = L = 0
    plays = [0, 0]
    wins = [0, 0]
    tricks = []
    while True:
        res = trick(h, rank, lead)
        if res is None:
            return None
        w, pile = res
        T += 1
        L += len(pile)
        tricks.append((lead, w, len(pile), rank[pile[-1 - [rank[c] in PEN for c in reversed(pile)].index(True)]]))
        wins[w] += 1
        lead = w
        if state(h, rank, lead) == start:
            break
        if T > 100000:
            return None
    # permutation after one rank-period: position i (in the concatenated layout) now holds label lab[i]
    lay0 = list(start_lab[0]) + list(start_lab[1])
    lay1 = list(h[0]) + list(h[1])
    # the split may differ in labels but not in sizes (rank state identical)
    pi = {lay0[i]: lay1[i] for i in range(n)}  # label at position i is replaced by lay1[i]
    # cycle structure of pi (as a map on labels: label x moves to the position where... ) use position map
    pos0 = {lab: i for i, lab in enumerate(lay0)}
    sigma = [pos0[lay1[i]] for i in range(n)]  # position i now holds the card that was at sigma[i]
    seen = [False] * n
    cyc = []
    for i in range(n):
        if not seen[i]:
            j, c = i, []
            while not seen[j]:
                seen[j] = True
                c.append(j)
                j = sigma[j]
            cyc.append(c)
    k = 1
    for c in cyc:
        k = k * len(c) // gcd(k, len(c))
    return dict(T=T, L=L, n=n, wins=wins, k=k, sigma=sigma, cycles=cyc, layout=s,
                split=len(start[0]), tricks=tricks)


if __name__ == '__main__':
    path = sys.argv[1]
    bad = 0
    tot = 0
    for r in load(path):
        a = analyse(r)
        tot += 1
        if a is None or a['T'] != r['T'] or a['L'] != r['L'] or a['k'] != r['label_order']:
            bad += 1
            if bad <= 5:
                print('MISMATCH', r['label'], r['key'], r['T'], r['L'], r['label_order'],
                      None if a is None else (a['T'], a['L'], a['k']))
    print('checked', tot, 'mismatches', bad)
