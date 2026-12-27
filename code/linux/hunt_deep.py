"""Deeper sampling of the open two-rank c=4 sizes: up to SLICES x 1e9 random deals per target (one seed per slice),
stop a target after 5 verified infinite deals. Progress: hunt_deep.progress (target, slice, rate, ETA, hits) after every
slice (~3 min). Results: hunt_sample.tsv (pass 3 rows, one per target), deals in hunt/<c>_<ranks>_<n>.txt.
Usage: python3 hunt_deep.py [SLICES=10] [THREADS=16]"""
import os, subprocess, sys, time
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SLICES = int(sys.argv[1]) if len(sys.argv) > 1 else 10
TH = sys.argv[2] if len(sys.argv) > 2 else "16"
TARGETS = [(4, "JQ", 48), (4, "JK", 40), (4, "JK", 42), (4, "JK", 52), (4, "JA", 44), (4, "QA", 42), (4, "QA", 48),
           (4, "QA", 50), (4, "QA", 52), (4, "KA", 46), (4, "KA", 48), (4, "KA", 50), (4, "KA", 52)]
env = dict(os.environ, OMP_NUM_THREADS=TH)
log = open("hunt_deep.log", "a")
say = lambda s: (print(s, flush=True), log.write(s + "\n"), log.flush())
total = len(TARGETS) * SLICES; done_slices = 0; t0 = time.time()
say(f"{time.strftime('%m-%d %H:%M')} {len(TARGETS)} targets x up to {SLICES} slices of 1e9 deals, {TH} threads")
for ti, (c, S, n) in enumerate(TARGETS):
    courts = "".join(ch * c for ch in S); inf = f"hunt/{c}_{S}_{n}.txt"; found = set(); sampled = 0; ts = time.time()
    for s in range(SLICES):
        cand = f"hunt/cand_deep_{c}_{S}_{n}.txt"
        r = subprocess.run(["./subset_sample", str(n), courts, "1000000000", "5", str(3000000 + n * 100 + s), cand],
                           capture_output=True, text=True, env=env).stdout
        sampled += int(r.split("sampled=")[1].split()[0]) if "sampled=" in r else 0
        v = subprocess.run(["python3", "verify.py", cand, cand + ".ver"], capture_output=True, text=True).stdout
        found |= set(open(cand + ".ver").read().split()) if os.path.exists(cand + ".ver") else set()
        done_slices += 1
        el = time.time() - t0; left_slices = total - done_slices
        open("hunt_deep.progress", "w").write(
            f"target {ti + 1}/{len(TARGETS)} (c={c} {S} n={n}), slice {s + 1}/{SLICES}, sampled {sampled:.3g}, "
            f"verified infinite {len(found)}, rate {sampled / (time.time() - ts):.3g} deals/s, elapsed {el / 3600:.2f} h, "
            f"remaining at most {left_slices * el / done_slices / 3600:.1f} h (less if targets stop early)\n")
        if len(found) >= 5: total -= SLICES - s - 1; break
    if found:
        old = set(open(inf).read().split()) if os.path.exists(inf) else set()
        open(inf, "w").write("".join(d + "\n" for d in sorted(old | found)))
    with open("hunt_sample.tsv", "a") as f:
        f.write(f"3\t{c}\t{S}\t{n}\t{sampled}\t-\t{len(found)}\t-\t{time.time() - ts:.0f}\t\n")
    say(f"{time.strftime('%H:%M')} c={c} {S} n={n}: sampled {sampled:.3g}, verified infinite {len(found)}, {(time.time() - ts) / 60:.0f} min")
say(f"{time.strftime('%m-%d %H:%M')} finished")
