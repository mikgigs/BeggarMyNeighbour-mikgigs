# all packs with 2-4 Jacks and Q/K/A counts up to RMAX where some rank has > 4 (packs with all <= 4 were done), sizes <= 52
import os, sys
from collections import defaultdict
RMAX = int(os.environ.get('RMAX', 8)); COUNT = os.environ.get('COUNT'); NMAX = 52
pool = [l.strip() for l in open('pool_all.txt')]
by = defaultdict(list)
for s in pool: by[(s.count('Q'), s.count('K'), s.count('A'))].append(s)
for v in by: by[v].sort(key=len)
out = open('rc5.txt', 'w') if not COUNT else None; cnt = defaultdict(int)
def emit(t, pk):
    cnt[pk] += 1
    if out: out.write(t + '-/J-\n')
keys = list(by)
for j in (2, 3, 4):
  for q in range(RMAX + 1):
    for k in range(RMAX + 1):
      for a in range(RMAX + 1):
        if max(q, k, a) <= 4: continue
        pk = 'A' * a + 'J' * j + 'K' * k + 'Q' * q; budget = NMAX - 3
        if j == 2:
            for s in by.get((q, k, a), []):
                if len(s) <= budget: emit(s, pk)
        elif j == 3:
            for v in keys:
                w = (q - v[0], k - v[1], a - v[2])
                if w not in by or w < v: continue
                for x in by[v]:
                    if len(x) + len(by[w][0]) > budget: break
                    for y in by[w]:
                        if len(x) + len(y) > budget: break
                        if v == w and y < x: continue
                        emit(x + y, pk)
        else:
            for v in keys:
                for w in keys:
                    u = (q - v[0] - w[0], k - v[1] - w[1], a - v[2] - w[2])
                    if u not in by or not (v <= w <= u): continue
                    mu = len(by[u][0])
                    for x in by[v]:
                        if len(x) + len(by[w][0]) + mu > budget: break
                        for y in by[w]:
                            if len(x) + len(y) + mu > budget: break
                            if v == w and y < x: continue
                            for z in by[u]:
                                if len(x) + len(y) + len(z) > budget: break
                                if w == u and z < y: continue
                                emit(x + y + z, pk); emit(x + z + y, pk)
tot = sum(cnt.values()); print('RMAX', RMAX, 'packs', len(cnt), 'positions', tot)
for pk, c in sorted(cnt.items(), key=lambda t: -t[1])[:8]: print(' ', c, pk)
