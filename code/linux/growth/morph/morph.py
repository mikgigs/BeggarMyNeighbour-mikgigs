"""Evolution of patterns and frames across pack sizes (full pack, even sizes 24-52), 2026-12-28.
Input: results/skelpat_fullpack_20261228.txt.gz (skelpat.c on every full-pack cycle of the bank: n key tricks reach
skeleton pattern) and code/linux/growth/patterns_fullpack_178_20261215.tsv (pattern -> frame).
Usage: python3 morph.py > morph_report.txt"""
import gzip, collections, math
R = __file__.rsplit('/code/', 1)[0] + '/'
fr = {}
for l in open(R + 'code/linux/growth/patterns_fullpack_178_20261215.tsv'):
    if not l.startswith('#'): v = l.rstrip('\n').split('\t'); fr[v[0]] = v[4]
C = collections.defaultdict(dict); RE = collections.defaultdict(dict)
for l in gzip.open(R + 'results/skelpat_fullpack_20261228.txt.gz', 'rt'):
    n, key, t, reach, sk, pat = l.split(); n = int(n)
    C[pat][n] = C[pat].get(n, 0) + 1
    if reach == 'yes': RE[pat][n] = RE[pat].get(n, 0) + 1
for p in C: fr.setdefault(p, 'NEW frame 32')
sizes = range(24, 53, 2)
print('# 1. Per size: patterns alive, born, dying, frames, cycles, concentration, reachable patterns')
print('size pats born dying frames cycles top1% top5% eff_pats reach_pats')
for n in sizes:
    al = [p for p in C if n in C[p]]; tot = sum(C[p][n] for p in al); sh = sorted((C[p][n] / tot for p in al), reverse=True)
    print(n, len(al), sum(min(C[p]) == n for p in al), sum(max(C[p]) == n and n < 52 for p in al), len({fr[p] for p in al}),
          tot, f'{100*sh[0]:.1f}', f'{100*sum(sh[:5]):.1f}', f'{math.exp(-sum(x*math.log(x) for x in sh)):.1f}', sum(1 for p in al if RE[p].get(n)))
print('\n# 2. Life spans (number of sizes alive):', sorted(collections.Counter(len(C[p]) for p in C).items()))
print('patterns with a gap in their sizes:', sum(1 for p in C if max(C[p]) - min(C[p]) + 2 != 2 * len(C[p])))
a52 = [p for p in C if 52 in C[p]]
for m in (36, 40, 44, 48):
    print(f'patterns at 52 already alive at <= {m}: {sum(min(C[p]) <= m for p in a52)} of {len(a52)}, '
          f'{sum(C[p][52] for p in a52 if min(C[p]) <= m)} of {sum(C[p][52] for p in a52)} cycles at 52')
print('\n# 3. Free courts (* in the pattern) by size: patterns min/mean/max | cycle-weighted mean | share of cycles by free courts')
for n in sizes:
    al = [p for p in C if n in C[p]]; fs = [p.count('*') for p in al]; tot = sum(C[p][n] for p in al)
    by = collections.Counter()
    for p in al: by[p.count('*')] += C[p][n]
    print(n, min(fs), f'{sum(fs)/len(fs):.1f}', max(fs), '|', f'{sum(C[p][n]*p.count("*") for p in al)/tot:.2f}', '|',
          ' '.join(f'{k}:{100*v/tot:.1f}' for k, v in sorted(by.items())))
print('\n# 4. Free courts of newborn patterns, by birth size')
for b in sorted({min(C[p]) for p in C}):
    print(b, sorted(collections.Counter(p.count('*') for p in C if min(C[p]) == b).items()))
print('\n# 5. Births: Hamming distance to the nearest pattern born earlier (patterns all have 17 characters)')
ham = lambda a, b: sum(x != y for x, y in zip(a, b))
dist = collections.Counter(); same = collections.Counter()
for p in C:
    b = min(C[p])
    if b == 24: continue
    prev = [q for q in C if min(C[q]) < b]; dm = min(ham(p, q) for q in prev); dist[dm] += 1
    same[any(fr[q] == fr[p] for q in prev if ham(p, q) == dm)] += 1
print(sorted(dist.items()), ' nearest in the same frame:', same[True], 'other frame:', same[False])
print('\n# 6. Frames: first-last size, sizes alive, cycles at 52, patterns')
F = collections.defaultdict(collections.Counter)
for p in C:
    for n, c in C[p].items(): F[fr[p]][n] += c
for f, cn in sorted(F.items(), key=lambda x: (min(x[1]), -sum(x[1].values()))):
    print(f'{f:28} {min(cn)}-{max(cn)} {len(cn)} {cn.get(52, 0)} {sum(1 for p in C if fr[p] == f)}')
