"""Rank placements of reachable 4-court cycles: Jacks and blanks fixed, the 12 Q/K/A places get every arrangement
(12!/(4!4!4!) = 34,650) of the cycle's smallest position; every loop goes to the cycle bank; loops within GAP of an
even split are rewound to equal deals; deals not in the master go to placements_new/new_deals.txt. CPU, resumable
(one line per source cycle in placements_new/done.jsonl).
Usage (project root): python -u gpu_bmn/plan/placements_new.py SIZES [SOURCE_FILTER] [THREADS] [GAP]
  SIZES e.g. 38,40,42,44,46,48; SOURCE_FILTER: only bank cycles whose sources contain this text (default: closure_rewind)
"""
import itertools, json, multiprocessing, os, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
import process_skeleton as ps
from family_windows import cycle_from
from cycle_bank import add

D = "gpu_bmn/plan/placements_new"; PACK = "AAAAJJJJKKKKQQQQ"
PERMS = sorted(set(itertools.permutations("QQQQKKKKAAAA")))


def job(args):
    key, gap = args
    a, b = key.split("/"); s = a + b; h = len(a); n = len(s)
    slots = [i for i, c in enumerate(s) if c in "QKA"]
    loops = {}
    for p in PERMS:
        t = list(s)
        for i, c in zip(slots, p):
            t[i] = c
        t = "".join(t)
        st = cycle_from((t[:h], t[h:]))
        if st:
            k = min(st); kk = k[0] + "/" + k[1]
            if kk not in loops:
                loops[kk] = max(min(len(x), len(y)) for x, y in st)
    res = []
    for kk, close in loops.items():
        deals, complete = [], True
        if n % 2 == 0 and n // 2 - close <= gap:
            x, y = kk.split("/"); st = ps.loop_of((x, y, 0))
            dd, complete = ps.rewind(st, n // 2, 15)
            deals = [d[:n // 2] + "/" + d[n // 2:] for d in dd if ps.loop_of((d[:n // 2], d[n // 2:], 0))]
        res.append((kk, deals, complete))
    return key, n, res


def main():
    sizes = {int(x) for x in sys.argv[1].split(",")}
    filt = sys.argv[2] if len(sys.argv) > 2 else "closure_rewind"
    threads = int(sys.argv[3]) if len(sys.argv) > 3 else 12; gap = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    os.makedirs(D, exist_ok=True); t0 = time.time()
    sel = []
    for l in open("gpu_bmn/plan/cycle_bank.jsonl"):
        if '"reach": "yes"' in l and f'"pack": "{PACK}"' in l and filt in l:
            e = json.loads(l)
            if e["n"] in sizes:
                sel.append(e["key"])
    done = {json.loads(l)["cycle"] for l in open(f"{D}/done.jsonl")} if os.path.exists(f"{D}/done.jsonl") else set()
    hk = lambda k: k.replace("Q", "H").replace("K", "H").replace("A", "H")   # same skeleton -> same placements
    seenh = {hk(k) for k in done}; todo = []
    for k in sel:
        if k not in done and hk(k) not in seenh:
            seenh.add(hk(k)); todo.append(k)
    old = set()
    for l in open("ALL_INFINITE_DECKS_MASTER.txt"):
        w = l.split()
        if len(w) > 3 and w[0] == "4" and int(w[1]) in sizes:
            old.add(w[3])
    print(f"{len(sel)} reachable source cycles at {sorted(sizes)} ({filt}), {len(todo)} to do, {len(PERMS):,} placements each", flush=True)
    newtot = 0
    with multiprocessing.Pool(threads) as pool, open(f"{D}/done.jsonl", "a") as fo, open(f"{D}/new_deals.txt", "a") as fd:
        for i, (key, n, res) in enumerate(pool.imap_unordered(job, [(k, gap) for k in todo]), 1):
            nl = len(res); reach = sum(1 for _, d, _ in res if d); new = 0
            for kk, deals, complete in res:
                add(PACK, kk, "placements_new", reach="yes" if deals else (None if n % 2 == 0 and not complete else None))
                for d in deals:
                    if d not in old:
                        old.add(d); new += 1; fd.write(f"4 {n} {d}\n")
            newtot += new; fd.flush()
            fo.write(json.dumps(dict(cycle=key, n=n, loops=nl, reachable=reach, new_deals=new)) + "\n"); fo.flush()
            print(f"[{i}/{len(todo)}] n={n}: {nl} loops, {reach} reachable, {new} new deals (total {newtot}) ({time.time() - t0:.0f} s)", flush=True)
    print(f"DONE: {newtot} new deals", flush=True)


if __name__ == "__main__":
    main()
