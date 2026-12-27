"""Step 1: the Jack jump along the 20-blank run in the 13-family. Which jumps keep a cycle?"""
import sys, re
from collections import Counter, defaultdict
sys.path.insert(0, './code/gpu_bmn')
import process_skeleton as ps

census = {}
for l in open('./results/standard_pack/deals_52_all.txt'):
    d = l.strip().replace('/', '')
    if not d:
        continue
    st = ps.loop_of((d[:26], d[26:], 0))
    c = min(ps.norm(s) for s in st)
    census.setdefault(c, st)
cid = {c: i for i, c in enumerate(sorted(census))}

rows = []
for c, st in census.items():
    T = len(st)
    if T in (31, 62):
        continue
    for t, (a, b, p) in enumerate(st):
        for side, h in ((0, a), (1, b)):
            for m in re.finditer(r'J(-{20})(?!-)', h):
                i = m.start()
                h2 = h[:i] + '-' * 18 + 'J--' + h[m.end():]
                new = (h2, b, p) if side == 0 else (a, h2, p)
                st2 = ps.loop_of(new)
                res = 'cycle' if st2 else 'ends'
                c2 = min(ps.norm(s) for s in st2) if st2 else None
                rows.append(dict(cyc=cid[c], T=T, t=t, leader=(side == p), depth=i, hand=len(h),
                                 after=h[m.end():m.end() + 6], before=h[max(0, i - 6):i],
                                 other=len(b if side == 0 else a), res=res, T2=len(st2) if st2 else 0,
                                 same=(c2 == c)))

print('positions with J + 20 blanks:', len(rows), Counter(r['res'] for r in rows))
for feat in ('leader', 'after', 'before', 'hand', 'depth'):
    tab = defaultdict(Counter)
    for r in rows:
        tab[r[feat]][r['res']] += 1
    pure = sum(1 for v in tab.values() if len(v) == 1)
    print(f'\n{feat}: {len(tab)} values, {pure} of them decide the outcome alone')
    for k, v in sorted(tab.items(), key=lambda kv: -sum(kv[1].values()))[:8]:
        print('   ', repr(k), dict(v))
print('\ncycle outcomes: same cycle', sum(r['same'] for r in rows if r['res'] == 'cycle'),
      'other cycle', sum(not r['same'] for r in rows if r['res'] == 'cycle'))
print('period change T -> T2:', Counter((r['T'], r['T2']) for r in rows if r['res'] == 'cycle'))
# per cycle: how many of its positions allow the jump
per = defaultdict(Counter)
for r in rows:
    per[r['cyc']][r['res']] += 1
print('per cycle (cycle, ends) counts:', Counter((v['cycle'], v['ends']) for v in per.values()).most_common(8))
