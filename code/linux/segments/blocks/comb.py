import sys, collections
B = [l.strip() for l in open('blocks52.txt')]
def vec(s): return (s.count('J'), s.count('Q'), s.count('K'), s.count('A'), len(s))
by = collections.defaultdict(list)
for s in B: by[vec(s)].append(s)
V = sorted(by)
tot = 0; out = open('pos52.txt', 'w')
# triples x <= y <= z (by index in sorted list), need J=3 Q=4 K=4 A=4 len=49; both cyclic orders
idx = {s: i for i, s in enumerate(sorted(B))}
vs = sorted(by)
for i, v in enumerate(vs):
    for w in vs[i:]:
        r = (3 - v[0] - w[0], 4 - v[1] - w[1], 4 - v[2] - w[2], 4 - v[3] - w[3], 49 - v[4] - w[4])
        if r not in by or r < w: continue
        for x in by[v]:
            for y in by[w]:
                if v == w and y < x: continue
                for z in by[r]:
                    if r == w and z < y: continue
                    out.write(x + y + z + '-/J-\n'); tot += 1
                    if not (x == y or y == z or x == z): out.write(x + z + y + '-/J-\n'); tot += 1
print('positions', tot)
