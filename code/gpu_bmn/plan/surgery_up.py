"""Two-blank surgery upward: every reachable 4-court cycle at the SOURCE sizes gets two blanks inserted at every pair
of places; loops at n+2 go to the cycle bank, those within GAP of even are rewound; deals not in the master go to
surgery_up/new_deals.txt. CPU, resumable (surgery_up/done.jsonl).
Usage (project root): python -u gpu_bmn/plan/surgery_up.py SOURCE_SIZES [THREADS] [GAP]   e.g. 46,48,50
"""
import json, multiprocessing, os, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
import process_skeleton as ps
from family_windows import cycle_from
from bridge_gaps import ins1
from cycle_bank import add

D = "gpu_bmn/plan/surgery_up"; PACK = "AAAAJJJJKKKKQQQQ"


def job(args):
    key, gap = args
    pos = tuple(key.split("/")); loops = {}
    for x in ins1(pos):
        for y in ins1(x):
            st = cycle_from(y)
            if st:
                k = min(st); kk = k[0] + "/" + k[1]
                if kk not in loops:
                    loops[kk] = max(min(len(p), len(q)) for p, q in st)
    res = []
    for kk, close in loops.items():
        a, b = kk.split("/"); n = len(a) + len(b); deals, complete = [], None
        if n // 2 - close <= gap:
            st = ps.loop_of((a, b, 0)); dd, complete = ps.rewind(st, n // 2, 20)
            deals = [d[:n // 2] + "/" + d[n // 2:] for d in dd if ps.loop_of((d[:n // 2], d[n // 2:], 0))]
        res.append((kk, n, deals, complete))
    return key, res


def main():
    sizes = {int(x) for x in sys.argv[1].split(",")}
    threads = int(sys.argv[2]) if len(sys.argv) > 2 else 12; gap = int(sys.argv[3]) if len(sys.argv) > 3 else 8
    os.makedirs(D, exist_ok=True); t0 = time.time()
    sel = [json.loads(l)["key"] for l in open("gpu_bmn/plan/cycle_bank.jsonl")
           if '"reach": "yes"' in l and f'"pack": "{PACK}"' in l and json.loads(l)["n"] in sizes]
    for f in ("gpu_bmn/plan/placements_new/done.jsonl",):
        pass
    done = {json.loads(l)["cycle"] for l in open(f"{D}/done.jsonl")} if os.path.exists(f"{D}/done.jsonl") else set()
    todo = [k for k in sel if k not in done]
    old = set()
    for l in open("ALL_INFINITE_DECKS_MASTER.txt"):
        w = l.split()
        if len(w) > 3 and w[0] == "4" and int(w[1]) in {s + 2 for s in sizes}:
            old.add(w[3])
    print(f"{len(sel)} reachable source cycles at {sorted(sizes)}, {len(todo)} to do", flush=True)
    newtot = 0
    with multiprocessing.Pool(threads) as pool, open(f"{D}/done.jsonl", "a") as fo, open(f"{D}/new_deals.txt", "a") as fd:
        for i, (key, res) in enumerate(pool.imap_unordered(job, [(k, gap) for k in todo]), 1):
            reach = new = 0
            for kk, n, deals, complete in res:
                add(PACK, kk, "surgery_up", reach="yes" if deals else ("no" if complete else None))
                reach += bool(deals)
                for d in deals:
                    if d not in old:
                        old.add(d); new += 1; fd.write(f"4 {n} {d}\n")
            newtot += new; fd.flush()
            fo.write(json.dumps(dict(cycle=key, loops=len(res), reachable=reach, new_deals=new)) + "\n"); fo.flush()
            if new or i % 50 == 0 or i == len(todo):
                print(f"[{i}/{len(todo)}] {len(res)} loops, {reach} reachable, {new} new deals (total {newtot}) ({time.time() - t0:.0f} s)", flush=True)
    print(f"DONE: {newtot} new deals", flush=True)


if __name__ == "__main__":
    main()
