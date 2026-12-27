"""Jack laws on bank cycles (4 courts): who wins the tricks, and do the physical cards return to their places after
one period? CPU, minutes. Output gpu_bmn/plan/jack_laws.txt.
Per cycle: share of tricks won by J/Q/K/A (last court of the trick); for each rank, whether every card of that rank
is back in its own place after one symbol period (labelled play), and the labelled period / symbol period.
Usage (project root): python -u gpu_bmn/plan/jack_laws.py [PER_CLASS] [THREADS]
"""
import collections, json, multiprocessing, os, random, sys
from collections import deque
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
from atlas import step

PEN = {"-": 0, "J": 1, "Q": 2, "K": 3, "A": 4}


def job(key):
    a, b = key.split("/")
    T = 1; x = step(a, b)
    while x != (a, b):
        x = step(*x); T += 1
    lab = [(c, i) for i, c in enumerate(a + b)]
    h = [deque(lab[:len(a)]), deque(lab[len(a):])]; p = 0
    wins = collections.Counter(); start = None; back = None; Lp = None
    start = (tuple(h[0]), tuple(h[1]))
    for t in range(1, 50 * T + 1):
        pile = []; battle, tp = False, 1; last = None
        while tp > 0:
            c = h[p].popleft(); pile.append(c)
            if c[0] == "-":
                if battle:
                    tp -= 1
                else:
                    p ^= 1
            else:
                battle, tp, last = True, PEN[c[0]], c[0]; p ^= 1
        p ^= 1
        h[p].extend(pile)
        if t <= T:
            wins[last] += 1
        cur = (tuple(h[p]), tuple(h[1 - p]))
        if t == T:
            # every card of a rank back in its own place after one period?
            pos = {lab_: (s, i) for s, hand in enumerate(cur) for i, (c, lab_) in enumerate(hand)}
            pos0 = {lab_: (s, i) for s, hand in enumerate(start) for i, (c, lab_) in enumerate(hand)}
            back = {r: all(pos[l] == pos0[l] for (c, l) in lab if c == r) for r in "JQKA-"}
        if cur == start:
            Lp = t; break
    return wins, back, (Lp // T if Lp else None), T


def main():
    per = int(sys.argv[1]) if len(sys.argv) > 1 else 3000; threads = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    cls = {"yes": [], "no": []}
    for l in open("gpu_bmn/plan/cycle_bank.jsonl"):
        if '"pack": "AAAAJJJJKKKKQQQQ"' in l and ('"reach": "yes"' in l or '"reach": "no"' in l):
            e = json.loads(l); cls[e["reach"]].append(e["key"])
    random.seed(4)
    out = open("gpu_bmn/plan/jack_laws.txt", "w"); say = lambda s: (print(s, flush=True), out.write(s + "\n"))
    with multiprocessing.Pool(threads) as pool:
        for r, keys in cls.items():
            sample = random.sample(keys, min(per, len(keys)))
            W = collections.Counter(); B = collections.Counter(); M = collections.Counter(); n = 0
            for wins, back, mult, T in pool.imap_unordered(job, sample, chunksize=8):
                n += 1; W.update(wins)
                for k, v in (back or {}).items():
                    B[k] += v
                M[mult] += 1
            tw = sum(W.values())
            say(f"reach={r}: {n} cycles")
            say("  tricks won by " + ", ".join(f"{k}: {100 * W[k] / tw:.1f}%" for k in "JQKA"))
            say("  every card of the rank back in its place after one period: " + ", ".join(f"{k}: {100 * B[k] / n:.0f}%" for k in "JQKA-"))
            say(f"  labelled period / symbol period: {sorted(M.items(), key=lambda kv: (kv[0] is None, kv[0] or 0))[:8]}")


if __name__ == "__main__":
    main()
