"""Hunting map (2026-12-26): smallest-hand words of the full-pack m0 >= 3 cycles, per size, from the bank.
Live progress every 5,000 cycles in map_smallest.log. Usage (project root): map_smallest.py PROCS N [N ...]"""
import collections, json, multiprocessing as mp, sys, time
sys.path.insert(0, "gpu_bmn")
import process_skeleton as ps
LOG = "gpu_bmn/plan/newframe/map_smallest.log"
def log(m):
    with open(LOG, "a") as f: f.write(time.strftime("%m-%d %H:%M:%S ") + m + "\n")
    print(m, flush=True)
def smallest(key):
    x, y = key.split("/"); st = ps.loop_of((x, y, 0))
    m = min(min(len(a), len(b)) for a, b, q in st)
    return min(h for a, b, q in st for h in (a, b) if len(h) == m)
if __name__ == "__main__":
    procs = int(sys.argv[1]); sizes = [int(a) for a in sys.argv[2:]]
    keys = collections.defaultdict(list)
    log(f"reading bank for sizes {sizes}")
    for l in open("gpu_bmn/plan/cycle_bank.jsonl"):
        if '"AAAAJJJJKKKKQQQQ"' in l:
            e = json.loads(l)
            if e["n"] in sizes and e.get("smallest", 0) >= 3: keys[e["n"]].append(e["key"])
    log("m0>=3 cycles: " + ", ".join(f"{n}: {len(keys[n]):,}" for n in sizes))
    with mp.Pool(procs) as pool:
        for n in sizes:
            W = collections.Counter(); t0 = time.time()
            for i, w in enumerate(pool.imap_unordered(smallest, keys[n], chunksize=200), 1):
                W[w] += 1
                if i % 5000 == 0 or i == len(keys[n]):
                    log(f"n={n}: {i:,}/{len(keys[n]):,} cycles ({100 * i / len(keys[n]):.1f}%), {len(W)} words so far, {time.time() - t0:.0f} s")
            L = collections.Counter(); [L.update({len(w): c}) for w, c in W.items()]
            log(f"n={n} DONE: {len(keys[n]):,} cycles, {len(W)} smallest-hand words; by length {dict(sorted(L.items()))}")
            for w, c in W.most_common(20): log(f"   {c:7,} {w}")
            open(f"gpu_bmn/plan/newframe/map_{n}.tsv", "w").write("".join(f"{w}\t{c}\n" for w, c in W.most_common()))
