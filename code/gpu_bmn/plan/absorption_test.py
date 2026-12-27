"""Absorption lemma test. For a cycle (smallest position, leader first) and a card Y at index j of a hand, follow
the PHYSICAL card Y through the play until the labelled position repeats (a multiple of the symbol period). Each
time Y is played, r = penalty cards still to pay just before it (0 if Y is not played as a penalty payment).
capacity(Y) = min(r - 1) over these plays (>= 0 only if Y is always played as a payment with r >= 1).
Prediction: inserting k blanks right before Y gives a position on a cycle iff k <= capacity.
Checked for k = 1, 2, 3 against the real play. Output gpu_bmn/plan/absorption_test.txt.
Usage (project root): python -u gpu_bmn/plan/absorption_test.py PACK PER_SIZE [THREADS]
"""
import collections, json, multiprocessing, os, random, sys
from collections import deque
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
from family_windows import cycle_from

PEN = {"-": 0, "J": 1, "Q": 2, "K": 3, "A": 4}


def capacities(a, b):
    """capacity per card label (index in a+b), following the labelled play until the labelled state repeats."""
    lab = [(c, i) for i, c in enumerate(a + b)]
    h = [deque(lab[:len(a)]), deque(lab[len(a):])]; p = 0
    cap = {i: 10 ** 9 for i in range(len(lab))}
    start = (tuple(h[0]), tuple(h[1]), 0)
    for _ in range(200000):
        pile = []; battle, tp = False, 1
        while tp > 0:
            x = h[p].popleft(); pile.append(x)
            r = tp if battle else 0
            cap[x[1]] = min(cap[x[1]], r - 1 if battle else -1)
            if x[0] == "-":
                if battle:
                    tp -= 1
                else:
                    p ^= 1
            else:
                battle, tp = True, PEN[x[0]]; p ^= 1
        p ^= 1
        h[p].extend(pile)
        st = (tuple(h[p]), tuple(h[1 - p]), 0)
        if st == start:
            return cap
    return None


def job(args):
    key, kmax = args
    a, b = key.split("/")
    cap = capacities(a, b)
    if cap is None:
        return None
    rows = []
    for side, hh in ((0, a), (1, b)):
        off = 0 if side == 0 else len(a)
        for j in range(len(hh)):                         # insert right before card j of this hand
            nxt = next((q for q in range(j, len(hh)) if hh[q] != "-"), None)
            c = cap[off + nxt] if nxt is not None else -1   # blanks are identical: the slot is before the next court
            for k in range(1, kmax + 1):
                t = hh[:j] + "-" * k + hh[j:]
                real = cycle_from((t, b) if side == 0 else (a, t)) is not None
                rows.append((k, c >= k, real))
    return len(a) + len(b), rows


def main():
    pack = sys.argv[1]; per = int(sys.argv[2]); threads = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    by = collections.defaultdict(list)
    for l in open("gpu_bmn/plan/cycle_bank.jsonl"):
        if f'"pack": "{pack}"' in l:
            e = json.loads(l); by[e["n"]].append(e["key"])
    random.seed(13); sample = []
    for n, ks in sorted(by.items()):
        sample += random.sample(ks, min(per, len(ks)))
    tab = collections.Counter(); skipped = 0
    with multiprocessing.Pool(threads) as pool:
        for r in pool.imap_unordered(job, [(k, 3) for k in sample], chunksize=8):
            if r is None:
                skipped += 1; continue
            for k, pred, real in r[1]:
                tab[(k, pred, real)] += 1
    out = open("gpu_bmn/plan/absorption_test.txt", "a")
    say = lambda s: (print(s, flush=True), out.write(s + "\n"))
    say(f"{pack}: {len(sample) - skipped} cycles ({skipped} skipped), insertions right before a card, k blanks")
    for k in (1, 2, 3):
        tp, fp, fn, tn = tab[(k, True, True)], tab[(k, True, False)], tab[(k, False, True)], tab[(k, False, False)]
        say(f"  k={k}: predicted&real {tp}, predicted not real {fp}, real not predicted {fn}, neither {tn}")


if __name__ == "__main__":
    main()
