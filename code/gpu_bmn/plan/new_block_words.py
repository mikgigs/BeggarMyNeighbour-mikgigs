"""Block words of the new reachable 4-court cycles (found 2026-11-16 by rewinding: sources closure_rewind,
rewind_bank, rewind_new in the cycle bank) that are in none of the existing word lists. CPU, minutes.
Output: gpu_bmn/plan/new_words_20261116.json ([bits, letters, cycles, sizes] per new word, most frequent first).
Usage (project root): python -u gpu_bmn/plan/new_block_words.py [THREADS]
"""
import collections, json, os, sys, time
from multiprocessing import Pool
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
import process_skeleton as ps
from newfinds import words, known_words


def job(k):
    a, b = k.split("/"); st = ps.loop_of((a, b, 0))
    if not st:
        return None
    return len(a) + len(b), words(st)


def main():
    threads = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    t0 = time.time(); kw = known_words(); print("known words", len(kw), flush=True)
    sel = []
    for l in open("gpu_bmn/plan/cycle_bank.jsonl"):
        if '"reach": "yes"' in l and '"pack": "AAAAJJJJKKKKQQQQ"' in l and \
                ("closure_rewind" in l or "rewind_bank" in l or "rewind_new" in l):
            sel.append(json.loads(l)["key"])
    print("new reachable 4-court cycles:", len(sel), flush=True)
    new = collections.Counter(); sizes = collections.defaultdict(set); nojunc = 0; allw = set()
    with Pool(threads) as p:
        for r in p.imap_unordered(job, sel, chunksize=64):
            if not r:
                continue
            n, w = r
            if w is None:
                nojunc += 1; continue
            for x in set(w):
                allw.add(x)
                if x not in kw:
                    new[x] += 1; sizes[x].add(n)
    print(f"distinct words {len(allw)}; cycles without a 2-card hand: {nojunc}; NEW words: {len(new)} ({time.time() - t0:.0f} s)", flush=True)
    json.dump([[a, b, c, sorted(sizes[(a, b)])] for (a, b), c in new.most_common()], open("gpu_bmn/plan/new_words_20261116.json", "w"))
    for (a, b), c in new.most_common(25):
        print(f"  {a} {b}: {c} cycles, sizes {sorted(sizes[(a, b)])}", flush=True)


if __name__ == "__main__":
    main()
