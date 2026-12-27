"""2026-11-19 (first used on 9 new 50-card deals): for a reduced pack's GPU deals (DEALS_<PACK>_<N>.txt), find each
deal's cycle, bank every distinct cycle (cycle_bank.add, reach yes), rewind it completely backward to all equal deals
(ps.rewind), and write REWIND_<PACK>_<N>.txt; every rewound deal is replayed to confirm it is infinite.
Usage (project root): python -u gpu_bmn/plan/rewind_reduced.py PACK N [SECONDS]"""
import sys
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
import cycle_bank as cb
pack, N = sys.argv[1], int(sys.argv[2]); sec = int(sys.argv[3]) if len(sys.argv) > 3 else 3600
R = "gpu_bmn/plan/reduced"; h = N // 2
deals = [l.split()[0] for l in open(f"{R}/DEALS_{pack}_{N}.txt") if "/" in l]
cyc = {}
for d in deals:
    a, b = d.split("/"); st = ps.loop_of((a, b, 0))
    k = cb.keyinfo(a, b)
    cyc.setdefault(k[0], (st, k))
print(f"{len(deals)} GPU deals, {len(cyc)} distinct cycles", flush=True)
out = set(); ok = True
for key, (st, k) in cyc.items():
    ds, complete = ps.rewind(st, h, sec)
    ok &= complete
    cb.add(pack, key, f"rewind_reduced {pack} {N} 2026-11-19", reach="yes")
    print(f"cycle {key}: {k[1]} tricks, smallest hand {k[2]}, closest {k[3]}; rewind {'complete' if complete else 'NOT complete'}: {len(ds)} deals", flush=True)
    out |= {x[:h] + "/" + x[h:] for x in ds}
bad = [d for d in out if not ps.loop_of((d.split("/")[0], d.split("/")[1], 0))]
gpu = set(deals)
with open(f"{R}/REWIND_{pack}_{N}.txt", "w", newline="\n") as f:
    f.write("".join(d + "\n" for d in sorted(out)))
print(f"rewound deals {len(out)} ({'all complete' if ok else 'SOME NOT COMPLETE'}), replay not infinite {len(bad)}, "
      f"GPU deals among them {len(gpu & out)} of {len(gpu)}, beyond the GPU so far {len(out - gpu)}", flush=True)
