"""Family walk of a pack from seed cycles to closure (2026-11-17). CPU, resumable by level.

Neighbours of a cycle (smallest position): one blank inserted or removed anywhere (sizes NMIN..NMAX), and every other
placement of its non-Jack courts on the same places (Jacks and blanks fixed). Level 0 = the seeds (bank cycles of PACK
at sizes SEEDMIN..SEEDMAX). Every new cycle at an even GAP size is rewound completely at once; its infinite deals are
written to OUT/deals_<n>.txt. Levels in OUT/level_k.txt (a complete level has level_k.done and is re-read on restart).
All cycles are banked at the end of each level (source walk_<PACK>_20261117).
BMN_JMOVE=D: also move one Jack by swapping it with a card up to D places away in the same hand.
Usage (project root): python -u gpu_bmn/plan/family_walk.py PACK NMIN NMAX SEEDMIN SEEDMAX GAPS THREADS
  GAPS = comma-separated even sizes, e.g. 44,46
"""
import itertools, json, multiprocessing, os, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
import process_skeleton as ps
from cycle_bank import add

PACK, NMIN, NMAX, SMIN, SMAX = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
GAPS = {int(x) for x in sys.argv[6].split(",")}; THREADS = int(sys.argv[7])
JMOVE = int(os.environ.get("BMN_JMOVE", "0"))
OUT = f"gpu_bmn/plan/walk/{PACK}_{NMIN}_{NMAX}" + (f"_j{JMOVE}" if JMOVE else "")
NONJ = sorted(c for c in PACK if c != "J")
PERMS = sorted(set(itertools.permutations(NONJ)))


def key_of(p):
    st = ps.loop_of((p[0], p[1], 0))
    return min("/".join(ps.norm(s)) for s in st) if st else None


def nbrs(k):
    a, b = k.split("/"); n = len(a) + len(b); out = set()
    for side in (0, 1):
        h = (a, b)[side]; cand = set()
        if n < NMAX:
            cand |= {h[:i] + "-" + h[i:] for i in range(len(h) + 1)}
        if n > NMIN:
            cand |= {h[:i] + h[i + 1:] for i in range(len(h)) if h[i] == "-" and len(h) > 1}
        for hh in cand:
            x = key_of((hh, b) if side == 0 else (a, hh))
            if x:
                out.add(x)
    s = a + b
    if JMOVE:   # Jack-skeleton moves: one Jack swapped with a card 1..JMOVE places away in the same hand
        for lo, hi in ((0, len(a)), (len(a), len(s))):
            for i in range(lo, hi):
                if s[i] != "J":
                    continue
                for d in range(1, JMOVE + 1):
                    for j in (i - d, i + d):
                        if lo <= j < hi and s[j] != "J":
                            t = list(s); t[i], t[j] = t[j], t[i]; t = "".join(t)
                            x = key_of((t[:len(a)], t[len(a):]))
                            if x:
                                out.add(x)
    slots = [i for i, c in enumerate(s) if c in "QKA"]
    for p in PERMS:
        t = list(s)
        for i, c in zip(slots, p):
            t[i] = c
        t = "".join(t); x = key_of((t[:len(a)], t[len(a):]))
        if x:
            out.add(x)
    return out


def deals_of(k):
    a, b = k.split("/"); n = len(a) + len(b); st = ps.loop_of((a, b, 0))
    d, complete = ps.rewind(st, n // 2, 1e9)
    return k, n, sorted(x for x in d if ps.loop_of((x[:n // 2], x[n // 2:], 0))), complete


def main():
    os.makedirs(OUT, exist_ok=True)
    say = lambda m: (print(f"{time.strftime('%m-%d %H:%M')} {m}", flush=True),
                     open(f"{OUT}/report.txt", "a").write(f"{time.strftime('%m-%d %H:%M')} {m}\n"))
    levels = []; k = 0
    while os.path.exists(f"{OUT}/level_{k}.done"):
        levels.append([l.strip() for l in open(f"{OUT}/level_{k}.txt") if l.strip()]); k += 1
    if not levels:
        seeds = set()
        for f in ("gpu_bmn/plan/cycle_bank.jsonl", "gpu_bmn/plan/cycle_bank_inbox.jsonl"):
            for l in open(f):
                if f'"{PACK}"' in l:
                    j = l.find('"key": "'); kk = l[j + 8:l.index('"', j + 8)]
                    if SMIN <= len(kk) - 1 <= SMAX:
                        seeds.add(kk)
        seeds = sorted(seeds)
        open(f"{OUT}/level_0.txt", "w").write("".join(x + "\n" for x in seeds)); open(f"{OUT}/level_0.done", "w").close()
        levels = [seeds]
    seen = set(x for L in levels for x in L)
    say(f"{PACK} sizes {NMIN}-{NMAX}, gaps {sorted(GAPS)}: resume at level {len(levels) - 1}, {len(seen):,} cycles")
    with multiprocessing.Pool(THREADS) as pool:
        while levels[-1]:
            t0 = time.time(); new = set()
            for out in pool.imap_unordered(nbrs, levels[-1], chunksize=4):
                new |= out - seen
            new = sorted(new); seen |= set(new); k = len(levels)
            gap_new = [x for x in new if len(x) - 1 in GAPS]
            reach = 0
            for kk, n, d, complete in pool.imap_unordered(deals_of, gap_new, chunksize=4):
                if d:
                    reach += 1
                    with open(f"{OUT}/deals_{n}.txt", "a") as f:
                        f.write(f"# cycle {kk}\n" + "".join(f"{x[:n // 2]}/{x[n // 2:]}\n" for x in d))
            for x in new:
                add(PACK, x, f"walk_{PACK}_20261117")
            open(f"{OUT}/level_{k}.txt", "w").write("".join(x + "\n" for x in new)); open(f"{OUT}/level_{k}.done", "w").close()
            levels.append(new)
            sizes = sorted({len(x) - 1 for x in new})
            say(f"level {k}: {len(new):,} new cycles, sizes {sizes[:3]}..{sizes[-3:] if sizes else ''}, at gap sizes "
                f"{len(gap_new):,}, REACHABLE {reach} ({time.time() - t0:.0f} s)")
    say(f"closed: {len(seen):,} cycles in {len(levels) - 1} levels")


if __name__ == "__main__":
    main()
