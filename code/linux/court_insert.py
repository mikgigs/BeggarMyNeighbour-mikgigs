"""Court insertion: turn reduced-pack c=3 cycles (one rank left out) into full c=3 positions by turning 3 blanks into the
missing rank, in every cycle state and every choice of 3 blanks. Play each; keep positions that loop (new full-pack
cycles?), rewind near-even loops to equal deals.
Inputs: hunt/3_<RANKS>_<n>.txt (even n), the 42-card no-Queen cycle first, then the rest by size, largest first.
Output (incremental): court_insert/loops.txt, court_insert/DEALS_<n>.txt, court_insert/progress.txt, court_insert/report.txt
Usage: NPROC=16 python3 court_insert.py [ONLY_FIRST]"""
import os, sys, glob, re, time, itertools
from multiprocessing import Pool
sys.path.insert(0, "./gpu_bmn")
from cycles import cycle_of, canon, trick
os.chdir(os.path.dirname(os.path.abspath(__file__)))
MISSING = {"JKA": "Q", "JQA": "K", "JQK": "A", "QKA": "J"}

def play_loop(st, maxt=3000):
    seen = {}; seq = []
    while st is not None and st not in seen:
        seen[st] = len(seq); seq.append(st)
        if len(seq) > maxt: return None
        st = trick(*st)
    return None if st is None else seq[seen[st]:]

def job(args):
    a, b, m, ch, combos = args
    s = a + b; out = []
    for cmb in combos:
        t = list(s)
        for i in cmb: t[i] = ch
        t = "".join(t)
        c = play_loop((t[:len(a)], t[len(a):], m))
        if c:
            out.append((f"{t[:len(a)]}/{t[len(a):]}" if m == 0 else f"{t[len(a):]}/{t[:len(a)]}", len(c),
                        max(min(len(p), len(q)) for p, q, _ in c), str(canon(c))))
    return len(combos), out

if __name__ == "__main__":
    os.makedirs("court_insert", exist_ok=True)
    inputs = []
    for f in glob.glob("hunt/3_*_*.txt"):
        S, n = re.match(r"hunt/3_(\w+)_(\d+)\.txt", f).groups(); n = int(n)
        if n % 2: continue
        seen = set()
        for d in open(f).read().split():
            c = cycle_of(d, 200000)
            if c and canon(c) not in seen: seen.add(canon(c)); inputs.append((S, n, c))
    inputs.sort(key=lambda x: (not (x[0] == "JKA" and x[1] == 42), -x[1]))
    if len(sys.argv) > 1: inputs = inputs[:int(sys.argv[1])]
    # total work
    def work(c):
        a, b, _ = c[0]; k = (a + b).count("-"); return len(c) * len(list(itertools.combinations(range(k), 3))) if k < 60 else 0
    total = sum(len(c) * (lambda k: k * (k - 1) * (k - 2) // 6)((c[0][0] + c[0][1]).count("-")) for _, _, c in inputs)
    rep = open("court_insert/report.txt", "a")
    say = lambda s: (print(s, flush=True), rep.write(s + "\n"), rep.flush())
    say(f"{time.strftime('%H:%M')} {len(inputs)} input cycles, {total} games in total")
    loops = {}; done = 0; t0 = time.time()
    with Pool(int(os.environ.get("NPROC", "16"))) as pool:
        for idx, (S, n, c) in enumerate(inputs):
            ch = MISSING[S]; tasks = []
            for a, b, m in c:
                bl = [i for i, x in enumerate(a + b) if x == "-"]
                combos = list(itertools.combinations(bl, 3))
                for i in range(0, len(combos), 500): tasks.append((a, b, m, ch, combos[i:i + 500]))
            new = 0; g0 = done
            for g, out in pool.imap_unordered(job, tasks):
                done += g
                for pos, T, cl, key in out:
                    if key not in loops:
                        loops[key] = (pos, T, cl); new += 1
                        open("court_insert/loops.txt", "a").write(f"{pos} n={n} T={T} closest={cl} from {S}_{n}\n")
                el = time.time() - t0
                open("court_insert/progress.txt", "w").write(
                    f"cycle {idx + 1}/{len(inputs)} ({S} {n} cards), games {done}/{total} ({100 * done / total:.1f}%), "
                    f"{done / el:.0f} games/s, loops found {len(loops)}, elapsed {el / 60:.1f} min, "
                    f"remaining about {(total - done) / max(1, done / el) / 60:.1f} min\n")
            say(f"{time.strftime('%H:%M')} cycle {idx + 1}/{len(inputs)} {S} {n} cards T={len(c)}: {done - g0} games, "
                f"new loops {new} (total {len(loops)}), {(time.time() - t0) / 60:.1f} min")
    # rewind near-even loops of full size to equal deals
    import process_skeleton as ps
    for key, (pos, T, cl) in loops.items():
        a, b = pos.split("/"); n = len(a) + len(b); half = n // 2
        if n % 2 or cl < half - 9: continue
        deals, complete = ps.rewind(cycle_of(pos, 200000), half, 60)
        good = [d[:half] + "/" + d[half:] for d in deals if cycle_of(d[:half] + "/" + d[half:], 200000)]
        say(f"  rewind n={n} closest={cl} T={T}: complete={complete}, EQUAL DEALS {len(good)}")
        if good: open(f"court_insert/DEALS_{n}.txt", "a").write("".join(g + "\n" for g in good))
    say(f"{time.strftime('%H:%M')} finished")
