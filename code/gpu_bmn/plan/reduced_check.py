"""Verify subset_enum candidates: reduced_check.py CANDIDATES OUT  ->  plays each deal (hands x/y, first player leads) to an
exact repeat; writes the infinite ones to OUT and prints 'candidates N infinite M cycles K lengths [...]'."""
import collections, sys
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from cycle_surgery import key
n = 0; inf = []; cyc = {}
for l in open(sys.argv[1]):
    w = l.split()
    if not w or "/" not in w[0]:
        continue
    n += 1
    x, y = w[0].split("/"); st = ps.loop_of((x, y, 0))
    if st:
        inf.append(w[0]); cyc.setdefault(key(st), len(st))
with open(sys.argv[2], "w") as f:
    for d in inf:
        f.write(d + "\n")
print(f"candidates {n} infinite {len(inf)} cycles {len(cyc)} lengths {sorted(collections.Counter(cyc.values()).items())}")
