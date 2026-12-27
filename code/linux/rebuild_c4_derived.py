"""Rebuild the full-pack (c=4) 38-52 parts of the derived files from results/words/full.json and results/decks.
Steps (argv): cycles frozen back ak family. Each step replaces only the c=4 38-52 lines of its file.
Uses the repo's own functions (code/linux). NPROC env (default 8)."""
import sys, os, json, ast, time, collections
REPO = "./"
sys.path.insert(0, REPO + "/code/linux")
from multiprocessing import Pool
_argv = sys.argv; sys.argv = sys.argv[:1]
import mine_cycles, mine_frozen, reach_back2, check_ak, check_family
sys.argv = _argv
NP = int(os.environ.get("NPROC", "8"))
LABS = [f"4_JQKA_{n}" for n in range(38, 53, 2)]
R = REPO + "/results/"
W = json.load(open(R + "words/full.json"))
jobs = [(lab, r["key"]) for lab in LABS for r in W[lab]]
say = lambda s: print(time.strftime("%H:%M:%S"), s, flush=True)

def cyc_work(j): lab, key = j; return mine_cycles.work(("full:" + lab, ast.literal_eval(key)))
def fro_work(j): lab, key = j; return mine_frozen.go(("full:" + lab, ast.literal_eval(key)))
def back_work(j):
    lab, key = j; r = reach_back2.go(key); r["label"] = lab; return r

def replace_jsonl(path, keep, new):
    old = [l for l in open(path) if keep(json.loads(l))]
    with open(path, "w") as f:
        f.writelines(old); f.writelines(json.dumps(r) + "\n" for r in new)
    say(f"{path}: kept {len(old)}, wrote {len(new)}")

def run(fn, js, chunk=4):
    out = []; t0 = time.time()
    with Pool(NP) as p:
        for i, r in enumerate(p.imap_unordered(fn, js, chunksize=chunk)):
            if r: out.append(r)
            if (i + 1) % 200 == 0 or i + 1 == len(js):
                el = time.time() - t0; say(f"  {fn.__name__} {i + 1}/{len(js)}, {el:.0f} s, ETA {el / (i + 1) * (len(js) - i - 1):.0f} s")
    return out

steps = sys.argv[1:]
FULL = {"full:" + l for l in LABS}
if "cycles" in steps:
    new = run(cyc_work, jobs); replace_jsonl(R + "cycles/cycles.jsonl", lambda r: r["label"] not in FULL, new)
if "frozen" in steps:
    new = run(fro_work, jobs); replace_jsonl(R + "cycles/frozen.jsonl", lambda r: r["label"] not in FULL, new)
if "back" in steps:
    reach_back2.DMAX = int(os.environ.get("DMAX", "10"))
    new = run(back_work, jobs, 1)
    new.sort(key=lambda r: (int(r["label"].split("_")[2]), r["key"]))
    with open(R + "reachability/back_c4_38_52.jsonl", "w") as f: f.writelines(json.dumps(r) + "\n" for r in new)
    json.dump({l: W[l] for l in LABS}, open(R + "reachability/full_c4_38_52.json", "w"))
    say(f"back_c4_38_52.jsonl: {len(new)} cycles; full_c4_38_52.json rewritten")
if "ak" in steps:
    res = run(check_ak.cyc_info, jobs, 16)
    by = collections.defaultdict(lambda: [0, 0]); viol = []
    for lab, key, T, v in res:
        by[lab][0] += 1; by[lab][1] += v
        if v: viol.append((int(lab.split("_")[2]), key, f"{lab} T={T} {key}\n"))
    p = R + "ak_families/violating_cycles.txt"
    old = [l for l in open(p) if l.split()[0] not in LABS]
    open(p, "w").writelines(old + [x[2] for x in sorted(viol)])
    p = R + "ak_families/summary.txt"; lines = open(p).readlines(); outl = []
    for l in lines:
        t = l.strip().split(":")[0]
        if t in LABS: l = f"  {t}: {by[t][0]} cycles, {by[t][1]} violate\n"
        outl.append(l)
    open(p, "w").writelines(outl); say("ak summary: " + ", ".join(f"{l} {by[l][0]}/{by[l][1]}" for l in LABS))
if "family" in steps:
    sizes = [int(x) for x in os.environ.get("FAMSIZES", "44,48").split(",")]
    fs = R + "ak_families/family_summary.txt"; pf = R + "ak_families/partial_families.txt"
    summ = open(fs).readlines(); part = open(pf).readlines()
    for n in sizes:
        deals = set()
        import gzip
        for l in gzip.open(R + f"decks/c4_n{n}.txt.gz", "rt"):
            f = l.split()
            if f and f[0] == "4": deals.add(f[3])
        reps = {}
        for d in sorted(deals): reps.setdefault(d.replace("K", "H").replace("A", "H"), d)
        todo = list(reps.values())[:3000]
        tot = full = partial = repfin = 0; pl = []
        for d, nm, ni, repinf, inf in run(check_family.fam, todo, 1):
            tot += 1; full += ni == nm
            if ni < nm:
                partial += 1; repfin += not repinf
                pl.append(f"c=4 n={n} infinite {ni}/{nm} representative_infinite={repinf} example_infinite={inf[0]}\n")
        line = f"c=4 n={n}: {tot} families{' (capped at 3000)' if len(reps) > 3000 else ''} | {full} | {partial} | {repfin}\n"
        summ = [line if l.startswith(f"c=4 n={n}:") else l for l in summ]
        part = [l for l in part if not l.startswith(f"c=4 n={n} ")] + sorted(pl)
        say(line.strip())
    open(fs, "w").writelines(summ); open(pf, "w").writelines(part)
