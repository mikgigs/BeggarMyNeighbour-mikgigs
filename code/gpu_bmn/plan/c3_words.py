"""Block words of every 3-court bank cycle (blocks between 2-card hands), as a dictionary for solve_blocks
('bits letters' per line). Also: how many of the cycles at each size have all their words in a given dictionary.
Usage (project root): python -u gpu_bmn/plan/c3_words.py DICT [THREADS] -> gpu_bmn/plan/c3_words.txt
"""
import collections, json, os, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
import process_skeleton as ps
from newfinds import words


def job(k):
    a, b = k.split("/"); st = ps.loop_of((a, b, 0))
    return (len(a) + len(b), words(st) if st else None)


def main():
    dic = {tuple(l.split()[-2:]) for l in open(sys.argv[1]) if l.strip()}
    threads = int(sys.argv[2]) if len(sys.argv) > 2 else 11
    keys = [json.loads(l)["key"] for l in open("gpu_bmn/plan/cycle_bank.jsonl") if '"pack": "AAAJJJKKKQQQ"' in l]
    allw = collections.Counter(); cov = collections.defaultdict(lambda: [0, 0]); longest = 0
    with Pool(threads) as p:
        for n, w in p.imap_unordered(job, keys, chunksize=16):
            if w is None:
                continue
            cov[n][1] += 1; cov[n][0] += all(x in dic for x in w)
            for x in set(w):
                allw[x] += 1; longest = max(longest, len(x[0]))
    with open("gpu_bmn/plan/c3_words.txt", "w") as f:
        for (b, l), c in allw.most_common():
            f.write(f"{b} {l}\n")
    print(f"{len(allw)} distinct words, longest {longest} tricks, {sum(1 for x in allw if x not in dic)} not in {sys.argv[1]}")
    print("size: cycles with all words in the dictionary / cycles with a 2-card hand")
    print(" ".join(f"{n}:{a}/{t}" for n, (a, t) in sorted(cov.items())))


if __name__ == "__main__":
    main()
