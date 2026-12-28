"""Rings for any pack (block theorem): the J- class position  b1 b2 ... bm - / J-  with m = (Jacks - 1) strict one-Jack
periodic blocks whose A, K, Q counts add up to the pack's and whose lengths add up to N - 3.
Usage: python3 ringpack.py PACK N [count] [BLOCKS.gz]   (PACK e.g. AAAJJJKKKQQQ; 'count' prints the number of rings only)
Packs without Jacks: the Queen takes the Jack's role - (Queens - 1) one-Queen blocks + '--' / 'Q--' (BLOCKS = a list of
one-Queen blocks with K and A only, e.g. from qsearch.c).
Output: one position per line, to pipe into cyckeys. Blocks default: blocks_known_23029.txt.gz (strict, one Jack)."""
import sys, gzip, collections, os
pack = sys.argv[1]; n = int(sys.argv[2]); count = len(sys.argv) > 3 and sys.argv[3] == 'count'
f = sys.argv[4] if len(sys.argv) > 4 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blocks_known_23029.txt.gz')
NOJ = pack.count('J') == 0
C, TAIL, REG = ('Q', '--', 'Q--') if NOJ else ('J', '-', 'J-')
need = (pack.count('A'), pack.count('K'), 0 if NOJ else pack.count('Q')); m = pack.count(C) - 1
if m < 1: sys.exit('pack needs at least 2 of its cheapest court')
G = collections.defaultdict(list)
for l in gzip.open(f, 'rt'):
    b = l.strip()
    if b and b.count(C) == 1 and (not NOJ or 'J' not in b):
        s = (b.count('A'), b.count('K'), 0 if NOJ else b.count('Q'), len(b))
        if all(s[i] <= need[i] for i in range(3)): G[s].append(b)
sigs = list(G); total = 0; out = sys.stdout
def rec(k, rest, parts):
    global total
    if k == m - 1:   # last block: its signature is forced
        t = rest
        if t not in G: return
        if count: total += prod(parts) * len(G[t]); return
        emit(parts + [t]); return
    for s in sigs:
        r = tuple(rest[i] - s[i] for i in range(4))
        if min(r) < 0: continue
        rec(k + 1, r, parts + [s])
def prod(parts):
    p = 1
    for s in parts: p *= len(G[s])
    return p
def emit(parts):
    def go(i, acc):
        if i == len(parts): out.write(acc + TAIL + '/' + REG + '\n'); return
        for b in G[parts[i]]: go(i + 1, acc + b)
    go(0, '')
rec(0, need + (n - len(TAIL) - len(REG),), [])
if count: print(pack, n, total)
