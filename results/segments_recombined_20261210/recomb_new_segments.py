# combinations with >= 1 segment from newlong.txt, all packs with 2-4 Jacks INCLUDING the full pack, sizes <= 52
import os
from collections import defaultdict
COUNT = os.environ.get('COUNT'); NMAX = 52
new = set(l.strip() for l in open('newlong.txt'))
pool = set(l.split()[1] for l in open('pool2.txt')) | new
by = defaultdict(list)
for s in pool: by[(s.count('Q'), s.count('K'), s.count('A'))].append(s)
cnt = defaultdict(int); out = open('rc3.txt', 'w') if not COUNT else None
def emit(t, pk):
    cnt[pk] += 1
    if out: out.write(t + '-/J-\n')
for j in (2, 3, 4):
  for q in range(5):
    for k in range(5):
      for a in range(5):
        pk = 'A' * a + 'J' * j + 'K' * k + 'Q' * q; budget = NMAX - 3
        if j == 2:
            for s in by.get((q, k, a), []):
                if s in new and len(s) <= budget: emit(s, pk)
        elif j == 3:
            for v in list(by):
                w = (q - v[0], k - v[1], a - v[2])
                if w not in by or w < v: continue
                for x in by[v]:
                    for y in by[w]:
                        if v == w and y < x: continue
                        if (x in new or y in new) and len(x) + len(y) <= budget: emit(x + y, pk)
        else:
            for v in list(by):
                for w in list(by):
                    u = (q - v[0] - w[0], k - v[1] - w[1], a - v[2] - w[2])
                    if u not in by or not (v <= w <= u): continue
                    mu = min(map(len, by[u]))
                    for x in by[v]:
                        for y in by[w]:
                            if v == w and y < x: continue
                            if len(x) + len(y) + mu > budget: continue
                            xy = x in new or y in new
                            for z in by[u]:
                                if w == u and z < y: continue
                                if (xy or z in new) and len(x) + len(y) + len(z) <= budget: emit(x + y + z, pk); emit(x + z + y, pk)
print('packs', len(cnt), 'positions', sum(cnt.values()), 'full pack', cnt.get('AAAAJJJJKKKKQQQQ', 0))
