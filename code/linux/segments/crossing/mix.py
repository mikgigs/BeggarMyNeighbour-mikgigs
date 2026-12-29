"""Do ring skeletons and the new pieces share crossing sequences? exact, and compatible (* against a fixed rank).
usage: mix.py RING_SKELETONS"""
from graph import *
from multiprocessing import Pool
from math import gcd
import time, pickle

def b1(a): return {s: set(v) for s, v in build(a).items()}
def par(sks, p):
    E = collections.defaultdict(set)
    for d in p.imap_unordered(b1, [sks[i::300] for i in range(300) if sks[i::300]]):
        for s, v in d.items(): E[s] |= v
    return E
def shape(s):
    m = lambda w: ''.join('-' if c == '-' else 'c' for c in w)
    t = [(m(x[0]), m(x[1])) for x in s]; n = len(t)
    d = next(d for d in range(1, n + 1) if n % d == 0 and all(t[i] == t[(i + d) % n] for i in range(n)))
    return tuple(t[:d])
def compat(a, b):
    n = len(a) * len(b) // gcd(len(a), len(b))
    if n > 5000: return None
    for i in range(n):
        for x, y in zip(a[i % len(a)][:2], b[i % len(b)][:2]):
            for c, d in zip(x, y):
                if c != d and '*' not in (c, d): return False
    return True

if __name__ == '__main__':
    t0 = time.time()
    new = sorted(set(open('sk105.txt').read().split() + open('sk_main.txt').read().split()))
    ring = sorted(set(open(sys.argv[1]).read().split()) - set(new))
    with Pool(12) as p: N = par(new, p); R = par(ring, p)
    print('new', len(new), 'ring', len(ring), 'sequences', len(N), len(R), '%.0fs' % (time.time() - t0), flush=True)
    print('ring sequences of period 1:', sorted(((s[0], len(R[s])) for s in R if len(s) == 1), key=lambda x: -x[1])[:8])
    ex = set(N) & set(R); print('exact shared sequences', len(ex))
    for s in sorted(ex, key=len)[:10]: print('  d', len(s), s[0], 'new', len(N[s]), 'ring', len(R[s]))
    G = collections.defaultdict(list)
    for s in R: G[shape(s)].append(s)
    SN = {s: shape(s) for s in N}; print('shared shapes', len(set(SN.values()) & set(G)), flush=True)
    pairs = []; unk = 0
    for s in N:
        for r in G.get(SN[s], ()):
            if r == s: continue
            c = compat(s, r); unk += c is None
            if c: pairs.append((s, r))
        if time.time() - t0 > 90: print('TIME LIMIT'); break
    print('compatible non-identical pairs', len(pairs), 'unchecked', unk, '%.0fs' % (time.time() - t0))
    for s, r in sorted(pairs, key=lambda x: len(x[0]))[:10]:
        print('  ', len(s), s[0], '|', len(r), r[0], 'pieces', len(N[s]), len(R[r]))
    pickle.dump((dict(N), dict(R), ex, pairs), open('mix.pkl', 'wb'))
