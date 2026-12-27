"""General Jack jump: 'J' + maximal run of k blanks -> (k-2) blanks + 'J--', on every position of every census cycle."""
import sys, re
from collections import Counter, defaultdict
sys.path.insert(0, './code/gpu_bmn')
import process_skeleton as ps
census = {}
for l in open('./results/standard_pack/deals_52_all.txt'):
    d = l.strip().replace('/', '')
    if d:
        st = ps.loop_of((d[:26], d[26:], 0)); census.setdefault(min(ps.norm(s) for s in st), st)
fam = lambda T: '31' if T in (31, 62) else '13'
per = defaultdict(lambda: defaultdict(Counter))   # k -> cycle -> outcome
target = defaultdict(set)
for c, st in census.items():
    for (a, b, p) in st:
        for side, h in ((0, a), (1, b)):
            for m in re.finditer(r'J(-{3,})(?!-)', h):
                k = len(m.group(1)); i = m.start()
                h2 = h[:i] + '-' * (k - 2) + 'J--' + h[m.end():]
                new = (h2, b, p) if side == 0 else (a, h2, p)
                st2 = ps.loop_of(new)
                out = 'ends'
                if st2:
                    c2 = min(ps.norm(s) for s in st2)
                    out = 'census' if c2 in census else 'NEW'
                    target[(k, c)].add((c2, len(st2)))
                per[k][c][out] += 1
for k in sorted(per):
    kinds = Counter()
    for c, o in per[k].items():
        kinds[(fam(len(census[c])), 'always' if len(o) == 1 else 'mixed', '+'.join(sorted(o)))] += 1
    print(f'run {k:2d}:', dict(kinds))
two = Counter()
for (k, c), tg in target.items():
    two[(k, len(tg), all(T2 == len(census[c]) for _, T2 in tg))] += 1
print('jump targets per source cycle (run, #distinct targets, same period):', dict(two))
