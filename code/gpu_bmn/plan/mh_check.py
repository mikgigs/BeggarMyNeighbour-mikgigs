"""Distinct cycles among minhand_enum2 hits: mh_check.py COURTS SIZE HITS...  prints 'cycles N known K' (K = in the master file)."""
import sys
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from cycle_surgery import key
c, z = sys.argv[1], sys.argv[2]
cyc = set()
for f in sys.argv[3:]:
    for l in open(f):
        w = l.split()
        if w and "/" in w[0]:
            b, s = w[0].split("/"); m = int(w[1]) if len(w) > 1 and w[1] in "01" else 0
            st = ps.loop_of((b, s, m))
            if st: cyc.add(key(st))
known = set()
for l in open(ps.MASTER):
    w = l.split()
    if len(w) > 3 and w[0] == c and w[1] == z and "/" in w[3]:
        x, y = w[3].split("/"); st = ps.loop_of((x, y, 0))
        if st: known.add(key(st))
print(f"cycles {len(cyc)} known {len(cyc & known)} of {len(known)} in the master file")
