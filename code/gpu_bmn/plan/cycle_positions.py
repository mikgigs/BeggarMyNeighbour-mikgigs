"""One position of every known cycle of a pack, from the master file (a junction position when there is one).

Usage: cycle_positions.py COURTS SIZE OUT    prints the number of cycles
"""
import sys
sys.path.insert(0, "gpu_bmn")
import process_skeleton as ps

c, z, out = sys.argv[1], sys.argv[2], sys.argv[3]
cyc = {}
for l in open("ALL_INFINITE_DECKS_MASTER.txt"):
    w = l.split()
    if len(w) > 3 and w[0] == c and w[1] == z and "/" in w[3]:
        x, y = w[3].split("/"); st = ps.loop_of((x, y, 0))
        if st:
            cyc.setdefault(min(ps.norm(s) for s in st), st)
with open(out, "w") as f:
    for st in cyc.values():
        j = [s for s in st if min(len(s[0]), len(s[1])) == 2]
        a, b = ps.norm(j[0] if j else st[0])
        f.write(f"{a}/{b}\n")
print(len(cyc))
