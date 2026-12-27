"""Cycle surgery: build candidate loops at a new size from known cycles at nearby sizes.

For every position on every known cycle of size Z0 (courts C), insert (Z > Z0) or remove (Z < Z0) blanks,
two at a time, at every pair of places in the two hands, play the result until a position repeats,
and keep the distinct cycles of size Z whose closest hand is at least Z/2 - 8.
The kept cycles are written as positions "x/y" (player to move first) for rewind_full.py.

Usage: cycle_surgery.py COURTS Z OUT SRC [SRC ...]
SRC is a size in the master file, or file:PATH with one position x/y per line; only sources 2 cards away
from Z are used. SURG_LIMIT overrides the closest-hand filter Z/2 - 8. With SURG_MOVE=1 the sources are cycles of
size Z itself, and one blank is moved from one hand to the other (the hand balance changes by 2).
"""
import os, sys, collections, multiprocessing
sys.path.insert(0, "gpu_bmn")
import process_skeleton as ps


def key(st):
    return min(ps.norm(s) for s in st)


def edits(x, y, d):
    """Every way to insert (d = +2) or remove (d = -2) two blanks across the hands x and y,
    or (d = 0) to move one blank from one hand to any place in the other."""
    if d == 0:
        for i, c in enumerate(x):
            if c == "-":
                for j in range(len(y) + 1):
                    yield x[:i] + x[i + 1:], y[:j] + "-" + y[j:]
        for i, c in enumerate(y):
            if c == "-":
                for j in range(len(x) + 1):
                    yield x[:j] + "-" + x[j:], y[:i] + y[i + 1:]
        return
    if d > 0:
        for i in range(len(x) + 1):
            for j in range(i, len(x) + 1):
                yield x[:i] + "-" + x[i:j] + "-" + x[j:], y
        for i in range(len(y) + 1):
            for j in range(i, len(y) + 1):
                yield x, y[:i] + "-" + y[i:j] + "-" + y[j:]
        for i in range(len(x) + 1):
            for j in range(len(y) + 1):
                yield x[:i] + "-" + x[i:], y[:j] + "-" + y[j:]
    else:
        bx = [i for i, c in enumerate(x) if c == "-"]
        by = [i for i, c in enumerate(y) if c == "-"]
        cut = lambda s, idx: "".join(c for k, c in enumerate(s) if k not in idx)
        for a in range(len(bx)):
            for b in range(a + 1, len(bx)):
                yield cut(x, {bx[a], bx[b]}), y
        for a in range(len(by)):
            for b in range(a + 1, len(by)):
                yield x, cut(y, {by[a], by[b]})
        for a in bx:
            for b in by:
                yield cut(x, {a}), cut(y, {b})


def work(args):
    (x, y), d, limit = args
    found = {}
    for nx, ny in edits(x, y, d):
        if not nx or not ny:
            continue
        st = ps.loop_of((nx, ny, 0))
        if not st:
            continue
        if max(min(len(s[0]), len(s[1])) for s in st) < limit:
            continue
        k = key(st)
        found.setdefault(k, len(st))
    return found


def main():
    courts, z, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    files = [a[5:] for a in sys.argv[4:] if a.startswith("file:")]
    srcs = [int(a) for a in sys.argv[4:] if not a.startswith("file:")]
    limit = int(os.environ.get("SURG_LIMIT", z // 2 - 8))
    move = os.environ.get("SURG_MOVE") == "1"
    cycles = {}
    def add(deal):
        x, y = deal.split("/")
        st = ps.loop_of((x, y, 0))
        if st and len(st[0][0]) + len(st[0][1]) in ((z,) if move else (z - 2, z + 2)):
            cycles.setdefault(key(st), st)
    if srcs:
        for l in open("ALL_INFINITE_DECKS_MASTER.txt"):
            w = l.split()
            if len(w) > 3 and w[0] == str(courts) and int(w[1]) in srcs:
                add(w[3])
    for name in files:
        for l in open(name):
            w = l.split()
            if w and "/" in w[0] and not w[0].startswith("#"):
                add(w[0])
    srcs += files
    jobs = []
    for st in cycles.values():
        d = z - len(st[0][0]) - len(st[0][1])
        for s in st:
            jobs.append((ps.norm(s), d, limit))
    print(f"{len(cycles)} source cycles at sizes {srcs}, {len(jobs)} positions, closest hand >= {limit}", flush=True)
    found = {}
    with multiprocessing.Pool(4) as pool:
        for i, f in enumerate(pool.imap_unordered(work, jobs, chunksize=4)):
            for k, n in f.items():
                found.setdefault(k, n)
            if (i + 1) % 200 == 0:
                print(f"{i + 1} of {len(jobs)} positions, {len(found)} cycles", flush=True)
    with open(out, "w") as f:
        for (a, b), n in found.items():
            f.write(f"{a}/{b} {n}\n")
    print(f"cycles at size {z}: {len(found)}, by length {sorted(collections.Counter(found.values()).items())}")


if __name__ == "__main__":
    main()
