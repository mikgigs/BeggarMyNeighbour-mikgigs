"""Rewind the new cycles found by family_windows.py to equal deals; possible new infinite decks. CPU, resumable.

Input: gpu_bmn/plan/family_windows_c{C}.jsonl (new_members: cycles not in the master, at most 50 per seed).
Every even-size new cycle is rewound (process_skeleton.rewind, n/2 each, SECONDS per cycle). Equal deals not in
ALL_INFINITE_DECKS_MASTER.txt are replayed (must be infinite) and written to OUT_deals.txt.
One line per cycle in OUT.jsonl; cycles already there are skipped.
Usage (project root): python -u gpu_bmn/plan/rewind_new.py COURTS [SECONDS] [THREADS]
"""
import json, multiprocessing, os, sys
sys.path.insert(0, os.path.abspath("gpu_bmn"))
import process_skeleton as ps


def job(args):
    key, secs = args
    a, b = key.split("/"); n = len(a) + len(b)
    st = ps.loop_of((a, b, 0))
    if not st:
        return key, n, None, [], False
    deals, complete = ps.rewind(st, n // 2, secs)
    good = []
    for d in deals:
        x, y = d[:n // 2], d[n // 2:]
        if ps.loop_of((x, y, 0)):
            good.append(x + "/" + y)
    return key, n, len(st), good, complete


def main():
    c = sys.argv[1]; secs = float(sys.argv[2]) if len(sys.argv) > 2 else 15
    threads = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    cyc = set()
    for l in open(f"gpu_bmn/plan/family_windows_c{c}.jsonl"):
        for k in json.loads(l)["new_members"]:
            a, b = k.split("/")
            if (len(a) + len(b)) % 2 == 0:
                cyc.add(k)
    master = set()
    for l in open("ALL_INFINITE_DECKS_MASTER.txt"):
        w = l.split()
        if len(w) > 3 and w[0] == c:
            master.add(w[3])
    out = f"gpu_bmn/plan/rewind_new_c{c}.jsonl"; dout = f"gpu_bmn/plan/rewind_new_c{c}_deals.txt"
    done = set()
    if os.path.exists(out):
        done = {json.loads(l)["cycle"] for l in open(out)}
    todo = sorted(cyc - done, key=lambda k: len(k))
    print(f"courts {c}: {len(cyc)} new even-size cycles, {len(todo)} to rewind ({secs} s each, {threads} processes)", flush=True)
    tot_new = 0
    with multiprocessing.Pool(threads) as pool, open(out, "a") as fo, open(dout, "a") as fd:
        for i, (key, n, T, good, complete) in enumerate(pool.imap_unordered(job, [(k, secs) for k in todo], chunksize=4), 1):
            new = [g for g in good if g not in master]
            tot_new += len(new)
            fo.write(json.dumps(dict(cycle=key, n=n, tricks=T, equal_deals=len(good), new_deals=len(new),
                                     rewind_complete=complete)) + "\n"); fo.flush()
            for g in new:
                fd.write(f"{c} {n} {T} {g}\n")
            fd.flush()
            if new or i % 200 == 0:
                print(f"[{i}/{len(todo)}] n={n} tricks {T}: {len(good)} equal deals, {len(new)} new; new deals so far {tot_new}", flush=True)
    print(f"done: new infinite deals {tot_new}", flush=True)


if __name__ == "__main__":
    main()
