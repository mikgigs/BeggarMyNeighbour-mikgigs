"""Post-processing of the full-pack 52 junction runs (2026-11-18, main goal: number of infinite deals at 52, full pack).
CPU, resumable per hit.

For every hit position in the given files: every distinct arrangement of its 12 non-Jack courts (Q, K, A, four each) on the
same places, Jacks and blanks fixed (34,650 distinct placements; generated as multiset permutations, not 12!), each played
to its loop. Every distinct cycle is banked (source junction52_20261118; save-all-cycles rule). Every cycle not seen before
in this run is rewound completely (process_skeleton.rewind, no time limit) and its infinite deals (equal hands, 26/26) are
written to OUT/deals_<size>.txt with a "# cycle" header (any size since 2026-11-18; the size is read from each cycle). Progress: OUT/post_done.txt (one hit per line), OUT/post_cycles.txt.
Usage (project root): python -u gpu_bmn/plan/fullpack52_post.py OUT THREADS HITFILE [HITFILE ...]
"""
import multiprocessing, os, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
import process_skeleton as ps
from cycle_bank import add

PACK = "AAAAJJJJKKKKQQQQ"


def mperms(counts):
    """All distinct sequences with the given letter counts (dict letter -> count)."""
    n = sum(counts.values())
    if n == 0:
        yield ""
        return
    for c in sorted(counts):
        if counts[c]:
            counts[c] -= 1
            for rest in mperms(counts):
                yield c + rest
            counts[c] += 1


def key(st):
    return min("/".join(ps.norm(s)) for s in st)


def placements(w):
    s = w.replace("/", ""); cut = w.index("/"); slots = [i for i, c in enumerate(s) if c in "QKA"]
    cnt = {c: sum(s[i] == c for i in slots) for c in "QKA"}
    out = set()
    for p in mperms(cnt):
        t = list(s)
        for i, c in zip(slots, p):
            t[i] = c
        t = "".join(t); st = ps.loop_of((t[:cut], t[cut:], 0))
        if st:
            out.add(key(st))
    return w, out


def deals_of(k):
    a, b = k.split("/"); h = (len(a) + len(b)) // 2; st = ps.loop_of((a, b, 0))
    d, complete = ps.rewind(st, h, 1e9)
    return k, int(complete), sorted(x for x in d if ps.loop_of((x[:h], x[h:], 0)))


def main():
    out, threads, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    os.makedirs(out, exist_ok=True)
    say = lambda m: (print(f"{time.strftime('%m-%d %H:%M')} {m}", flush=True),
                     open(f"{out}/report.txt", "a").write(f"{time.strftime('%m-%d %H:%M')} {m}\n"))
    hits = sorted({l.split()[0] for f in files for l in open(f) if "/" in l})
    df = f"{out}/post_done.txt"; done = set(l.strip() for l in open(df)) if os.path.exists(df) else set()
    cf = f"{out}/post_cycles.txt"; seen = set(l.split()[0] for l in open(cf)) if os.path.exists(cf) else set()
    todo = [h for h in hits if h not in done]
    say(f"post: {len(hits)} hit positions, {len(todo)} to do, {len(seen)} cycles already rewound, {threads} threads")
    t0 = time.time(); reach = ndeals = 0
    with multiprocessing.Pool(threads) as pool:
        for i, (w, cyc) in enumerate(pool.imap_unordered(placements, todo, chunksize=1), 1):
            new = sorted(cyc - seen); seen |= set(new)
            for k in new:
                add(PACK, k, "junction52_20261118")
            r = 0
            with open(cf, "a") as fc:
                for k, complete, d in pool.imap_unordered(deals_of, new, chunksize=1):
                    fc.write(f"{k} {complete} {len(d)}\n")
                    if d:
                        r += 1; ndeals += len(d); h = (len(k) - 1) // 2
                        with open(f"{out}/deals_{2 * h}.txt", "a") as fd:
                            fd.write(f"# cycle {k}\n" + "".join(f"{x[:h]}/{x[h:]}\n" for x in d))
            reach += r
            open(df, "a").write(w + "\n")
            say(f"[{i}/{len(todo)}] {len(cyc)} cycles from placements, {len(new)} new, {r} REACHABLE | total reachable "
                f"{reach}, deals {ndeals:,} ({time.time() - t0:.0f} s)")
    say(f"post finished: {len(seen)} cycles rewound, {reach} reachable, {ndeals:,} deals (before merging)")


if __name__ == "__main__":
    main()
