"""Random-sampling hunt for infinite equal deals at every even size that the complete searches did not reach.
Pass 1: up to 1e9 deals per pack and size, stop after 5 candidates. Later passes: more deals where nothing was found.
Every candidate is replayed to a repeated position (verify.py); only verified deals are kept, in hunt/C_S_n.txt.
Results: hunt_sample.tsv (one line per run). Usage: python3 hunt_sample.py PASS SAMPLES"""
import itertools, os, subprocess, sys, time

PASS, SAMPLES = int(sys.argv[1]), int(float(sys.argv[2]))
OUT = "hunt_sample.tsv"
os.makedirs("hunt", exist_ok=True)
complete = set()
for line in open("results_subsets.tsv"):
    f = line.split("\t")
    if f[0] != "c": complete.add((int(f[0]), f[1], int(f[2])))
found = set()
if os.path.exists(OUT):
    for line in open(OUT):
        f = line.rstrip("\n").split("\t")
        if f[0] != "pass" and int(f[6]) > 0: found.add((int(f[1]), f[2], int(f[3])))
        if f[0] != "pass" and f[4].isdigit() and int(f[4]) >= SAMPLES * 0.99: found.add((int(f[1]), f[2], int(f[3])))  # already sampled this deep
else:
    open(OUT, "w").write("pass\tc\tranks\tn\tsampled\tcandidates\tverified\tcycles\tseconds\tcycle_info\n")

targets = []
for c, r in ((4, 2), (3, 3), (4, 3)):
    for S in itertools.combinations("JQKA", r):
        S = "".join(S)
        for n in range(c * r + 2 + (c * r) % 2, 53, 2):   # even sizes only (c=3 x 3 ranks = 9 courts gave odd n in pass 1)
            if (c, S, n) not in complete and (c, S, n) not in found:
                targets.append((c, S, n))
print(len(targets), "targets", flush=True)
open("hunt_sample.targets", "w").write(f"{PASS} {len(targets)} {SAMPLES}\n")   # read by status.py
env = dict(os.environ, OMP_NUM_THREADS="24")
for c, S, n in targets:
    courts = "".join(ch * c for ch in S)
    cand = f"hunt/cand_{c}_{S}_{n}.txt"
    t0 = time.time()
    r = subprocess.run(["./subset_sample", str(n), courts, str(SAMPLES), "5", str(PASS * 1000 + n), cand],
                       capture_output=True, text=True, env=env).stdout
    sampled = r.split("sampled=")[1].split()[0] if "sampled=" in r else "?"
    ncand = r.split("candidates=")[1].split()[0] if "candidates=" in r else "?"
    inf = f"hunt/{c}_{S}_{n}.txt"
    tmp = inf + ".new"
    v = subprocess.run(["python3", "verify.py", cand, tmp], capture_output=True, text=True).stdout
    nver = int(v.split("verified infinite ")[1].split(",")[0]) if "verified infinite" in v else 0
    ncyc = v.split("cycles ")[1].split(",")[0] if "cycles " in v else "0"
    info = v.split("hand) ")[1].strip() if "hand) " in v else ""
    if nver:
        old = set(open(inf).read().split()) if os.path.exists(inf) else set()
        old |= set(open(tmp).read().split())
        open(inf, "w").write("".join(d + "\n" for d in sorted(old)))
    os.remove(tmp)
    with open(OUT, "a") as f:
        f.write(f"{PASS}\t{c}\t{S}\t{n}\t{sampled}\t{ncand}\t{nver}\t{ncyc}\t{time.time() - t0:.0f}\t{info}\n")
    print(f"pass {PASS} c={c} {S} n={n}: sampled {sampled}, verified infinite {nver}, cycles {ncyc}, {time.time() - t0:.0f}s", flush=True)
