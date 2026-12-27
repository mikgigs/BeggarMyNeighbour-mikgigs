import sys, collections, glob, re
sys.path.insert(0, './code/linux/skeletons')
exec(open('cen_win.py').read().split('def log')[0].replace("os.makedirs(O, exist_ok=True); ", "") )
from multiprocessing import Pool
def one(l):
    n, k, B = l.rstrip('\n').split('\t'); kk, s = cb.skel_of(k); return int(n), k, s
known = set(); kskel = set()
for f in glob.glob(S + 'cenwin/skel_n*.tsv'):
    n = int(f.rsplit('_n', 1)[1][:-4])
    for l in open(f): s = l.split('\t')[0]; known.add(s.replace('-', '')); kskel.add((n, s))
G = R + 'code/linux/growth/sizes/pattern/'
for fn in glob.glob(G + '**/*skeletons*.txt', recursive=True):
    for l in open(fn):
        x = l.rstrip('\n').split('\t')
        if len(x) >= 3 and x[0] == PACK and x[1].isdigit(): known.add(x[2].replace('-', '')); kskel.add((int(x[1]), x[2]))
        elif len(x) >= 2 and x[0].isdigit(): known.add(x[1].replace('-', '')); kskel.add((int(x[0]), x[1]))
with Pool(10) as pool: res = [y for y in pool.imap_unordered(one, open('modules/new_cycles.tsv'), chunksize=64) if y[2]]
newsk = {(n, s) for n, k, s in res if (n, s) not in kskel}
newp = collections.defaultdict(set)
for n, s in newsk:
    p = s.replace('-', '')
    if p not in known: newp[p].add(n)
print(len(res), 'new cycles;', len(newsk), 'new skeletons; by size', dict(sorted(collections.Counter(n for n, s in newsk).items())))
print(len(newp), 'NEW PATTERNS:')
for p, ns in sorted(newp.items(), key=lambda t: -max(t[1])): print(f'  {p:22s} sizes {sorted(ns)}')
big = [(n, k, s) for n, k, s in res if n >= 48]
print('cycles at 48-52:'); [print(f'  {n} {s} {"NEW PATTERN" if s.replace("-","") not in known else ("new skeleton" if (n,s) not in kskel else "known skeleton")}') for n, k, s in sorted(big)]
open('modules/new_skeletons.tsv', 'w').write(''.join(f'{n}\t{s}\t{s.replace("-", "")}\n' for n, s in sorted(newsk)))
