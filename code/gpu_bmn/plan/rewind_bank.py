"""Rewind bank cycles of unknown reachability to equal deals (n/2 each). CPU, resumable.

Selects 4-court cycles (pack AAAAJJJJKKKKQQQQ) with reach "unknown", n in SIZES, and n/2 - closest hand <= MAXGAP.
Each is rewound (process_skeleton.rewind, SECONDS); equal deals are replayed; deals not in the master or the 8,064
standard deals are new. Results: gpu_bmn/plan/rewind_bank.jsonl (one line per cycle, done ones skipped),
new deals in rewind_bank_deals.txt; every result is also sent to the bank inbox (reach yes/no).
Usage (project root): python -u gpu_bmn/plan/rewind_bank.py SIZES MAXGAP [SECONDS] [THREADS]   e.g. 46,48,50,52 8
"""
import json, multiprocessing, os, sys
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
import process_skeleton as ps
from cycle_bank import add

PACK = "AAAAJJJJKKKKQQQQ"


def job(args):
    key, secs = args
    a, b = key.split("/"); n = len(a) + len(b)
    st = ps.loop_of((a, b, 0))
    if not st:
        return key, n, None, [], False
    deals, complete = ps.rewind(st, n // 2, secs)
    good = [d[:n // 2] + "/" + d[n // 2:] for d in deals if ps.loop_of((d[:n // 2], d[n // 2:], 0))]
    return key, n, len(st), good, complete


def main():
    sizes = {int(x) for x in sys.argv[1].split(",")}; maxgap = int(sys.argv[2])
    secs = float(sys.argv[3]) if len(sys.argv) > 3 else 15; threads = int(sys.argv[4]) if len(sys.argv) > 4 else 12
    sel = []
    for l in open("gpu_bmn/plan/cycle_bank.jsonl"):
        e = json.loads(l)
        if e["pack"] == PACK and e["reach"] == "unknown" and e["n"] in sizes and e["closest"] is not None \
                and e["n"] // 2 - e["closest"] <= maxgap:
            sel.append(e["key"])
    old = set()
    for l in open("ALL_INFINITE_DECKS_MASTER.txt"):
        w = l.split()
        if len(w) > 3 and w[0] == "4" and int(w[1]) in sizes:
            old.add(w[3])
    out, dout = "gpu_bmn/plan/rewind_bank.jsonl", "gpu_bmn/plan/rewind_bank_deals.txt"
    done = {json.loads(l)["cycle"] for l in open(out)} if os.path.exists(out) else set()
    todo = [k for k in sel if k not in done]
    print(f"sizes {sorted(sizes)}, gap <= {maxgap}: {len(sel)} cycles, {len(todo)} to rewind", flush=True)
    newtot = reach = 0
    with multiprocessing.Pool(threads) as pool, open(out, "a") as fo, open(dout, "a") as fd:
        for i, (key, n, T, good, complete) in enumerate(pool.imap_unordered(job, [(k, secs) for k in todo], chunksize=2), 1):
            new = [g for g in good if g not in old]
            newtot += len(new); reach += bool(good)
            fo.write(json.dumps(dict(cycle=key, n=n, tricks=T, deals=len(good), new=len(new), complete=complete)) + "\n"); fo.flush()
            for g in new:
                fd.write(f"4 {n} {T} {g}\n")
            fd.flush()
            add(PACK, key, "rewind_bank", reach="yes" if good else ("no" if complete else None))
            if good or i % 50 == 0 or i == len(todo):
                print(f"[{i}/{len(todo)}] n={n} tricks {T}: {len(good)} equal deals, {len(new)} new (reachable so far {reach}, new deals {newtot})", flush=True)
    print(f"DONE: {reach} reachable cycles, {newtot} new infinite deals", flush=True)


if __name__ == "__main__":
    main()
