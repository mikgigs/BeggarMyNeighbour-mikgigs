"""52-card loop network by card swaps, keeping every loop (cycle bank), rewinding those near even. CPU, resumable.

Level 0: the 258 reachable 52-card cycles of the standard pack (from the bank) plus up to UNREACH unreachable ones.
Level k+1: every swap of two different cards in the smallest position of each level-k cycle that lands on a cycle
not seen before. Each level is written to gpu_bmn/plan/swap52/level_k.txt when complete (resume reads it back).
Every new cycle goes into the cycle bank; those within GAP cards of an even split are rewound to 26/26 deals, and
deals not among the known 8,064 are written to swap52/new_deals.txt.
Usage (project root): python -u gpu_bmn/plan/swap_network52.py [LEVELS] [UNREACH] [THREADS] [GAP]
"""
import json, multiprocessing, os, random, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
import process_skeleton as ps
from family_windows import cycle_from
from cycle_bank import add

D = "gpu_bmn/plan/swap52"; PACK = "AAAAJJJJKKKKQQQQ"


def swaps(key):
    a, b = key.split("/"); s = a + b; h = len(a); out = set()
    for i in range(len(s)):
        for j in range(i + 1, len(s)):
            if s[i] == s[j]:
                continue
            t = list(s); t[i], t[j] = t[j], t[i]; t = "".join(t)
            st = cycle_from((t[:h], t[h:]))
            if st:
                k = min(st); out.add(k[0] + "/" + k[1])
    return out


def rewind_job(key):
    a, b = key.split("/"); st = ps.loop_of((a, b, 0))
    deals, complete = ps.rewind(st, 26, 20)
    good = [d[:26] + "/" + d[26:] for d in deals if ps.loop_of((d[:26], d[26:], 0))]
    return key, len(st), good, complete


def main():
    levels = int(sys.argv[1]) if len(sys.argv) > 1 else 2; unreach = int(sys.argv[2]) if len(sys.argv) > 2 else 500
    threads = int(sys.argv[3]) if len(sys.argv) > 3 else 12; gap = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    os.makedirs(D, exist_ok=True); t0 = time.time()
    known = set()
    for l in open("arxiv_draft/deals_52_all.txt"):
        w = [x for x in l.split() if "/" in x]
        if w:
            known.add(w[0])
    seen = set(); lvl = []
    f0 = f"{D}/level_0.txt"
    if os.path.exists(f0):
        lvl = [l.strip() for l in open(f0) if l.strip()]
    else:
        reach, unr = [], []
        for l in open("gpu_bmn/plan/cycle_bank.jsonl"):
            e = json.loads(l)
            if e["pack"] == PACK and e["n"] == 52:
                (reach if e["reach"] == "yes" and e["closest"] and 26 - e["closest"] <= 8 else unr).append(e["key"])
        random.seed(5)
        lvl = sorted(set(reach)) + sorted(random.sample(unr, min(unreach, len(unr))))
        open(f0, "w").write("".join(k + "\n" for k in lvl))
    seen |= set(lvl)
    print(f"level 0: {len(lvl)} cycles", flush=True)
    newdeals = 0
    with multiprocessing.Pool(threads) as pool:
        for k in range(1, levels + 1):
            fk = f"{D}/level_{k}.txt"
            if os.path.exists(fk):
                nxt = [l.strip() for l in open(fk) if l.strip()]
                seen |= set(nxt); lvl = nxt
                print(f"level {k}: {len(nxt)} cycles (read back)", flush=True)
                continue
            nxt = set()
            for i, r in enumerate(pool.imap_unordered(swaps, lvl, chunksize=2), 1):
                nxt |= {x for x in r if x not in seen}
                if i % 100 == 0:
                    print(f"  level {k}: {i}/{len(lvl)} expanded, {len(nxt):,} new cycles ({time.time() - t0:.0f} s)", flush=True)
            seen |= nxt; lvl = sorted(nxt)
            with open(fk + ".part", "w") as fo:
                fo.write("".join(x + "\n" for x in lvl))
            os.replace(fk + ".part", fk)
            for x in lvl:
                add(PACK, x, f"swap52_level{k}")
            near = []
            for x in lvl:
                a, b = x.split("/"); st = ps.loop_of((a, b, 0))
                if st and 26 - max(min(len(p), len(q)) for p, q, _ in st) <= gap:
                    near.append(x)
            print(f"level {k}: {len(lvl):,} new cycles, {len(near)} within {gap} of even -> rewinding ({time.time() - t0:.0f} s)", flush=True)
            with open(f"{D}/rewind.jsonl", "a") as fr, open(f"{D}/new_deals.txt", "a") as fd:
                for key, T, good, complete in pool.imap_unordered(rewind_job, near):
                    new = [g for g in good if g not in known]; newdeals += len(new)
                    fr.write(json.dumps(dict(cycle=key, level=k, tricks=T, deals=len(good), new=len(new), complete=complete)) + "\n")
                    for g in new:
                        fd.write(f"{T} {g}\n")
                    add(PACK, key, f"swap52_rewind", reach="yes" if good else ("no" if complete else None))
                    if good:
                        print(f"  reachable: {T} tricks, {len(good)} deals, {len(new)} NEW", flush=True)
            print(f"level {k} done: new standard deals so far {newdeals} ({time.time() - t0:.0f} s)", flush=True)
    print(f"DONE: {newdeals} new 26/26 deals", flush=True)


if __name__ == "__main__":
    main()
