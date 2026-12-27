"""For infinite deals of a pack, list the small-hand contents at the moments the smaller hand is smallest in each cycle."""
import sys, glob, collections
from cycles import cycle_of, canon
for path in sys.argv[1:]:
    seen = {}; shapes = collections.Counter(); mins = collections.Counter()
    for line in open(path):
        d = line.strip(); c = cycle_of(d, 200000)
        k = canon(c)
        if k in seen: continue
        m = min(min(len(a), len(b)) for a, b, _ in c); seen[k] = m; mins[m] += 1
        hs = set()
        for a, b, _ in c:
            s = a if len(a) <= len(b) else b
            if len(s) == m: hs.add(s)
        for h in hs: shapes[h] += 1
    print(f"{path}: cycles {len(seen)}, smallest hand sizes {dict(sorted(mins.items()))}, shapes {shapes.most_common(6)}")
