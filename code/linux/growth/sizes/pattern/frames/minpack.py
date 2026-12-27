"""Across all packs of the bank: the smaller hand's minimum -- which court c ends it (c + pen(c) blanks)?
Is c always the cheapest court of the pack? Sample up to 400 cycles per (pack)."""
import gzip, glob, collections, random, sys
sys.path.insert(0, './code/linux/growth')
from fill_new import ps
from multiprocessing import Pool
PEN = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}
def one(x):
    pack, key = x; a, b = key.split('/'); st = ps.loop_of((a, b, 0))
    if not st: st = ps.loop_of((a, b, 1))
    if not st: return None
    small = min((0, 1), key=lambda H: min(len(t[H]) for t in st))
    t = min(st, key=lambda t: len(t[small])); h = t[small]
    cs = [c for c in h if c != '-']; cheap = min(set(pack), key='JQKA'.index)
    return pack, cs[-1], cheap, h
by = collections.defaultdict(list)
for f in sorted(glob.glob('./results/cycle_bank/bank_*.txt.gz')):
    for l in gzip.open(f, 'rt'):
        w = l.split()
        if len(w) > 4 and l[0] != '#': by[w[1]].append(w[0])
random.seed(2); todo = [(p, k) for p, v in by.items() for k in random.sample(v, min(400, len(v)))]
print(len(by), 'packs,', len(todo), 'cycles', flush=True)
res = collections.defaultdict(collections.Counter); ex = collections.defaultdict(list)
with Pool(10) as pool:
    for y in pool.imap_unordered(one, todo, chunksize=16):
        if not y: continue
        pack, c, cheap, h = y; res[pack][c == cheap] += 1
        if c != cheap: ex[pack].append(h)
tot = sum(v[True] for v in res.values()); bad = sum(v[False] for v in res.values())
print(f'minimum of the smaller hand ends with the pack cheapest court: {tot}; with another court: {bad}')
for p in sorted(res, key=lambda p: -res[p][False])[:12]:
    if res[p][False]: print(f'  {p:18s} cheapest {res[p][True]:4d}  other {res[p][False]:4d}  e.g. {ex[p][:3]}')
print()
for p in sorted(res, key=lambda p: (-len(p), p)):
    if len(p) >= 10: print(f'  {p:18s} cheapest {res[p][True]:4d}  other {res[p][False]:4d}  e.g. {ex[p][:2]}')
