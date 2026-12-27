"""Words of cycles, full and reduced packs. For each distinct cycle: the trick program (winner change bit, court that ends
the trick) and its blocks, cut at the positions where the smaller hand is at its smallest over the cycle
(the generalized junction: J- for the full pack, Q--, K---, ... in packs without Jacks).

Usage: python3 words_reduced.py OUT.json FILE...    (FILE lines: a deal, or 'c n score deal source' as in the master file)
Each FILE is labelled by its name. Output: per cycle: label, size, length, closest/smallest hand, junction hand, program, block words."""
import sys, json, re, os
from collections import deque
from multiprocessing import Pool
from cycles import cycle_of, canon

PEN = {"J": 1, "Q": 2, "K": 3, "A": 4}

def trick_info(a, b, mover):
    """Play one trick; return (winner, last court) without building the next state."""
    hands = [deque(a), deque(b)]; owed, pay, last = 1, False, None
    while owed > 0:
        c = hands[mover].popleft()
        if c in PEN: owed, pay, last = PEN[c], True, c; mover ^= 1
        elif pay: owed -= 1
        else: mover ^= 1
    return mover ^ 1, last

def analyse(d):
    c = cycle_of(d, 200000)
    if not c: return None
    T = len(c)
    info = [trick_info(*s) for s in c]
    small = [min(len(a), len(b)) for a, b, _ in c]
    m = min(small)
    prog = []
    for i in range(T):
        w, court = info[i]; wp = info[i - 1][0]
        prog.append(("1" if w != wp else "0", court))
    # junctions: smallest-hand positions, cut blocks there
    js = [i for i in range(T) if small[i] == m]
    words = []
    for k, i in enumerate(js):
        j = js[(k + 1) % len(js)]
        L = (j - i) % T or T
        seg = [prog[(i + t) % T] for t in range(L)]
        words.append("".join(x[0] for x in seg) + " " + "".join(x[1] for x in seg))
    a, b, _ = c[js[0]]
    jhand = a if len(a) == m else b
    rot = min("".join(x[0] + x[1] for x in prog[i:] + prog[:i]) for i in range(T))
    return dict(key=str(canon(c)), n=len(a) + len(b), T=T, smallest=m, closest=max(small), junction=jhand,
                program=rot, words=sorted(set(words)))

def deals_of(path):
    for line in open(path):
        f = line.split()
        if not f or f[0].startswith("#"): continue
        d = next((x for x in f if "/" in x), None)
        if d: yield d

if __name__ == "__main__":
    out, files = sys.argv[1], sys.argv[2:]
    res = {}
    with Pool(int(os.environ.get("NPROC", "26"))) as pool:
        for path in files:
            lab = os.path.basename(path).replace(".txt", "")
            seen = set(); todo = []
            ds = list(deals_of(path))
            for r in pool.imap_unordered(analyse, ds, chunksize=64):
                if r and r["key"] not in seen:
                    seen.add(r["key"]); r["label"] = lab; todo.append(r)
            res[lab] = todo
            print(lab, len(ds), "deals", len(todo), "cycles", flush=True)
            json.dump(res, open(out, "w"))
    json.dump(res, open(out, "w"))
