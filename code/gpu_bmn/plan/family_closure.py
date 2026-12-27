"""Complete family closure of 4-court cycles at sizes NMIN-NMAX (one blank inserted or removed), every cycle kept,
new ones near even rewound to equal deals. CPU, resumable by level.

Level 0: every 4-court cycle of the cycle bank with NMIN <= n <= NMAX. Level k+1: every cycle reached from a level-k
cycle by inserting or removing one blank (staying within NMIN-NMAX) that is not in any earlier level. Levels are
written to gpu_bmn/plan/closure/level_k.txt (resume reads complete levels back). New cycles go to the bank inbox;
those within GAP of an even split (even n) are rewound; deals not in the master go to closure/new_deals.txt.
Usage (project root): python -u gpu_bmn/plan/family_closure.py [NMIN] [NMAX] [THREADS] [GAP] [MAXLEVELS] [COURTS=4]
"""
import json, multiprocessing, os, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
import process_skeleton as ps
from family_windows import cycle_from
from cycle_bank import add

D = "gpu_bmn/plan/closure"; PACK = "AAAAJJJJKKKKQQQQ"
NMIN, NMAX = 30, 38


def nbrs(args):
    key, nmin, nmax = args                       # the size range is passed to each job (workers do not see main's globals)
    a, b = key.split("/"); n = len(a) + len(b); out = set()
    for side in (0, 1):
        h = (a, b)[side]
        cand = []
        if n < nmax:
            cand += [h[:i] + "-" + h[i:] for i in range(len(h) + 1)]
        if n > nmin:
            cand += [h[:i] + h[i + 1:] for i in range(len(h)) if h[i] == "-" and len(h) > 1]
        for hh in set(cand):
            st = cycle_from((hh, b) if side == 0 else (a, hh))
            if st:
                k = min(st); out.add(k[0] + "/" + k[1])
    return out


def rewind_job(key):
    a, b = key.split("/"); n = len(a) + len(b)
    st = ps.loop_of((a, b, 0))
    deals, complete = ps.rewind(st, n // 2, 15)
    good = [d[:n // 2] + "/" + d[n // 2:] for d in deals if ps.loop_of((d[:n // 2], d[n // 2:], 0))]
    return key, n, len(st), good, complete


def main():
    global NMIN, NMAX
    NMIN = int(sys.argv[1]) if len(sys.argv) > 1 else 30; NMAX = int(sys.argv[2]) if len(sys.argv) > 2 else 38
    threads = int(sys.argv[3]) if len(sys.argv) > 3 else 12; gap = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    maxlev = int(sys.argv[5]) if len(sys.argv) > 5 else 50
    courts = sys.argv[6] if len(sys.argv) > 6 else "4"           # copies of each court rank (3 or 4), or a pack, e.g. JJJQQQKKK
    global PACK
    PACK = "".join(sorted("JQKA" * int(courts))) if courts.isdigit() else "".join(sorted(courts))
    global D
    if courts != "4":
        D = f"gpu_bmn/plan/closure_{'c' + courts if courts.isdigit() else PACK}_{NMIN}_{NMAX}"
    elif (NMIN, NMAX) != (30, 38):                     # each size range has its own folder (30-38 kept as "closure")
        D = f"gpu_bmn/plan/closure_{NMIN}_{NMAX}"
    os.makedirs(D, exist_ok=True); t0 = time.time()
    f0 = f"{D}/level_0.txt"
    if os.path.exists(f0):
        lvl = [l.strip() for l in open(f0) if l.strip()]
    else:
        lvl = sorted({json.loads(l)["key"] for l in open("gpu_bmn/plan/cycle_bank.jsonl")
                      if f'"pack": "{PACK}"' in l and NMIN <= json.loads(l)["n"] <= NMAX})
        open(f0, "w").write("".join(k + "\n" for k in lvl))
    seen = set(lvl)
    print(f"level 0: {len(lvl):,} cycles at {NMIN}-{NMAX}", flush=True)
    old = set()
    if not courts.isdigit():                     # reduced pack: known deals are in reduced/DEALS_<pack>_<n>.txt
        import glob as _g
        for f in _g.glob(f"gpu_bmn/plan/reduced/DEALS_{courts}_*.txt"):
            old |= {l.split()[0] for l in open(f) if "/" in l}
    for l in open("ALL_INFINITE_DECKS_MASTER.txt"):
        w = l.split()
        if len(w) > 3 and w[0] == courts and NMIN <= int(w[1]) <= NMAX:
            old.add(w[3])
    newtot = 0
    with multiprocessing.Pool(threads) as pool:
        for k in range(1, maxlev + 1):
            fk = f"{D}/level_{k}.txt"
            if os.path.exists(fk):
                lvl = [l.strip() for l in open(fk) if l.strip()]; seen |= set(lvl)
                print(f"level {k}: {len(lvl):,} (read back)", flush=True)
                if not lvl:
                    break
                continue
            nxt = set()
            for i, r in enumerate(pool.imap_unordered(nbrs, [(x, NMIN, NMAX) for x in lvl], chunksize=16), 1):
                nxt |= {x for x in r if x not in seen}
                if i % 20000 == 0:
                    print(f"  level {k}: {i:,}/{len(lvl):,} expanded, {len(nxt):,} new ({time.time() - t0:.0f} s)", flush=True)
            seen |= nxt; lvl = sorted(nxt)
            with open(fk + ".part", "w") as fo:
                fo.write("".join(x + "\n" for x in lvl))
            os.replace(fk + ".part", fk)
            for x in lvl:
                add(PACK, x, f"closure_level{k}")
            near = []
            for x in lvl:
                a, b = x.split("/"); n = len(a) + len(b)
                if n % 2:
                    continue
                st = ps.loop_of((a, b, 0))
                if st and n // 2 - max(min(len(p), len(q)) for p, q, _ in st) <= gap:
                    near.append(x)
            reach = 0
            with open(f"{D}/rewind.jsonl", "a") as fr, open(f"{D}/new_deals.txt", "a") as fd:
                for key, n, T, good, complete in pool.imap_unordered(rewind_job, near, chunksize=4):
                    new = [g for g in good if g not in old]; newtot += len(new); reach += bool(good)
                    fr.write(json.dumps(dict(cycle=key, n=n, level=k, tricks=T, deals=len(good), new=len(new), complete=complete)) + "\n")
                    for g in new:
                        fd.write(f"4 {n} {T} {g}\n"); old.add(g)
                    add(PACK, key, "closure_rewind", reach="yes" if good else ("no" if complete else None))
            print(f"level {k}: {len(lvl):,} new cycles, {len(near):,} near even rewound, {reach:,} reachable; "
                  f"new deals so far {newtot:,} ({time.time() - t0:.0f} s)", flush=True)
            if not lvl:
                break
    print(f"DONE: closure complete, new deals {newtot:,}", flush=True)


if __name__ == "__main__":
    main()
