"""Trace infinite deals back to pattern -> skeleton -> cycle. For each deal: play into its cycle (loop_of), cycle key,
skeleton (canonical, free courts '*'), court pattern (skeleton without blanks). Prints per-pattern counts of skeletons,
cycles and deals, and cycle periods; writes 'deal cyclekey period skeleton pattern' lines.
Usage: deals_to_patterns.py WORKERS DEALFILE OUTFILE"""
import sys, collections
from multiprocessing import Pool
sys.path.insert(0, './code/linux/growth')
from fill_new import skel_of, ps, key
def one(d):
    a, b = d.split('/'); st = ps.loop_of((a, b, 0))
    if not st: return d, None, 0, None
    k = key(st); ks = k[0] + '/' + k[1]
    return d, ks, len(st), skel_of(ks)[1]
if __name__ == '__main__':
    W = int(sys.argv[1]); deals = [l.split()[0] for l in open(sys.argv[2]) if l.strip() and not l.startswith('#')]
    rows = []
    with Pool(W) as pool:
        for r in pool.imap_unordered(one, deals, chunksize=8): rows.append(r)
    bad = [r for r in rows if r[1] is None]
    per = collections.defaultdict(lambda: [set(), set(), 0, collections.Counter()])
    with open(sys.argv[3], 'w') as f:
        for d, k, t, s in sorted(r for r in rows if r[1]):
            p = s.replace('-', ''); f.write(f'{d} {k} {t} {s} {p}\n')
            e = per[p]; e[0].add(s); e[1].add(k); e[2] += 1; e[3][t] += 1
    print(f'{len(deals)} deals, {len(bad)} not looping; {len({r[1] for r in rows if r[1]})} cycles, '
          f'{len({r[3] for r in rows if r[1]})} skeletons, {len(per)} patterns')
    for p, (S, C, D, T) in sorted(per.items(), key=lambda t: -t[1][2]):
        print(f'{p:22s} skeletons {len(S):3d} cycles {len(C):4d} deals {D:5d} periods {dict(sorted(T.items()))}')
