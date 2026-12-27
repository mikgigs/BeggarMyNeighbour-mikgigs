"""O3, test H5: every transient pile P (named cards) = [a suffix of one cycle pile] + [zero or more whole cycle piles],
i.e. cut from its end, P is a run of whole cycle piles with possibly a cycle-pile suffix in front. H5 implies H1 and H2,
hence O3. Also counted: how P splits (only a suffix / only whole piles / both), by distance from the entry."""
import sys, collections, random
sys.path.insert(0, '/tmp/bmn_scratch/o3')
from o3 import tricks
import multiprocessing as mp


def split(P, whole, suff):
    """greedy from the end: strip whole cycle piles; the rest must be empty or a cycle-pile suffix"""
    rest = P; k = 0
    while rest:
        for L in range(1, len(rest) + 1):
            if rest[-L:] in whole:
                rest = rest[:-L]; k += 1; break
        else:
            break
    if not rest: return ('whole piles only' if k else 'empty', k)
    if rest in suff: return ('suffix + whole piles' if k else 'suffix only', k)
    return ('FAILS', k)


def check(deal):
    r = tricks(deal)
    if r is None: return None
    rank, tp, cp = r
    whole = set(cp); suff = set()
    for pl in cp:
        for k in range(1, len(pl) + 1): suff.add(pl[-k:])
    return [(len(tp) - 1 - j, split(P, whole, suff)[0]) for j, P in enumerate(tp)]


def main():
    deals = []
    for f in sys.argv[1:]:
        for l in open(f):
            for w in l.split():
                if '/' in w and set(w) <= set('-JQKA/'):
                    a, _, b = w.partition('/')
                    if len(a) == len(b) and '/' not in b: deals.append(w)
    deals = list(dict.fromkeys(deals)); random.Random(5).shuffle(deals); deals = deals[:5000]
    by = collections.defaultdict(collections.Counter); ex = []
    with mp.Pool(4) as pool:
        for d, r in zip(deals, pool.imap(check, deals, chunksize=32)):
            if not r: continue
            for dist, kind in r:
                by[min(dist, 5)][kind] += 1
                if kind == 'FAILS' and len(ex) < 5: ex.append((d, dist))
    tot = collections.Counter()
    for dist in sorted(by): print('distance', dist, dict(by[dist])); tot.update(by[dist])
    print('all:', dict(tot)); print('FAILS examples:', ex)


if __name__ == '__main__':
    main()
