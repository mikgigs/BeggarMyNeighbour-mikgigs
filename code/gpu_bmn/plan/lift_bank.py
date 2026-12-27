"""Lift bank cycles of a three-rank pack to the full 3-court pack (2026-11-20: a cheap search for 42).
Same move as lift_full.py (every position of every source cycle, every way of turning 3 blanks into the missing rank,
played to a repeat), but the sources are the bank export results/cycle_bank (cycles lift_full.py never saw).
Usage (project root): python -u gpu_bmn/plan/lift_bank.py PACK N BANK_DIR OUT"""
import glob, gzip, os, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
import process_skeleton as ps
from lift_full import lift_job, missing
pack, n, bdir, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
key = "".join(sorted(pack)); add = missing(pack)
src = []
for f in sorted(glob.glob(f"{bdir}/bank_*.txt.gz")):
    for l in gzip.open(f, "rt"):
        w = l.split()
        if len(w) > 4 and w[1] == key and w[2] == str(n): src.append((w[0], w[4]))
pos = []
for k, rc in src:
    x, y = k.split("/"); st = ps.loop_of((x, y, 0))
    for q in st or []: pos.append((q[0], q[1], q[2], add))
t0 = time.time(); found = {}
with open(out, "w", newline="\n") as fo:
    fo.write(f"# lift {pack}_{n} -> full 3-court pack (3 blanks -> {add}); {len(src)} bank cycles, {len(pos)} positions\n")
    for i, a in enumerate(pos):
        for k, v in lift_job(a).items():
            if k not in found:
                found[k] = v; fo.write(f"CYCLE {k} tricks {v[0]} smallest {v[1]} closest {v[2]}\n"); fo.flush()
        if (i + 1) % 50 == 0 or i + 1 == len(pos):
            print(f"positions {i+1}/{len(pos)}, full-pack cycles {len(found)}, {time.time()-t0:.0f} s", flush=True)
    fo.write(f"# done: {len(found)} full-pack cycles, {time.time()-t0:.0f} s\n")
print("done", len(found))
