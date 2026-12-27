# recombine periodic segments (pper.txt) into every pack with 2..4 Jacks (not the full pack), sizes <= NMAX:
# position = s1 .. s_{j-1} "-" / "J-" (tape leads); 3 segments in both cyclic orders. COUNT=1: only count.
import sys, os
from collections import defaultdict
NMAX = int(os.environ.get('NMAX', 52)); COUNT = os.environ.get('COUNT')
seg = [l.split()[1] for l in open('pper.txt')]
by = defaultdict(list)
for s in seg: by[(s.count('Q'), s.count('K'), s.count('A'))].append(s)
def packname(j, q, k, a): return 'A' * a + 'J' * j + 'K' * k + 'Q' * q
cnt = defaultdict(int); out = {}
TARGET = set(l.strip() for l in open('targetpacks.txt'))
for j in (2, 3, 4):
  for q in range(5):
    for k in range(5):
      for a in range(5):
        if (j, q, k, a) == (4, 4, 4, 4): continue
        pk = packname(j, q, k, a); budget = NMAX - 3
        if pk not in TARGET: continue
        def emit(t):
            cnt[pk] += 1
            if not COUNT:
                if pk not in out: out[pk] = open(f'rc/{pk}.txt', 'w')
                out[pk].write(t + '-/J-\n')
        if j == 2:
            for s in by.get((q, k, a), []):
                if len(s) <= budget: emit(s)
        elif j == 3:
            for v in list(by):
                w = (q - v[0], k - v[1], a - v[2])
                if w not in by or w < v: continue
                for x in by[v]:
                    for y in by[w]:
                        if v == w and y < x: continue
                        if len(x) + len(y) <= budget: emit(x + y)
        else:
            for v in list(by):
                for w in list(by):
                    u = (q - v[0] - w[0], k - v[1] - w[1], a - v[2] - w[2])
                    if u not in by or not (v <= w <= u): continue
                    for x in by[v]:
                        for y in by[w]:
                            if v == w and y < x: continue
                            if len(x) + len(y) + min(map(len, by[u])) > budget: continue
                            for z in by[u]:
                                if w == u and z < y: continue
                                if len(x) + len(y) + len(z) <= budget: emit(x + y + z); emit(x + z + y)
tot = sum(cnt.values())
for pk, c in sorted(cnt.items(), key=lambda t: -t[1])[:15]: print(c, pk)
print('packs', len(cnt), 'positions', tot)
