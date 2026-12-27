"""Grow known 4-court cycles to 52 cards one blank at a time, then rewind the 52-card cycles to 26/26 deals. CPU.

Level by level: level n = all known 4-court cycles at n (master and family-walk members) plus every cycle at n grown
from level n-1 by inserting one blank anywhere in its smallest position (the new position must lie on a cycle).
Each level is written to gpu_bmn/plan/grow52/level_<n>.txt when complete (resume: complete levels are read back).
At 52: every cycle is rewound to 26/26 deals; deals not among the known standard deals (arxiv_draft/deals_52_all.txt
and the master) are replayed and written to grow52/new_deals_52.txt.
Usage (project root): python -u gpu_bmn/plan/grow52.py [NMIN] [THREADS] [REWIND_SECONDS]
"""
import json, multiprocessing, os, sys
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
import process_skeleton as ps
from atlas import step

D = "gpu_bmn/plan/grow52"


def cycle_from(pos, cap=100000):
    seen = {pos}; st = [pos]; x = pos
    for _ in range(cap):
        x = step(*x)
        if x is None:
            return None
        if x == pos:
            return st
        if x in seen:
            return None
        seen.add(x); st.append(x)
    return None


def grow(key):
    a, b = key.split("/"); out = set()
    for side in (0, 1):
        h = (a, b)[side]
        for i in range(len(h) + 1):
            hh = h[:i] + "-" + h[i:]
            st = cycle_from((hh, b) if side == 0 else (a, hh))
            if st:
                out.add("/".join(min(st)))
    return out


def rewind_job(args):
    key, secs = args
    a, b = key.split("/")
    st = ps.loop_of((a, b, 0))
    deals, complete = ps.rewind(st, 26, secs)
    good = [d[:26] + "/" + d[26:] for d in deals if ps.loop_of((d[:26], d[26:], 0))]
    return key, len(st), good, complete


def main():
    nmin = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    threads = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    secs = float(sys.argv[3]) if len(sys.argv) > 3 else 20
    os.makedirs(D, exist_ok=True)
    known = {n: set() for n in range(nmin, 53)}
    for l in open("ALL_INFINITE_DECKS_MASTER.txt"):
        w = l.split()
        if len(w) > 3 and w[0] == "4" and nmin <= int(w[1]) <= 52:
            x, y = w[3].split("/"); st = ps.loop_of((x, y, 0))
            if st:
                known[int(w[1])].add("/".join(min(((p, q) if r == 0 else (q, p)) for p, q, r in st)))
    if os.path.exists("gpu_bmn/plan/family_windows_c4.jsonl"):
        for l in open("gpu_bmn/plan/family_windows_c4.jsonl"):
            for k in json.loads(l)["new_members"]:
                a, b = k.split("/")
                if nmin <= len(a) + len(b) <= 52:
                    known[len(a) + len(b)].add(k)
    print("known cycles per size:", {n: len(v) for n, v in known.items()}, flush=True)
    prev = set()
    with multiprocessing.Pool(threads) as pool:
        for n in range(nmin, 53):
            f = f"{D}/level_{n}.txt"
            if os.path.exists(f):
                level = {l.strip() for l in open(f) if l.strip()}
                print(f"level {n}: {len(level)} cycles (read back)", flush=True)
            else:
                level = set(known[n])
                if prev:
                    for r in pool.imap_unordered(grow, sorted(prev), chunksize=4):
                        level |= r
                with open(f + ".part", "w") as fo:
                    fo.write("".join(k + "\n" for k in sorted(level)))
                os.replace(f + ".part", f)
                grown = len(level - known[n])
                print(f"level {n}: {len(level)} cycles ({len(known[n])} known seeds, {grown} new from growth)", flush=True)
            prev = level
        old = set()
        for l in open("arxiv_draft/deals_52_all.txt"):
            w = [x for x in l.split() if "/" in x]
            if w:
                old.add(w[0])
        for l in open("ALL_INFINITE_DECKS_MASTER.txt"):
            w = l.split()
            if len(w) > 3 and w[0] == "4" and w[1] == "52":
                old.add(w[3])
        doneF = f"{D}/rewind_52.jsonl"
        done = {json.loads(l)["cycle"] for l in open(doneF)} if os.path.exists(doneF) else set()
        todo = sorted(prev - done)
        print(f"rewinding {len(todo)} cycles at 52 ({len(done)} done before), {secs} s each", flush=True)
        newtot = 0
        with open(doneF, "a") as fo, open(f"{D}/new_deals_52.txt", "a") as fd:
            for i, (key, T, good, complete) in enumerate(pool.imap_unordered(rewind_job, [(k, secs) for k in todo]), 1):
                new = [g for g in good if g not in old]
                newtot += len(new)
                fo.write(json.dumps(dict(cycle=key, tricks=T, deals=len(good), new=len(new), complete=complete)) + "\n"); fo.flush()
                for g in new:
                    fd.write(f"{T} {g}\n")
                fd.flush()
                if good or i % 100 == 0:
                    print(f"[{i}/{len(todo)}] cycle of {T} tricks: {len(good)} 26/26 deals, {len(new)} new (new so far {newtot})", flush=True)
        print(f"DONE: new 26/26 infinite deals {newtot}", flush=True)


if __name__ == "__main__":
    main()
