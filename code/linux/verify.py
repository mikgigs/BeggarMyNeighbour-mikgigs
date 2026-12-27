"""Exact check of candidate deals: play until a position repeats. Prints count of truly infinite deals and writes them."""
import sys
from cycles import cycle_of, canon
inf, cyc = [], {}
for line in open(sys.argv[1]):
    d = line.strip()
    if not d: continue
    c = cycle_of(d, maxt=200000)
    if c: inf.append(d); cyc.setdefault(canon(c), (len(c), max(min(len(a), len(b)) for a, b, m in c), min(min(len(a), len(b)) for a, b, m in c)))
open(sys.argv[2], "w").write("".join(x + "\n" for x in inf))
print(f"verified infinite {len(inf)}, cycles {len(cyc)}, (length, closest, smallest hand) {sorted(set(cyc.values()))[:12]}")
