"""O3, next test. H3: each transient trick's pile (named cards, in order) lies unbroken inside a hand at some position of
the cycle. H3e: ... already at the entry position. Also: for each transient pile not intact at entry, was it replayed
(some of its cards played again) before the entry? And does H2 hold trick by trick in the strong form H2s: the courts of
the transient pile are paid exactly as in the FIRST cycle trick that plays that court?
Usage: o3b.py DEALFILE... (5,000 deals sampled)"""
import sys, collections, random
sys.path.insert(0, '/tmp/bmn_scratch/trans')
sys.path.insert(0, '/tmp/bmn_scratch/o3')
import trans as T
import multiprocessing as mp
from o3 import payments


def contains(hand, pile):
    L = len(pile)
    if L > len(hand): return False
    s = pile[0]
    for i in range(len(hand) - L + 1):
        if hand[i] == s and tuple(hand[i:i + L]) == pile: return True
    return False


def run(deal):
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
    h = [x[:] for x in h0]; mover = 0; tp = []; played_after = []
    for k in range(i):
        w, pile = T.trick(h, mover, rank, None, None, None); h[w] += pile; mover = w; tp.append(tuple(pile))
    entry = (tuple(h[0]), tuple(h[1]), mover); states = [entry]; cyc = []; n = 0
    while True:
        for _ in range(per):
            w, pile = T.trick(h, mover, rank, None, None, None); h[w] += pile; mover = w; cyc.append(tuple(pile))
            states.append((tuple(h[0]), tuple(h[1]), mover))
        n += 1
        if states[-1] == entry or n > 300: break
    # replayed before entry: a card of transient pile k is played in a later transient trick
    later = [set(c for pl in tp[k + 1:] for c in pl) for k in range(len(tp))]
    first_pay = {}
    for pl in cyc:
        pay, e = payments(pl, rank)
        for c, v in pay.items(): first_pay.setdefault(c, v)
    res = []
    for k, pl in enumerate(tp):
        ie = contains(entry[0], pl) or contains(entry[1], pl)
        ia = ie or any(contains(s[0], pl) or contains(s[1], pl) for s in states)
        rep = bool(set(pl) & later[k])
        pay, _ = payments(pl, rank)
        h2s = all(first_pay.get(c) == v for c, v in pay.items())
        res.append((len(tp) - 1 - k, ie, ia, rep, h2s))   # distance from the entry (0 = last transient trick)
    return res


def main():
    deals = []
    for f in sys.argv[1:]:
        for l in open(f):
            for w in l.split():
                if '/' in w and set(w) <= set('-JQKA/'):
                    a, _, b = w.partition('/')
                    if len(a) == len(b) and '/' not in b: deals.append(w)
    deals = list(dict.fromkeys(deals)); random.Random(4).shuffle(deals); deals = deals[:5000]
    by = collections.defaultdict(collections.Counter); ex = []
    with mp.Pool(4) as pool:
        for d, r in zip(deals, pool.imap(run, deals, chunksize=32)):
            if not r: continue
            for dist, ie, ia, rep, h2s in r:
                b = by[min(dist, 5)]; b['piles'] += 1; b['H3e intact at entry'] += ie; b['H3 intact at some cycle position'] += ia
                b['replayed before entry'] += rep; b['replayed and not intact anywhere'] += rep and not ia
                b['not replayed and not intact at entry'] += (not rep) and not ie; b['H2s first-cycle payment equal'] += h2s
                if not ia and len(ex) < 4: ex.append((d, dist))
    for dist in sorted(by): print('distance', dist, dict(by[dist]))
    print('examples not intact anywhere:', ex)


if __name__ == '__main__':
    main()
