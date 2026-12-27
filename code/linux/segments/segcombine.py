# segcombine.py gmap.txt N out.txt: orbits of the segment map g (lines "s g(s)"), then every combination of three orbit
# points whose cards (with the register J- and the trailing blank) make the full pack of size N, in both cyclic orders.
# Output positions "s1 s2 s3 -/J-" (tape hand first, it leads). Check them with segcheck.
import sys
from collections import defaultdict, Counter
g = dict(l.split() for l in open(sys.argv[1])); N = int(sys.argv[2])
seen = {}; orbits = []
for s in g:
    if s in seen: continue
    path = []; x = s
    while x not in seen and x in g and x not in path: path.append(x); x = g[x]
    if x in path:
        o = path[path.index(x):]
        for y in o: seen[y] = len(orbits)
        orbits.append(o)
    for y in path: seen.setdefault(y, -1)
def comp(s): c = Counter(s); return (c['-'], c['Q'], c['K'], c['A'])
by = defaultdict(list)
for i, o in enumerate(orbits): by[comp(o[0])].append(i)
target = (N - 18, 4, 4, 4); cs = sorted(by); idx = {c: i for i, c in enumerate(cs)}
with open(sys.argv[3], 'w') as f:
    for i, c1 in enumerate(cs):
        for j in range(i, len(cs)):
            c3 = tuple(t - a - b for t, a, b in zip(target, c1, cs[j]))
            if c3 not in idx or idx[c3] < j: continue
            for o1 in by[c1]:
                for o2 in by[cs[j]]:
                    for o3 in by[c3]:
                        for a in orbits[o1]:
                            for b in orbits[o2]:
                                for c in orbits[o3]:
                                    f.write(a + b + c + '-/J-\n'); f.write(a + c + b + '-/J-\n')
print(len(g), "segments,", len(orbits), "orbits")
