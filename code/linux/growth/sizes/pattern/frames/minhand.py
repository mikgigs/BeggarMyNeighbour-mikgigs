"""Minimum-hand lemma check: for both hands of every sample cycle, at each state where the hand is at its cycle minimum:
the other player leads, the hand wins the next trick, the hand ends with c + pen(c) blanks; the forms of the minimum."""
import collections
exec(open('rung.py').read().split('\ndef one(')[0])
from multiprocessing import Pool
def one(x):
    n, s, p, r, m = x
    if int(m) < 0: return None
    st = cyc(s); L = len(st); out = []
    for H in (0, 1):
        sz = [len(t[H]) for t in st]; mn = min(sz)
        for k in range(L):
            if sz[k] != mn: continue
            a, b, q = st[k]; h = (a, b)[H]
            pile, w = trick(a, b, q)
            cs = [i for i, c in enumerate(h) if c != '-']
            tail_ok = bool(cs) and len(h) - 1 - cs[-1] == PEN[h[cs[-1]]]
            out.append((mn, h, q != H, w == H, tail_ok)); break
    return r == 'True', out
R = [l.rstrip('\n').split('\t') for l in open('ceil_s.tsv')]
with Pool(10) as pool: res = [y for y in pool.imap_unordered(one, R) if y]
allm = [o for r, out in res for o in out]
print('hand minima checked:', len(allm), '| other player leads:', sum(o[2] for o in allm), '| hand wins next trick:', sum(o[3] for o in allm),
      '| ends with c + pen(c) blanks:', sum(o[4] for o in allm))
sm = [min(out, key=lambda o: o[0]) for r, out in res]
print('smaller-hand minimum forms:', collections.Counter(o[1] for o in sm).most_common(10))
print('bigger-hand minimum sizes:', sorted(collections.Counter(max(out, key=lambda o: o[0])[0] for r, out in res).items())[:12])
