"""3 courts, 42 (2026-11-20): one-blank steps from the bank's full-pack cycles at 41 (insert) and 43 (remove), at every
position of each cycle, every place, both hands; each result played to a repeat. Prints any 42-card cycle found."""
import glob, gzip, os, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn"))
import process_skeleton as ps
B = "./results/cycle_bank"; PK = "AAAJJJKKKQQQ"
src = {41: [], 43: []}
for f in sorted(glob.glob(f"{B}/bank_*.txt.gz")):
    for l in gzip.open(f, "rt"):
        w = l.split()
        if len(w) > 4 and w[1] == PK and w[2] in ("41", "43"): src[int(w[2])].append(w[0])
found = {}; games = 0; t0 = time.time()
for n, keys in src.items():
    for k in keys:
        x, y = k.split("/"); st = ps.loop_of((x, y, 0))
        for a, b, p in st:
            s = a + b; cut = len(a)
            cands = []
            if n == 41:
                for i in range(len(s) + 1):
                    t = s[:i] + "-" + s[i:]
                    for c in {cut, cut + 1} if i <= cut else {cut}:   # the blank joins either hand at the boundary
                        cands.append((t[:c], t[c:]))
            else:
                for i, ch in enumerate(s):
                    if ch == "-":
                        t = s[:i] + s[i + 1:]; c = cut - 1 if i < cut else cut
                        cands.append((t[:c], t[c:]))
            for u, v in cands:
                if not u or not v: continue
                games += 1; q = ps.loop_of((u, v, p))
                if q:
                    kk = min(ps.norm(z) for z in q)
                    if kk not in found: found[kk] = len(q); print("CYCLE", kk, len(q), flush=True)
    print(f"from {n}: {len(keys)} cycles done, games {games:,}, 42-card cycles {len(found)}, {time.time()-t0:.0f} s", flush=True)
