"""Gap analysis of patterns. A skeleton = pattern + gap vector (blanks before each court, and after the last court
of each hand). For every full-pack pattern: per gap, the values seen over all its skeletons (all sizes), which gaps
are fixed, and how skeletons of consecutive sizes are related (difference of gap vectors).
Usage: pattern_gaps.py [PACK]"""
import sys, glob, collections, os
SC = '/tmp/bmn_scratch/census/call/'
PK = sys.argv[1] if len(sys.argv) > 1 else 'AAAAJJJJKKKKQQQQ'
def gaps(s):
    out = []
    for h in s.split('/'):
        g = 0
        for c in h:
            if c == '-': g += 1
            else: out.append(g); g = 0
        out.append(g)
    return tuple(out)
pat = collections.defaultdict(list)   # pattern -> [(n, gaps, reached)]
for f in glob.glob(SC + f'skel_{PK}_n*.tsv'):
    n = int(f.rsplit('_n', 1)[1][:-4]); reach = set()
    for l in open(SC + f'{PK}_n{n}.tsv'):
        x = l.rstrip('\n').split('\t')
        if x[1] == 'yes': reach.add(x[-1])
    for l in open(f):
        sid, s = l.rstrip('\n').split('\t'); pat[s.replace('-', '')].append((n, gaps(s), sid in reach))
for p, L in sorted(pat.items(), key=lambda t: -len(t[1])):
    m = len(L[0][1]); sizes = sorted({n for n, _, _ in L})
    print(f'\n{p}  skeletons {len(L)} at sizes {sizes}, reached {sum(r for *_, r in L)}')
    cols = []
    for i in range(m):
        v = sorted({g[i] for _, g, _ in L}); cols.append(v)
    print('  gap value sets: ' + ' '.join(str(v[0]) if len(v) == 1 else '{' + ','.join(map(str, v)) + '}' for v in cols))
    # how a skeleton at n+2 relates to the nearest at n
    diffs = collections.Counter()
    byn = collections.defaultdict(list)
    for n, g, _ in L: byn[n].append(g)
    for n in sizes:
        if n + 2 not in byn: continue
        for g2 in byn[n + 2]:
            best = min(byn[n], key=lambda g: sum(abs(a - b) for a, b in zip(g, g2)))
            d = tuple(b - a for a, b in zip(best, g2))
            diffs[tuple((i, x) for i, x in enumerate(d) if x)] += 1
    if diffs: print('  n -> n+2 (nearest parent), top moves:', diffs.most_common(5))
