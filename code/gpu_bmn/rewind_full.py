"""Rewind every cycle in a hits file to even deals, and report which cycles were rewound to the end.

Usage: rewind_full.py SIZE HITS DEALS_OUT SECONDS_PER_CYCLE [TOTAL_SECONDS]
Each line of HITS holds a position handA/handB with the first hand to move; H in it stands for K or A. Deals not in the master file are written.
"""
import collections
import multiprocessing as mp
import os
import sys
import time

sys.path.insert(0, "gpu_bmn")
import cpu_jobs  # noqa: E402
import process_skeleton as ps  # noqa: E402


def one(job):
    st, half, seconds = job
    deals, complete = ps.rewind(st, half, seconds)
    good = {d for d in deals if ps.loop_of((d[:half], d[half:], 0))}
    assert good == deals, "a rewound deal did not loop"
    return len(st), deals, complete


def main():
    size, hits, out_path, seconds = int(sys.argv[1]), sys.argv[2], sys.argv[3], float(sys.argv[4])
    total = float(sys.argv[5]) if len(sys.argv) > 5 else 1e12
    half = size // 2
    known = set()
    for line in open(ps.MASTER, encoding="utf-8"):
        if not line.startswith("#"):
            f = line.split()
            if f[:2] == [os.environ.get("BMN_COURTS", "4"), str(size)]:
                known.add(f[3].replace("/", ""))
    loops = {}
    for line in open(hits):
        for word in line.split():
            if "/" in word:
                x, y = ps.real_deck(word).split("/")
                st = ps.loop_of((x, y, 0))
                if st:
                    loops.setdefault(min(ps.norm(s) for s in st), st)
    t0 = time.time()
    done = reach = cut = 0
    reach_tricks = collections.Counter()
    alldeals, fresh = set(), set()
    with mp.Pool(4) as pool, open(out_path, "w") as out:
        for tricks, deals, complete in pool.imap_unordered(one, [(st, half, seconds) for st in loops.values()]):
            done += 1
            cut += not complete
            if deals:
                reach += 1
                reach_tricks[tricks] += 1
                alldeals |= deals
                new = deals - known - fresh
                fresh |= new
                out.write(f"# cycle {tricks} tricks, deals {len(deals)}\n")
                for d in sorted(new):
                    out.write(f"{d[:half]}/{d[half:]}\n")
                out.flush()
            if time.time() - t0 > total:
                pool.terminate()
                break
    text = (f"size {size}: rewound {done} of {len(loops)} cycles, stopped at the time limit {cut}; reachable {reach} "
            f"{sorted(reach_tricks.items())}; even deals {len(alldeals)}, not in master {len(fresh)}")
    print(text)
    cpu_jobs.summary(f"Rewinding solve_blocks cycles, courts={os.environ.get("BMN_COURTS", "4")} size {size}, {seconds:g} s per cycle", text)


if __name__ == "__main__":
    main()
