"""Growth families of known cycles: grow (insert one blank) and shrink (remove one blank) along cycles, CPU.

Seeds: up to PER known cycles per (courts, size) from ALL_INFINITE_DECKS_MASTER.txt (sizes <= 52) plus the
brute-force cycles (brute/analysis_cycles.txt, full 3-court pack). From each seed, a breadth-first walk over cycles:
from a cycle's smallest position, every single-blank insertion and deletion is played; a position that returns to
itself is on a cycle at n+1 / n-1, which is visited in turn (sizes capped at 52, at most CAP cycles per seed).
Per seed: the window (smallest and largest size reached), the cycles met, and how many are not in the master.
Output: gpu_bmn/plan/family_windows.txt (per seed) and a summary per pack; resumable per seed (done seeds skipped).
Usage (project root): python -u gpu_bmn/plan/family_windows.py COURTS [PER] [CAP] [THREADS]
"""
import collections, json, multiprocessing, os, random, sys
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
import process_skeleton as ps
from atlas import step

NMAX = 52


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


def neighbours(key):
    a, b = key; out = set()
    for side in (0, 1):
        h = (a, b)[side]
        cand = [h[:i] + "-" + h[i:] for i in range(len(h) + 1)] if len(a) + len(b) < NMAX else []
        cand += [h[:i] + h[i + 1:] for i in range(len(h)) if h[i] == "-" and len(h) > 1]
        for hh in set(cand):
            pos = (hh, b) if side == 0 else (a, hh)
            st = cycle_from(pos)
            if st:
                out.add(min(st))
    return out


def walk(args):
    key, cap = args
    seen = {key}; q = [key]
    while q and len(seen) < cap:
        x = q.pop()
        for y in neighbours(x):
            if y not in seen:
                seen.add(y); q.append(y)
    sizes = sorted({len(a) + len(b) for a, b in seen})
    return key, sizes, ["/".join(k) for k in seen], len(seen) >= cap


def main():
    c = sys.argv[1]; per = int(sys.argv[2]) if len(sys.argv) > 2 else 30
    cap = int(sys.argv[3]) if len(sys.argv) > 3 else 400; threads = int(sys.argv[4]) if len(sys.argv) > 4 else 12
    random.seed(11)
    master = collections.defaultdict(set); decks = collections.defaultdict(list)
    for l in open("ALL_INFINITE_DECKS_MASTER.txt"):
        w = l.split()
        if len(w) > 3 and w[0] == c and int(w[1]) <= NMAX:
            decks[int(w[1])].append(w[3])
    seeds = []
    allkeys = set()
    for n, ds in sorted(decks.items()):
        got = set()
        for d in random.sample(ds, min(len(ds), 3000)):
            x, y = d.split("/"); st = ps.loop_of((x, y, 0))
            if not st:
                continue
            k = min(((a, b) if p == 0 else (b, a)) for a, b, p in st)
            allkeys.add(k)
            if k not in got and len(got) < per:
                got.add(k); seeds.append(k)
    if c == "3":
        for l in open("gpu_bmn/plan/brute/analysis_cycles.txt"):
            w = l.split()
            if w and w[0].startswith("JQKA3_"):
                x, y = w[w.index("cycle") + 1].split("/"); st = ps.loop_of((x, y, 0))
                k = min(((a, b) if p == 0 else (b, a)) for a, b, p in st); seeds.append(k); allkeys.add(k)
    outf = f"gpu_bmn/plan/family_windows_c{c}.jsonl"
    done = set()
    if os.path.exists(outf):
        done = {json.loads(l)["seed"] for l in open(outf)}
    todo = [s for s in seeds if "/".join(s) not in done]
    print(f"courts {c}: {len(seeds)} seeds ({len(todo)} to do), sizes {sorted(decks)}", flush=True)
    with multiprocessing.Pool(threads) as pool, open(outf, "a") as fo:
        for key, sizes, members, capped in pool.imap_unordered(walk, [(s, cap) for s in todo]):
            new = [m for m in members if tuple(m.split("/")) not in allkeys]
            fo.write(json.dumps(dict(seed="/".join(key), n=len(key[0]) + len(key[1]), window=[sizes[0], sizes[-1]],
                                     sizes=sizes, members=len(members), not_in_master=len(new), capped=capped,
                                     new_members=new[:50])) + "\n"); fo.flush()
    rows = [json.loads(l) for l in open(outf)]
    by = collections.defaultdict(list)
    for r in rows:
        by[r["n"]].append(r)
    print(f"\ncourts {c}: windows of the growth families, per seed size", flush=True)
    for n in sorted(by):
        ws = collections.Counter(tuple(r["window"]) for r in by[n])
        print(f"  n={n:>2}: {len(by[n]):>3} seeds; windows {sorted(ws.items())[:6]}{' ...' if len(ws) > 6 else ''}; "
              f"isolated (no neighbour) {sum(1 for r in by[n] if r['members'] == 1)}; "
              f"new cycles met {sum(r['not_in_master'] for r in by[n])}", flush=True)
    cover = collections.Counter(s for r in rows for s in r["sizes"])
    print(f"  sizes reached by any family: {sorted(cover)}", flush=True)


if __name__ == "__main__":
    main()
