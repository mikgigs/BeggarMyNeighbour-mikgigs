"""Longer rewinds for the reduced-pack gaps still open after the minimal-hand hunts (2026-11-09):
every cycle of a gap with no equal deal, with closest hand >= n/2 - 8, is rewound for up to 10 minutes and 4M states (the hunts
used 60 s and 300,000 states). Each cycle reports why it stopped: exhausted (nothing more to find), time or states.
Output in gpu_bmn/plan/reduced/: rewind_long_report.txt, DEALS_LONG_<pack>_<n>.txt (deals verified by replay).
Usage, from the project root: rewind_long.py THREADS    or    rewind_long.py list"""
import multiprocessing, os, sys, time
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from cycle_surgery import key
from reduced_hunt import D, GAPS, GAPS_C4THREE

REPORT = f"{D}/rewind_long_report.txt"
SECONDS, STATES = 600, 4000000


def say(m):
    with open(REPORT, "a") as f:
        f.write(time.strftime("%m-%d %H:%M ") + m + "\n")


def closest(st):
    return max(min(len(x), len(y)) for x, y, _ in st)


def jobs():
    out = []
    for gaps in (GAPS, GAPS_C4THREE):
        for pack, sizes in gaps.items():
            for n in sizes:
                f = f"{D}/DEALS_{pack}_{n}.txt"
                if not os.path.exists(f) or os.path.getsize(f):
                    continue
                cyc = {}
                for g in sorted(os.listdir(D)):
                    if g.startswith(f"mh_{pack}_{n}_") and g.endswith(".txt"):
                        for l in open(f"{D}/{g}"):
                            w = l.split()
                            if w and "/" in w[0]:
                                b, s = w[0].split("/"); st = ps.loop_of((b, s, 0))
                                if st:
                                    cyc.setdefault(key(st), st)
                out += [(pack, n, st) for st in cyc.values() if closest(st) >= n // 2 - 8]
    return sorted(out, key=lambda j: (j[1], j[0]))


def rewind(job):
    """ps.rewind with the longer limits and the reason it stopped."""
    pack, n, st = job
    half = n // 2
    frontier = set(st)
    seen = set(frontier)
    found = {(a + b if p == 0 else b + a) for a, b, p in seen if len(a) == half}
    t = time.time()
    while frontier and time.time() - t < SECONDS and len(seen) < STATES:
        nxt = set()
        for s in frontier:
            for x in ps.predecessors(s):
                if x not in seen:
                    seen.add(x)
                    nxt.add(x)
                    if len(x[0]) == half:
                        found.add(x[0] + x[1] if x[2] == 0 else x[1] + x[0])
        frontier = nxt
    why = "exhausted" if not frontier else "time" if time.time() - t >= SECONDS else "states"
    deals = sorted(d[:half] + "/" + d[half:] for d in found if ps.loop_of((d[:half], d[half:], 0)))
    return pack, n, closest(st), len(st), deals, why, len(seen), time.time() - t


def main():
    todo = jobs()
    if sys.argv[1] == "list":
        c = {}
        for pack, n, st in todo:
            c[pack, n] = c.get((pack, n), 0) + 1
        print(len(todo), "cycles:", sorted(c.items(), key=lambda x: x[0][1]))
        return
    say(f"longer rewinds: {len(todo)} cycles, {SECONDS} s and {STATES} states at most each, {sys.argv[1]} threads")
    closed = set()
    with multiprocessing.Pool(int(sys.argv[1]), maxtasksperchild=1) as pool:
        for pack, n, near, tricks, deals, why, states, sec in pool.imap_unordered(rewind, todo):
            say(f"  {pack} {n}: cycle of {tricks} tricks, closest hand {near}: {why}, {states} states, {sec:.0f} s, {len(deals)} equal infinite deals")
            if deals:
                closed.add((pack, n))
                with open(f"{D}/DEALS_LONG_{pack}_{n}.txt", "a") as f:
                    f.write("".join(d + "\n" for d in deals))
    say(f"longer rewinds finished; gaps closed: {sorted(closed)}")


if __name__ == "__main__":
    main()
