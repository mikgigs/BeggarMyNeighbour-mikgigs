"""Mine distinct infinite-game cycles for properties not yet studied: labelled card motion (true period with every card
distinguishable, plays per card, courts that never change hands), player-swap symmetry, trick statistics, L mod n.
Inputs: words/full.json (c=3,4 full pack), words/reduced.json (reduced packs), master file c=1,2 (cycles extracted here).
Usage: NPROC=4 python3 mine_cycles.py  -> mine/cycles.jsonl (one line per cycle), mine/summary.txt"""
import json, os, sys, ast, collections
from math import gcd
from multiprocessing import Pool
from cycles import cycle_of, canon
os.chdir(os.path.dirname(os.path.abspath(__file__)))
PEN = {"J": 1, "Q": 2, "K": 3, "A": 4}

def trick_l(h, mover):
    """h: two lists of (rank, id). Returns new hands, new mover, pile (list of (rank,id,player))."""
    h = [list(h[0]), list(h[1])]; pile = []; owed, pay = 1, False
    while owed > 0:
        c = h[mover].pop(0); pile.append((c[0], c[1], mover))
        if c[0] in PEN: owed, pay = PEN[c[0]], True; mover ^= 1
        elif pay: owed -= 1
        else: mover ^= 1
    mover ^= 1
    h[mover].extend((r, i) for r, i, _ in pile)
    return h, mover, pile

def perm_order(p):
    seen = set(); o = 1; cyc = []
    for s in p:
        if s in seen: continue
        L = 0; x = s
        while x not in seen: seen.add(x); x = p[x]; L += 1
        cyc.append(L); o = o * L // gcd(o, L)
    return o, cyc

def analyse(state):
    a, b, m = state
    c = cycle_of(f"{a}/{b}" if m == 0 else f"{b}/{a}", 200000)
    if not c: return None
    T = len(c); a, b, m = c[0]; n = len(a) + len(b)
    ids = 0; h = [[], []]
    for p, s in enumerate((a, b)):
        for r in s: h[p].append((r, ids)); ids += 1
    start = [list(h[0]), list(h[1])]
    owner0 = {i: p for p in (0, 1) for _, i in h[p]}
    switches = collections.Counter(); plays = collections.Counter(); mv = m
    wins = [0, 0]; L = 0; tlen = []; cc = 0; leadsw = 0; prevw = None
    for t in range(T):
        before = {i: p for p in (0, 1) for _, i in h[p]}
        h, mv, pile = trick_l(h, mv)
        for r, i, pl in pile: plays[i] += 1
        for _, i in h[mv]:
            if before[i] != mv: switches[i] += 1
        wins[mv] += 1; L += len(pile); tlen.append(len(pile)); cc += sum(r in PEN for r, _, _ in pile) - 1
        if prevw is not None and prevw != mv: leadsw += 1
        prevw = mv
    if ("".join(r for r, _ in h[0]), "".join(r for r, _ in h[1]), mv) != c[0]: return {"error": "replay mismatch"}
    # labelled permutation: card at slot k of start -> where it is now
    slot = {}
    for p in (0, 1):
        for k, (_, i) in enumerate(h[p]): slot[i] = (p, k)
    sid = {(p, k): i for p in (0, 1) for k, (_, i) in enumerate(start[p])}
    perm = {i: sid[slot[i]] for i in range(n)}
    order, cyc = perm_order(perm)
    courts = [i for p in (0, 1) for r, i in start[p] if r in PEN]
    rank = {i: r for p in (0, 1) for r, i in start[p]}
    court_perm_nontrivial = sum(perm[i] != i for i in courts)
    frozen = [rank[i] for i in courts if switches[i] == 0]
    # player-swap symmetry: some state equals the swap of state 0
    sw = (c[0][1], c[0][0], 1 - c[0][2]); swap_shift = next((s for s in range(T) if c[s] == sw), None)
    # reversal: is the cyclic trick-length sequence a palindrome up to rotation?
    rev = list(reversed(tlen)); pal = any(tlen == rev[s:] + rev[:s] for s in range(T))
    ranks = "".join(sorted({rank[i] for i in courts}))
    return dict(key=str(canon(c)), n=n, T=T, L=L, ncourts=len(courts), ranks=ranks,
                wins=wins, lead_switches=leadsw, counter_courts=cc, maxtrick=max(tlen),
                label_order=order, label_cycles=sorted(cyc, reverse=True)[:6], court_moved=court_perm_nontrivial,
                plays_min=min(plays[i] for i in range(n)), plays_max=max(plays[i] for i in range(n)),
                frozen=frozen, swap_shift=swap_shift, palindrome=pal,
                court_switch_min=min(switches[i] for i in courts), court_switch_max=max(switches[i] for i in courts))

def jobs():
    for f, tag in (("words/full.json", "full"), ("words/reduced.json", "reduced")):
        for lab, v in json.load(open(f)).items():
            for r in v: yield (tag + ":" + lab, ast.literal_eval(r["key"]))
    seen = set()
    for line in open("../ALL_INFINITE_DECKS_MASTER.txt"):
        f = line.split()
        if not f or f[0] not in ("1", "2"): continue
        c = cycle_of(f[3], 200000)
        if not c: continue
        k = canon(c)
        if k not in seen: seen.add(k); yield (f"full:{f[0]}_JQKA_{f[1]}", k)

def work(j):
    lab, st = j
    r = analyse(st)
    if r: r["label"] = lab
    return r

if __name__ == "__main__":
    os.makedirs("mine", exist_ok=True)
    J = list(jobs()); print(len(J), "cycles", flush=True)
    out = open("mine/cycles.jsonl", "w"); done = 0
    with Pool(int(os.environ.get("NPROC", "4"))) as pool:
        for r in pool.imap_unordered(work, J, chunksize=8):
            done += 1
            if r: out.write(json.dumps(r) + "\n")
            if done % 500 == 0: print(f"{done}/{len(J)}", flush=True)
    out.close(); print("done", flush=True)
