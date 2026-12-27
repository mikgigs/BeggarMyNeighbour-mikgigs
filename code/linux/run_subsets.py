"""Complete searches of packs that leave out some court ranks (c copies of each rank in S, S a proper subset of JQKA).
Runs cheapest first, skips any search above MAX_DEALS. Appends one line per search to results_subsets.tsv."""
import itertools, math, os, subprocess, sys, time

MAX_DEALS = float(sys.argv[1]) if len(sys.argv) > 1 else 5e11
OUT = "results_subsets.tsv"
done = set()
if os.path.exists(OUT):
    for line in open(OUT):
        f = line.split("\t")
        if f[0] != "c": done.add((f[0], f[1], f[2]))
else:
    open(OUT, "w").write("c\tranks\tn\tdeals\tinfinite\tcycles\tlongest_finite\tseconds\texample_longest\tcycle_info\n")

jobs = []
for c in (1, 2, 3, 4):
    for r in (1, 2, 3):
        for S in itertools.combinations("JQKA", r):
            k = c * r
            orders = math.factorial(k) // math.factorial(c) ** r
            if orders > 4096: continue
            for n in range(max(4, k + (k % 2)), 53, 2):
                if n < k + 2: continue
                deals = math.comb(n, k) * orders
                if deals <= MAX_DEALS and (str(c), "".join(S), str(n)) not in done:
                    jobs.append((deals, c, "".join(S), n))
jobs.sort()
print(len(jobs), "searches, total deals %.3g" % sum(j[0] for j in jobs), flush=True)
for deals, c, S, n in jobs:
    courts = "".join(ch * c for ch in S)
    cand = f"cand/{c}_{S}_{n}.txt"; inf = f"inf/{c}_{S}_{n}.txt"
    t0 = time.time()
    r = subprocess.run(["./subset_enum", str(n), courts, "30000", cand], capture_output=True, text=True)
    line = r.stdout.strip().splitlines()[0] if r.stdout.strip() else "ERROR " + r.stderr[-200:]
    sec = time.time() - t0
    v = subprocess.run(["python3", "verify.py", cand, inf], capture_output=True, text=True).stdout.strip()
    get = lambda key: line.split(key + "=")[1].split()[0] if key + "=" in line else "?"
    ninf = v.split("verified infinite ")[1].split(",")[0] if "verified infinite" in v else "?"
    ncyc = v.split("cycles ")[1].split(",")[0] if "cycles " in v else "?"
    info = v.split("hand) ")[1] if "hand) " in v else v
    flag = " MISMATCH" if "MISMATCH" in r.stdout or "TRUNCATED" in line else ""
    with open(OUT, "a") as f:
        f.write(f"{c}\t{S}\t{n}\t{deals}\t{ninf}\t{ncyc}\t{get('longest')}\t{sec:.1f}\t{get('example')}\t{info}{flag}\n")
    print(f"c={c} {S:4s} n={n:2d} deals={deals:.3g} infinite={ninf} cycles={ncyc} longest={get('longest')} {sec:.0f}s{flag}", flush=True)
