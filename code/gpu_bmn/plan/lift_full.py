"""Lift cycles of a pack with three court ranks to the full 3-court pack, CPU only.

For every position of every source cycle, each way of turning 3 blanks into the missing rank is played to a repeat.
Every loop found is a cycle of the full pack (JQKA3) at the same size. Each new cycle is rewound to equal deals
(process_skeleton.rewind, n/2 each), and the deals are compared with ALL_INFINITE_DECKS_MASTER.txt (courts 3).
Sources: brute/analysis_cycles.txt (brute-force cycles), reduced/DEALS_<pack>_<n>.txt (equal deals), and, with --hunt, the minimal-hand hunt hits
reduced/mh_<pack>_<n>_*.txt.
Output: gpu_bmn/plan/lift/<pack>_<n>.txt (summary, cycles, new deals). Progress is printed as it goes.
Usage (project root): python -u gpu_bmn/plan/lift_full.py PACK N [--hunt] [THREADS]
"""
import glob, itertools, multiprocessing, os, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn"))
import process_skeleton as ps

REWIND_S = 120


def missing(pack):
    return next(r for r in "JQKA" if r not in pack)


def lift_job(args):
    x, y, p, add = args
    n = len(x)
    s = x + y
    found = {}
    for comb in itertools.combinations([i for i, c in enumerate(s) if c == "-"], 3):
        t = list(s)
        for i in comb:
            t[i] = add
        t = "".join(t)
        st = ps.loop_of((t[:n], t[n:], p))
        if st:
            k = min(ps.norm(q) for q in st)
            if k not in found:
                sm = [min(len(q[0]), len(q[1])) for q in st]
                found[k] = (len(st), min(sm), max(sm), st[0])
    return found


def rewind_job(args):
    k, st0, half = args
    st = ps.loop_of(st0)
    deals, complete = ps.rewind(st, half, REWIND_S)
    return k, sorted(deals), complete


def main():
    pack, n = sys.argv[1], int(sys.argv[2])
    hunt = "--hunt" in sys.argv
    nums = [a for a in sys.argv[3:] if a.isdigit()]
    threads = int(nums[0]) if nums else 12
    add = missing(pack)
    os.makedirs("gpu_bmn/plan/lift", exist_ok=True)
    out = open(f"gpu_bmn/plan/lift/{pack}_{n}{'_hunt' if hunt else ''}.txt", "w")
    say = lambda s: (print(s, flush=True), out.write(s + "\n"), out.flush())
    t0 = time.time()
    tag = f"{pack}_{n}"
    src = []
    for l in open("gpu_bmn/plan/brute/analysis_cycles.txt"):
        w = l.split()
        if w and w[0] == tag:
            src.append(w[w.index("cycle") + 1])
    f = f"gpu_bmn/plan/reduced/DEALS_{pack}_{n}.txt"
    if os.path.exists(f):
        src += [l.split()[0] for l in open(f) if "/" in l]
    if hunt:
        src += [l.split()[0] for g in glob.glob(f"gpu_bmn/plan/reduced/mh_{pack}_{n}_*.txt")
                if not g.endswith(".progress") for l in open(g) if "/" in l]
    cycles = {}
    for s in src:
        st = ps.loop_of(tuple(s.split("/")) + (0,))
        if st:
            cycles.setdefault(min(ps.norm(q) for q in st), st)
    jobs = [(a, b, p, add) for st in cycles.values() for (a, b, p) in st]
    say(f"Lift {tag} -> full 3-court pack (3 blanks -> {add}), {time.strftime('%Y-%m-%d %H:%M')}")
    say(f"source cycles {len(cycles)}, positions {len(jobs)}, placements per position about "
        f"{len(list(itertools.combinations(range(n - 9), 3))):,}")
    master = set()
    for l in open("ALL_INFINITE_DECKS_MASTER.txt"):
        w = l.split()
        if len(w) > 3 and w[0] == "3" and w[1] == str(n):
            master.add(w[3].replace("/", ""))
    say(f"master: {len(master):,} decks at 3 courts {n}")
    found = {}
    with multiprocessing.Pool(threads) as pool:
        for i, f in enumerate(pool.imap_unordered(lift_job, jobs), 1):
            for k, v in f.items():
                found.setdefault(k, v)
            if i % max(1, len(jobs) // 20) == 0 or i == len(jobs):
                say(f"  positions {i}/{len(jobs)}, full-pack cycles so far {len(found)} ({time.time() - t0:.0f} s)")
        say(f"\nfull-pack cycles found: {len(found)}")
        res = pool.map(rewind_job, [(k, v[3], n // 2) for k, v in found.items()])
    alldeals, newdeals = set(), set()
    for k, deals, complete in sorted(res, key=lambda r: -len(r[1])):
        v = found[k]
        new = [d for d in deals if d not in master]
        alldeals.update(deals)
        newdeals.update(new)
        say(f"  tricks {v[0]} smallest {v[1]} closest {v[2]} | equal deals {len(deals)} (new {len(new)}) "
            f"rewind {'complete' if complete else 'NOT complete'} | cycle {k[0]}/{k[1]}")
    say(f"\nequal deals reaching the lifted cycles: {len(alldeals)}, not in the master: {len(newdeals)}")
    for d in sorted(newdeals):
        st = ps.loop_of((d[:n // 2], d[n // 2:], 0))
        say(f"NEW {d[:n // 2]}/{d[n // 2:]} {'infinite' if st else 'NOT INFINITE'}")
    say(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
