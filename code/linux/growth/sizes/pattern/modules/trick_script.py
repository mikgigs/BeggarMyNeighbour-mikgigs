"""Trick scripts of cycles: one representative cycle per known pattern (from engmut cycles, classified), one period
played trick by trick. Per cycle: period in tricks and cards, half-period mirror symmetry, chain shapes
(court answered by court ... closed by blanks), who wins, how often each court card wins its trick, card round trips.
Output script/ : per_pattern.tsv, LOG.txt"""
import sys, os, random, collections, time, io, contextlib
from engmut_class import one, known
O = 'script/'; os.makedirs(O, exist_ok=True)
PEN = {'-': 0, 'J': 1, 'Q': 2, 'K': 3, 'A': 4}
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True); open(O + 'LOG.txt', 'a').write(s + '\n')
def trick(h, p):
    pile = []; who = []; battle, tp = False, 1
    while tp > 0 and h[p]:
        c = h[p].pop(0); pile.append(c); who.append(p)
        if c == '-':
            if battle: tp -= 1
            else: p ^= 1
        else: battle, tp = True, PEN[c]; p ^= 1
    w = p ^ 1; h[w] += pile
    return pile, who, w
def play_period(a, b, p):
    """a,b hands (strings) with cards tagged by id so we can follow them; returns list of tricks until state repeats."""
    ids = [(c, i) for i, c in enumerate(a + b)]; h = [ids[:len(a)], ids[len(a):]]
    start = (a, b, p); tr = []
    for _ in range(100000):
        # play with tagged cards
        pile = []; who = []; battle, tp = False, 1; q = p
        while tp > 0 and h[q]:
            x = h[q].pop(0); pile.append(x); who.append(q); c = x[0]
            if c == '-':
                if battle: tp -= 1
                else: q ^= 1
            else: battle, tp = True, PEN[c]; q ^= 1
        w = q ^ 1; h[w] += pile; tr.append((pile, who, p, w)); p = w
        s = (''.join(c for c, i in h[0]), ''.join(c for c, i in h[1]), p)
        if s == start: return tr, h
    return None, None
if __name__ == '__main__':
    random.seed(5)
    L = open('engmut/cycles.tsv').readlines(); random.shuffle(L)
    rep = {}
    import pickle
    if os.path.exists(O + 'rep.pkl'): rep = pickle.load(open(O + 'rep.pkl', 'rb')); L = []
    for l in L[:60000]:
        y = one(l)
        if not y: continue
        p = known(y[2].replace('-', ''))
        if p and p not in rep: rep[p] = y
    pickle.dump(rep, open(O + 'rep.pkl', 'wb')); log(len(rep), 'patterns with a representative cycle')
    rows = []; agg = collections.Counter(); chains = collections.Counter()
    for pat, (n, k, sk) in sorted(rep.items()):
        a, b = k.split('/'); tr, h = play_period(a, b, 0)
        if not tr: continue
        T = len(tr); C = sum(len(t[0]) for t in tr)
        # card round trip: after one period does every card sit where it started?
        perm_ok = [i for i, (c, j) in enumerate(h[0] + h[1]) if i == j]
        # chain shapes
        wins_by_court = collections.Counter(); lose = collections.Counter(); sh = collections.Counter()
        for pile, who, lead, w in tr:
            cs = [c for c, i in pile if c != '-']
            shape = '>'.join(cs) if cs else 'blank'
            sh[shape] += 1
            if cs: wins_by_court[cs[-1]] += 1
            agg['tricks'] += 1; agg['leader wins' if w == lead else 'leader loses'] += 1
            agg[f'chain length {len(cs)}'] += 1
        chains.update(sh)
        x = [list(a), list(b)]; p = 0; mir = '-'
        for t in range(1, T):
            _, _, p = trick(x, p)
            if (''.join(x[0]), ''.join(x[1]), p) == (b, a, 1): mir = t; break
        rows.append((pat, n, T, C, mir, len(perm_ok), dict(wins_by_court), sh.most_common(6)))
    with open(O + 'per_pattern.tsv', 'w') as f:
        for r in rows: f.write('\t'.join(map(str, r)) + '\n')
    log('aggregate', dict(agg)); log('most common chain shapes', chains.most_common(25))
