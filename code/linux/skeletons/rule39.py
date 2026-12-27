import sys
sys.path.insert(0, '/tmp/bmn_scratch/perm')
from skel import decompose
import collections
for fn in ['frame31_cycles_not_in_census.txt', 'neigh2_52_cycles.txt']:
    tally = collections.Counter()
    for l in open(fn):
        k, T = l.split()[:2]; p, q = k.split('/')
        D = decompose({'P': p, 'Q': q, 'lead': 0})
        closest = max(min(len(a), len(b)) for a, b, _ in D['seqs'])
        dmax = max(D['d'].values()) if D['d'] else 0
        nfree = len(D['free'])
        ok = closest >= 18 and dmax <= 1
        tally[(ok, closest >= 18, dmax <= 1)] += 1
        print(fn[:7], T, 'closest', closest, 'free', nfree, 'dmax', dmax, 'RULE-PASS' if ok else 'fail')
    print(fn, dict(tally))
