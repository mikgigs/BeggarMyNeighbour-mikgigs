"""Post step of the 3-court gap runs (2026-11-17): distinct cycles from all hit files of one size (chunks and deferred
reruns), banked (source c3gap<n>_20261117), each rewound completely; the infinite deals go to OUT.
Usage (project root): python -u gpu_bmn/plan/c3gap_post.py SIZE OUT HITFILE [HITFILE ...]"""
import sys
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from cycle_bank import add
z, out = int(sys.argv[1]), sys.argv[2]
cyc = {}
for f in sys.argv[3:]:
    try:
        for l in open(f):
            if "/" in l:
                a, b = l.split()[0].split("/"); st = ps.loop_of((a, b, 0))
                if st: cyc.setdefault(min("/".join(ps.norm(s)) for s in st), st)
    except FileNotFoundError:
        pass
deals = set()
for k, st in cyc.items():
    add("AAAJJJKKKQQQ", k, f"c3gap{z}_20261117")
    d, complete = ps.rewind(st, z // 2, 1e9); deals |= {x for x in d if ps.loop_of((x[:z // 2], x[z // 2:], 0))}
open(out, "w").write("".join(f"{x[:z // 2]}/{x[z // 2:]}\n" for x in sorted(deals)))
print(f"g{z}: {len(cyc)} distinct cycles (banked), complete rewinding: {len(deals)} infinite deals -> {out}", flush=True)
