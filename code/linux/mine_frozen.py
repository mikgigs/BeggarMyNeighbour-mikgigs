"""Detail of 'frozen' courts (never change hands around the cycle): how many, ranks, owner, and whether a frozen J
is the J of the junction J- . Usage: NPROC=4 python3 mine_frozen.py -> mine/frozen.jsonl"""
import json, ast, os, collections
from multiprocessing import Pool
from cycles import cycle_of, canon
from mine_cycles import trick_l, PEN
def go(j):
    lab, st = j; a, b, m = st
    c = cycle_of(f"{a}/{b}" if m == 0 else f"{b}/{a}", 200000); T = len(c)
    # start at a junction (smallest hand minimal) so ownership is relative to the small/big hand there
    k = min(range(T), key=lambda i: min(len(c[i][0]), len(c[i][1]))); a, b, m = c[k]
    sp = 0 if len(a) < len(b) else 1
    h = [[(r, ("A", i)) for i, r in enumerate(a)], [(r, ("B", i)) for i, r in enumerate(b)]]
    rank = {i: r for p in (0, 1) for r, i in h[p]}; own = {i: p for p in (0, 1) for _, i in h[p]}
    moved = set(); mv = m; counters = collections.Counter()
    for t in range(T):
        before = {i: p for p in (0, 1) for _, i in h[p]}
        h, mv, pile = trick_l(h, mv)
        for _, i in h[mv]:
            if before[i] != mv: moved.add(i)
    fr = [i for i in rank if rank[i] in PEN and i not in moved]
    small = (a, b)[sp]
    return dict(label=lab, n=len(a) + len(b), T=T, junction=small,
                frozen_small="".join(sorted(rank[i] for i in fr if own[i] == sp)),
                frozen_big="".join(sorted(rank[i] for i in fr if own[i] != sp)),
                circulating="".join(sorted(rank[i] for i in rank if rank[i] in PEN and i in moved)))
if __name__ == "__main__":
    J = []
    for f in ("words/full.json", "words/reduced.json"):
        for lab, v in json.load(open(f)).items():
            for r in v: J.append(((f[6:10]) + ":" + lab, ast.literal_eval(r["key"])))
    with Pool(int(os.environ.get("NPROC", "4"))) as p, open("mine/frozen.jsonl", "w") as out:
        for r in p.imap_unordered(go, J, chunksize=8): out.write(json.dumps(r) + "\n")
