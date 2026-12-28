"""Patterns across sizes in the reduced packs with complete deal sets (results/brute_analysis_20261228/cycles/).
Usage: (for f in results/brute_analysis_20261228/cycles/*.txt; do grep -v '^#' $f | tr -d '\r' | awk '{print $1, "yes"}'; done)
         | skelpat 4 > red_sp.txt;  python3 red_morph.py red_sp.txt > red_morph_report.txt
Per pack and size: cycles, patterns, newborn patterns, share of cycles in patterns with every non-Jack court free,
free courts of the newborn patterns."""
import sys, collections
C = collections.defaultdict(lambda: collections.defaultdict(collections.Counter))
for l in open(sys.argv[1]):
    n, key, t, r, sk, pat = l.split(); n = int(n)
    C[''.join(sorted(c for c in key if c in 'JQKA'))][pat][n] += 1
for pack in sorted(C, key=lambda p: (len(p), p)):
    P = C[pack]; nc = sum(1 for c in pack if c != 'J')
    print(f'\n{pack} (non-Jack courts {nc})\n size cycles pats born | all-free share % | free courts of newborns')
    for n in sorted({n for p in P for n in P[p]}):
        al = [p for p in P if n in P[p]]; tot = sum(P[p][n] for p in al)
        af = sum(P[p][n] for p in al if p.count('*') == nc)
        print(f' {n:4} {tot:6} {len(al):4} {sum(min(P[p]) == n for p in al):4} | {100*af/tot:6.1f} | '
              f'{sorted(p.count("*") for p in al if min(P[p]) == n)}')
