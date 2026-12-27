"""O3 theory test. Hypothesis H: in the game from a deal into a cycle, every transient trick's pile (named cards, in
order) is a suffix of the pile of some trick of the cycle (named cards). H implies O3: a court in a transient pile is
then followed by the same blanks as in that cycle trick (same payment), and the court ending the transient trick ends
the cycle trick too (so it is not free). Also measured: weaker forms (H1: the court ending each transient trick ends a
cycle trick; H2: every court in a transient pile receives the same payment as in some cycle trick).
Usage: o3.py DEALFILE... (one deal 'P/Q' as a whitespace token per line; any equal split)"""
import sys, collections, random
sys.path.insert(0, '/tmp/bmn_scratch/trans')
import trans as T
import multiprocessing as mp
PEN = T.PEN


def tricks(deal):
    p, q = deal.split('/'); rank = list(p + q)
    h0 = [list(range(len(p))), list(range(len(p), len(p) + len(q)))]
    h = [x[:] for x in h0]; mover = 0; seen = {}; t = 0
    while True:
        s = (''.join(rank[c] for c in h[0]), ''.join(rank[c] for c in h[1]), mover)
        if s in seen: i = seen[s]; per = t - i; break
        seen[s] = t
        w, pile = T.trick(h, mover, rank, None, None, None)
        if w is None: return None
        h[w] += pile; mover = w; t += 1
        if not h[0] or not h[1] or t > 100000: return None
    h = [x[:] for x in h0]; mover = 0; piles = []
    for _ in range(i):
        w, pile = T.trick(h, mover, rank, None, None, None); h[w] += pile; mover = w; piles.append(tuple(pile))
    entry = (tuple(h[0]), tuple(h[1]), mover); cyc = []; n = 0
    while True:
        for _ in range(per):
            w, pile = T.trick(h, mover, rank, None, None, None); h[w] += pile; mover = w; cyc.append(tuple(pile))
        n += 1
        if (tuple(h[0]), tuple(h[1]), mover) == entry or n > 2000: break
    return rank, piles, cyc


def payments(pile, rank):
    """court -> blanks paid to it inside this pile; and the court that ends the pile"""
    pay = {}; cur = None
    for c in pile:
        if rank[c] in PEN: cur = c; pay[c] = 0
        elif cur is not None: pay[cur] += 1
    return pay, cur


def check(deal):
    r = tricks(deal)
    if r is None: return None
    rank, tp, cp = r
    suff = set()
    for pile in cp:
        for k in range(1, len(pile) + 1): suff.add(pile[-k:])
    ends = set(); pays = collections.defaultdict(set)
    for pile in cp:
        pay, e = payments(pile, rank); ends.add(e)
        for c, v in pay.items(): pays[c].add(v)
    H = all(pile in suff for pile in tp)
    H1 = all(payments(pile, rank)[1] in ends for pile in tp)
    H2 = all(v in pays[c] for pile in tp for c, v in payments(pile, rank)[0].items())
    return len(tp), H, H1, H2


def main():
    deals = []
    for f in sys.argv[1:]:
        for l in open(f):
            for w in l.split():
                if '/' in w and set(w) <= set('-JQKA/'):
                    a, _, b = w.partition('/')
                    if len(a) == len(b) and '/' not in b: deals.append(w)
    deals = list(dict.fromkeys(deals)); random.Random(3).shuffle(deals); deals = deals[:5000]
    c = collections.Counter(); tl = collections.Counter(); bad = []
    with mp.Pool(4) as pool:
        for d, r in zip(deals, pool.imap(check, deals, chunksize=64)):
            if r is None: c['not infinite'] += 1; continue
            n, H, H1, H2 = r; c['deals'] += 1; tl[min(n, 15)] += 1
            c['H holds'] += H; c['H1 holds'] += H1; c['H2 holds'] += H2
            if not H and len(bad) < 5: bad.append(d)
    print(dict(c)); print('transient length (tricks):', sorted(tl.items())); print('H fails, examples:', bad)


if __name__ == '__main__':
    main()
