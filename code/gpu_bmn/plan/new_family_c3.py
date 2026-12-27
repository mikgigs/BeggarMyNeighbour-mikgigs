"""Walk the new 3-court family born at 43 (odd-size search, 2026-11-16) to closure. CPU, resumable by level.

Neighbours of a cycle (smallest position): one blank inserted or removed anywhere (sizes NMIN-NMAX), and every other
placement of its Q/K/A cards on the same places (9!/(3!3!3!) = 1680; Jacks and blanks fixed). Level 0 = the seeds.
Levels in gpu_bmn/plan/new_family_c3/level_k.txt (key per line; a complete level is re-read on restart). Every cycle
goes to the cycle bank inbox. At the end, cycles at even sizes are written per size to hits_<n>.txt for rewind_full.
Usage (project root): python -u gpu_bmn/plan/new_family_c3.py [THREADS] [NMIN] [NMAX]
"""
import itertools, multiprocessing, os, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
from family_windows import cycle_from
from cycle_bank import add

D = "gpu_bmn/plan/new_family_c3"; PACK = "AAAJJJKKKQQQ"
SEEDS = ["-----------Q----KA-J-/Q-K---A-KAQJ--------J-", "-----------Q----KA-J-/Q-K---A-KAQ-J--------J-"]
PERMS = sorted(set(itertools.permutations("QQQKKKAAA")))


def key_of(p):
    st = cycle_from(p)
    return "/".join(min(st)) if st else None


def nbrs(args):
    key, nmin, nmax = args
    a, b = key.split("/"); n = len(a) + len(b); out = set()
    for side in (0, 1):
        h = (a, b)[side]
        cand = set()
        if n < nmax:
            cand |= {h[:i] + "-" + h[i:] for i in range(len(h) + 1)}
        if n > nmin:
            cand |= {h[:i] + h[i + 1:] for i in range(len(h)) if h[i] == "-" and len(h) > 1}
        for hh in cand:
            k = key_of((hh, b) if side == 0 else (a, hh))
            if k:
                out.add(k)
    s = a + b; slots = [i for i, c in enumerate(s) if c in "QKA"]
    for p in PERMS:
        t = list(s)
        for i, c in zip(slots, p):
            t[i] = c
        t = "".join(t); k = key_of((t[:len(a)], t[len(a):]))
        if k:
            out.add(k)
    return out


def main():
    threads = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    nmin = int(sys.argv[2]) if len(sys.argv) > 2 else 24; nmax = int(sys.argv[3]) if len(sys.argv) > 3 else 52
    os.makedirs(D, exist_ok=True)
    levels = []; k = 0
    while os.path.exists(f"{D}/level_{k}.txt") and os.path.exists(f"{D}/level_{k}.done"):
        levels.append([l.strip() for l in open(f"{D}/level_{k}.txt") if l.strip()]); k += 1
    if not levels:
        seeds = sorted({key_of(tuple(s.split("/"))) for s in SEEDS})
        open(f"{D}/level_0.txt", "w").write("\n".join(seeds) + "\n"); open(f"{D}/level_0.done", "w").close()
        levels = [seeds]
    seen = set(x for L in levels for x in L)
    print(f"resume at level {len(levels) - 1}: {len(seen)} cycles", flush=True)
    with multiprocessing.Pool(threads) as pool:
        while levels[-1]:
            t0 = time.time(); new = set()
            for out in pool.imap_unordered(nbrs, [(x, nmin, nmax) for x in levels[-1]], chunksize=1):
                new |= out - seen
            new = sorted(new); seen |= set(new); k = len(levels)
            open(f"{D}/level_{k}.txt", "w").write("".join(x + "\n" for x in new)); open(f"{D}/level_{k}.done", "w").close()
            levels.append(new)
            sizes = sorted({len(x) - 1 for x in new})
            print(f"level {k}: {len(new)} new cycles, sizes {sizes} ({time.time() - t0:.0f} s)", flush=True)
    by = {}
    for x in seen:
        add(PACK, x, "new_family_c3_20261117"); by.setdefault(len(x) - 1, []).append(x)
    for n, xs in sorted(by.items()):
        print(f"  size {n}: {len(xs)} cycles", flush=True)
        if n % 2 == 0:
            open(f"{D}/hits_{n}.txt", "w").write("".join(x + " 0 0\n" for x in sorted(xs)))
    print(f"closed: {len(seen)} cycles in {len(levels) - 1} levels", flush=True)


if __name__ == "__main__":
    main()
