"""Check the A/K (L=2) condition of Proposition prop:swap: no King or Ace ever receives 3 blanks.
For each deal: does the CYCLE violate it? does the TRANSIENT (moves before the cycle) violate it?
Usage: NPROC=8 python3 check_ak.py   (c=4 deals at 24-30 from the master file; all full cycles from words/full.json)
Output: ak/summary.txt, ak/violating_cycles.txt, ak/transient_violations.txt"""
import os, sys, json, ast, collections
from multiprocessing import Pool
from cycles import cycle_of, canon, trick
os.chdir(os.path.dirname(os.path.abspath(__file__)))
PEN = {"J": 1, "Q": 2, "K": 3, "A": 4}

def trick_violates(a, b, mover):
    """True if in this trick a K or A has 3 blanks paid to it."""
    h = [a, b]; pos = [0, 0]; owed, pay, cur, paid = 1, False, None, 0
    while owed > 0:
        if pos[mover] >= len(h[mover]): return False
        c = h[mover][pos[mover]]; pos[mover] += 1
        if c in PEN: owed, pay, cur, paid = PEN[c], True, c, 0; mover ^= 1
        elif pay:
            owed -= 1; paid += 1
            if cur in "KA" and paid >= 3: return True
        else: mover ^= 1
    return False

def deal_info(d):
    a, b = d.split("/"); st = (a, b, 0); seen = {}; seq = []
    while st and st not in seen:
        seen[st] = len(seq); seq.append(st)
        if len(seq) > 200000: return None
        st = trick(*st)
    if st is None: return None
    k = seen[st]; cyc = seq[k:]
    return dict(deal=d, key=str(canon(cyc)), n=len(a) + len(b), T=len(cyc), transient=k,
                cyc_viol=any(trick_violates(*s) for s in cyc), tr_viol=any(trick_violates(*s) for s in seq[:k]))

def cyc_info(lab_key):
    lab, key = lab_key; a, b, m = ast.literal_eval(key)
    c = cycle_of(f"{a}/{b}" if m == 0 else f"{b}/{a}", 200000)
    return lab, key, len(c), any(trick_violates(*s) for s in c)

if __name__ == "__main__":
    os.makedirs("ak", exist_ok=True)
    out = open("ak/summary.txt", "w")
    say = lambda s: (print(s, flush=True), out.write(s + "\n"), out.flush())
    deals = collections.defaultdict(list)
    for l in open("../ALL_INFINITE_DECKS_MASTER.txt"):
        f = l.split()
        if f and f[0] == "4" and f[1] in ("24", "26", "28", "30"): deals[int(f[1])].append(f[3])
    W = json.load(open("words/full.json"))
    jobs = [(lab, r["key"]) for lab, v in W.items() for r in v]
    with Pool(int(os.environ.get("NPROC", "8"))) as pool:
        # 1. all known full-pack cycles (c=3 28-52, c=4 36-52)
        by = collections.defaultdict(lambda: [0, 0]); vc = open("ak/violating_cycles.txt", "w")
        for lab, key, T, v in pool.imap_unordered(cyc_info, jobs, chunksize=16):
            by[lab][0] += 1; by[lab][1] += v
            if v: vc.write(f"{lab} T={T} {key}\n")
        say("Full-pack cycles: label: cycles, of which the CYCLE violates the A/K condition")
        for lab in sorted(by, key=lambda s: (s[0], int(s.split('_')[2]))): say(f"  {lab}: {by[lab][0]} cycles, {by[lab][1]} violate")
        # 2. c=4 deals at 24-30
        tv = open("ak/transient_violations.txt", "w")
        for n in sorted(deals):
            cnt = collections.Counter(); cyc = {}
            for i, r in enumerate(pool.imap_unordered(deal_info, deals[n], chunksize=64)):
                if not r: cnt["no cycle"] += 1; continue
                cnt["deals"] += 1; cnt["cycle violates"] += r["cyc_viol"]; cnt["transient violates"] += r["tr_viol"]
                cnt["clean (whole game obeys)"] += not (r["cyc_viol"] or r["tr_viol"])
                cyc.setdefault(r["key"], r["cyc_viol"])
                if r["tr_viol"] and not r["cyc_viol"]: tv.write(f"{n} {r['deal']} transient={r['transient']}\n")
                if (i + 1) % 20000 == 0: print(f"  n={n}: {i + 1}/{len(deals[n])}", flush=True)
            say(f"c=4 n={n}: {dict(cnt)}; distinct cycles {len(cyc)}, violating cycles {sum(cyc.values())}")
