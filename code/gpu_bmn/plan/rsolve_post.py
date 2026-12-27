"""Block-solver hits of a reduced pack (three court ranks) -> cycles -> equal deals, compared with the known deals of that pack
(2026-11-10: the solver on the 3-rank gaps). Each distinct cycle is rewound with the limits of
rewind_long.py (600 s, 4M states). Usage, from the project root:
    rsolve_post.py PACK N THREADS OUT HITS...      e.g. rsolve_post.py JJJQQQAAA 50 18 out.txt c3mol/r_*.infinite.txt
Prints one line per cycle as it finishes, then a summary; new deals (replayed infinite, not in DEALS_PACK_N.txt) go to OUT."""
import multiprocessing, os, sys, time
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from cycle_surgery import key
from rewind_long import rewind, closest
from reduced_hunt import D


def main():
    pack, n, threads, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    cyc = {}
    for f in sys.argv[5:]:
        for l in open(f):
            w = l.split()
            if w and "/" in w[0]:
                a, b = w[0].split("/")
                st = ps.loop_of((a, b, 0))
                if st:
                    cyc.setdefault(key(st), st)
    known_file = f"{D}/DEALS_{pack}_{n}.txt"
    known = set(l.split()[0] for l in open(known_file) if l.strip()) if os.path.exists(known_file) else set()
    known_cyc = {}
    for d in known:
        a, b = d.split("/")
        st = ps.loop_of((a, b, 0))
        if st:
            known_cyc.setdefault(key(st), st)
    print(f"{pack} {n}: {len(cyc)} distinct cycles from the hits; known: {len(known)} deals in {len(known_cyc)} cycles, "
          f"{len(set(cyc) & set(known_cyc))} of them among the hits", flush=True)
    found, t0 = set(), time.time()
    with multiprocessing.Pool(threads, maxtasksperchild=1) as pool:
        for i, (_, _, near, tricks, deals, why, states, sec) in enumerate(
                pool.imap_unordered(rewind, [(pack, n, st) for st in cyc.values()]), 1):
            found.update(deals)
            print(f"  {i}/{len(cyc)}: cycle of {tricks} tricks, closest hand {near}: {why}, {states} states, {sec:.0f} s, "
                  f"{len(deals)} equal deals", flush=True)
    new = sorted(found - known)
    with open(out, "w") as f:
        f.write("".join(d + "\n" for d in new))
    print(f"{pack} {n}: {len(found)} equal deals reached, {len(found & known)} known, {len(new)} new (in {out}), "
          f"{time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
