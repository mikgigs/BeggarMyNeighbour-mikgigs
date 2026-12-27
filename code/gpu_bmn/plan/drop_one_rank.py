"""4 courts -> 3 courts at the same size (2026-11-20): at every position of a 4-court cycle, turn one J,
one Q, one K and one A into blanks (4^4 = 256 ways), play each to a repeat. Every loop is a full-pack 3-court cycle.
Sample: all bank cycles with reach yes/no plus SAMPLE random unknown ones (seed 20261120). Found cycles are rewound
(process_skeleton.rewind, n/2 each, 60 s) and their deals compared with ALL_INFINITE_DECKS_MASTER.txt.
Usage (project root): python -u gpu_bmn/plan/drop_one_rank.py N SAMPLE BANK_DIR OUT [PROCS] [NEXT_SEED]
With NEXT_SEED: a new sample of SAMPLE unknown cycles, excluding the first run (known-reach + 1,500 of seed 20261120)."""
import glob, gzip, itertools, multiprocessing, os, random, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn"))
import process_skeleton as ps


def job(k):
    x, y = k.split("/"); st = ps.loop_of((x, y, 0)) or []; res = {}; g = 0
    for a, b, p in st:
        s = a + b; cut = len(a)
        idx = {r: [i for i, c in enumerate(s) if c == r] for r in "JQKA"}
        for pick in itertools.product(idx["J"], idx["Q"], idx["K"], idx["A"]):
            t = list(s)
            for i in pick:
                t[i] = "-"
            t = "".join(t); g += 1
            q = ps.loop_of((t[:cut], t[cut:], p))
            if q:
                kk = min(ps.norm(z) for z in q)
                if kk not in res:
                    res[kk] = q
    return k, g, res


def main():
    n, sample, bdir, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
    procs = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    known, unk = [], []
    for f in sorted(glob.glob(f"{bdir}/bank_*.txt.gz")):
        for l in gzip.open(f, "rt"):
            w = l.split()
            if len(w) > 4 and w[1] == "AAAAJJJJKKKKQQQQ" and w[2] == str(n):
                (unk if w[4] == "unknown" else known).append(w[0])
    random.seed(20261120); first = random.sample(unk, min(1500, len(unk)))
    if len(sys.argv) > 6:   # next batch (seed S): unknown cycles not in the first run (known + 1,500), sample of SAMPLE
        done = set(first); rest = [u for u in unk if u not in done]
        random.seed(int(sys.argv[6])); src = random.sample(rest, min(sample, len(rest))); known = []
    else:
        random.seed(20261120); src = known + random.sample(unk, min(sample, len(unk)))
    found = {}; games = 0; t0 = time.time()
    fo = open(out, "w", newline="\n")
    fo.write(f"# drop one J,Q,K,A at 4 courts {n} -> 3 courts {n}; {len(known)} known-reach + {len(src) - len(known)} "
             f"random unknown cycles, {procs} processes\n")
    print(f"{len(src)} source cycles, {procs} processes", flush=True)
    with multiprocessing.Pool(procs) as pool:
        for ci, (k, g, res) in enumerate(pool.imap_unordered(job, src, chunksize=4)):
            games += g
            for kk, q in res.items():
                if kk not in found:
                    sm = [min(len(z[0]), len(z[1])) for z in q]
                    found[kk] = (len(q), min(sm), max(sm), q)
                    fo.write(f"CYCLE {kk[0]}/{kk[1]} tricks {len(q)} smallest {min(sm)} closest {max(sm)} from {k}\n")
                    fo.flush()
                    print(f"CYCLE {kk[0]}/{kk[1]} tricks {len(q)} closest {max(sm)}", flush=True)
            if (ci + 1) % 100 == 0 or ci + 1 == len(src):
                print(f"cycles {ci + 1}/{len(src)}, games {games:,}, 3-court cycles {len(found)}, "
                      f"{time.time() - t0:.0f} s", flush=True)
    if found:
        master = set()
        for l in open("ALL_INFINITE_DECKS_MASTER.txt"):
            w = l.split()
            if len(w) > 3 and w[0] == "3" and w[1] == str(n):
                master.add(w[3])
        for kk, (T, sm, cl, q) in found.items():
            deals, comp = ps.rewind(q, n // 2, 60)
            dl = [d[:n // 2] + "/" + d[n // 2:] for d in deals]
            new = [d for d in dl if d not in master]
            fo.write(f"REWIND {kk[0]}/{kk[1]} complete {comp} deals {len(dl)} new {len(new)}\n")
            for d in new:
                fo.write(f"DEAL {d}\n")
            print(f"rewind {kk[0]}/{kk[1]}: complete {comp}, deals {len(dl)}, new {len(new)}", flush=True)
    fo.write(f"# done: {games:,} games, {len(found)} 3-court cycles, {time.time() - t0:.0f} s\n"); fo.close()
    print("done", len(found), flush=True)


if __name__ == "__main__":
    main()
