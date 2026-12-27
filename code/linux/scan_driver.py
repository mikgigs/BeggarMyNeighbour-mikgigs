"""Run runscan on the J- junction big hands of every known 3-court cycle near the target sizes, then check hits:
replay, keep new cycles, rewind those near even to equal deals. Usage: python3 scan_driver.py R THREADS"""
import json, ast, re, subprocess, sys, os, collections
sys.path.insert(0, "./gpu_bmn")
import process_skeleton as ps
from cycles import cycle_of, canon

R, TH = sys.argv[1], sys.argv[2]
W = json.load(open("words/full.json"))
known = {r["key"] for lab, v in W.items() if lab.startswith("3_JQKA") for r in v}
templates = {}
for lab, v in W.items():
    if not lab.startswith("3_JQKA"): continue
    for r in v:
        if r["n"] < 38 or r["smallest"] != 2: continue
        a, b, m = ast.literal_eval(r["key"])
        for x, y, mm in cycle_of(f"{a}/{b}" if m == 0 else f"{b}/{a}"):
            big, small = (x, y) if mm == 0 else (y, x)
            if small != "J-": continue
            parts = re.split(r"([JQKA])", big)
            courts = "".join(parts[1::2]); runs = ",".join(str(len(parts[i])) for i in range(0, len(parts), 2))
            templates.setdefault((courts, runs), r["n"])
log = open("scan/report.txt", "a")
say = lambda s: (print(s, flush=True), log.write(s + "\n"), log.flush())
say(f"{len(templates)} junction templates from 3-court cycles of 38-52 cards, radius {R}")
for target in (42, 50):
    jobs = [(c, r, n) for (c, r), n in templates.items() if abs(n - target) <= 2 * int(R) * 1 + 4]
    say(f"target {target}: {len(jobs)} templates")
    new = {}
    for i, (c, r, n) in enumerate(sorted(jobs, key=lambda t: abs(t[2] - target))):
        outf = f"scan/t{target}_{i}.txt"
        res = subprocess.run(["./runscan", str(target), c, r, R, TH, outf], capture_output=True, text=True).stdout.strip()
        for line in open(outf):
            pos = line.split()[0]
            cyc = cycle_of(pos, 200000)
            if not cyc: continue
            k = str(canon(cyc))
            if k in known or k in new: continue
            new[k] = (pos, len(cyc), max(min(len(p), len(q)) for p, q, _ in cyc), len(cyc[0][0]) + len(cyc[0][1]))
        say(f"  {i + 1}/{len(jobs)} from {n} cards {c}: {res} | new cycles so far at {target}: {len(new)}")
    half = target // 2
    for k, (pos, T, cl, n) in sorted(new.items(), key=lambda t: -t[1][2]):
        if n != target: continue
        line = f"  NEW CYCLE n={n} T={T} closest={cl} {pos}"
        if cl >= half - 9:
            deals, complete = ps.rewind(cycle_of(pos, 200000), half, 60)
            good = [d[:half] + "/" + d[half:] for d in deals if cycle_of(d[:half] + "/" + d[half:], 200000)]
            line += f" | rewind complete={complete} EQUAL DEALS {len(good)}"
            if good: open(f"scan/DEALS_{target}.txt", "a").write("".join(g + "\n" for g in good))
        say(line)
