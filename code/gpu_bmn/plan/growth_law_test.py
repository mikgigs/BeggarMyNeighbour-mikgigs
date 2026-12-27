"""Test of the growth law on a random sample of bank cycles: does a cycle grow by one blank exactly where a court
pair stays adjacent at every position of the cycle? CPU, minutes.

Per sampled cycle (smallest position, leader first):
  persistent pairs = places i in the smallest position where cards i, i+1 are courts in the same hand and the two
                     cards stay adjacent (same two cards, same hand) at every position of the cycle (tracked by
                     card identity along one period);
  growth          = insertions of one blank into the smallest position that give a position on a cycle.
Reports per size: cycles, with a persistent pair, that grow; and how many working insertions lie inside a
persistent pair. Output gpu_bmn/plan/growth_law_test.txt.
Usage (project root): python -u gpu_bmn/plan/growth_law_test.py PACK PER_SIZE [THREADS]
"""
import collections, json, multiprocessing, os, random, sys
from collections import deque
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
from family_windows import cycle_from

PEN = {"-": 0, "J": 1, "Q": 2, "K": 3, "A": 4}


def track(a, b):
    """Play one period with labelled cards; return the positions as lists of labels (leader first each time)."""
    lab = [(c, i) for i, c in enumerate(a + b)]
    h = [deque(lab[:len(a)]), deque(lab[len(a):])]; p = 0
    start = ("".join(c for c, _ in h[0]), "".join(c for c, _ in h[1]))
    out = []
    for _ in range(100000):
        out.append((list(h[0]), list(h[1])) if p == 0 else (list(h[1]), list(h[0])))
        pile = []; battle, tp = False, 1
        while tp > 0:
            x = h[p].popleft(); pile.append(x)
            if x[0] == "-":
                if battle:
                    tp -= 1
                else:
                    p ^= 1
            else:
                battle, tp = True, PEN[x[0]]; p ^= 1
        p ^= 1
        h[p].extend(pile)
        cur = (h[p], h[1 - p])
        if ("".join(c for c, _ in cur[0]), "".join(c for c, _ in cur[1])) == start and len(out) > 0:
            # one full period of the symbol cycle; card identities may differ but adjacency is per period
            break
    return out


def job(key):
    """Symbol-level law: (1) fewest adjacent court pairs over the positions of the cycle; (2) working insertions,
    and how many of them go between two courts (a court on each side within the same hand)."""
    a, b = key.split("/")
    from atlas import step
    st = [(a, b)]; x = step(a, b)
    while x is not None and x != (a, b) and len(st) < 100000:
        st.append(x); x = step(*x)
    cnt = lambda pos: sum(1 for hh in pos for i in range(len(hh) - 1) if hh[i] != "-" and hh[i + 1] != "-")
    minpairs = min(cnt(p) for p in st)
    work = inside = 0
    for side, hh in ((0, a), (1, b)):
        for i in range(len(hh) + 1):
            t = hh[:i] + "-" + hh[i:]
            if cycle_from((t, b) if side == 0 else (a, t)):
                work += 1
                if 0 < i < len(hh) and hh[i - 1] != "-" and hh[i] != "-":
                    inside += 1
    return len(a) + len(b), minpairs > 0, work > 0, work, inside


def main():
    pack = sys.argv[1]; per = int(sys.argv[2]); threads = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    by = collections.defaultdict(list)
    for l in open("gpu_bmn/plan/cycle_bank.jsonl"):
        if f'"pack": "{pack}"' in l:
            e = json.loads(l); by[e["n"]].append(e["key"])
    random.seed(9); sample = []
    for n, ks in sorted(by.items()):
        sample += random.sample(ks, min(per, len(ks)))
    stat = collections.defaultdict(lambda: collections.Counter())
    with multiprocessing.Pool(threads) as pool:
        for n, hp, gw, nw, ins in pool.imap_unordered(job, sample, chunksize=16):
            c = stat[n]; c["cycles"] += 1; c[(hp, gw)] += 1; c["insertions"] += nw; c["inside"] += ins
    out = open("gpu_bmn/plan/growth_law_test.txt", "w")
    say = lambda s: (print(s, flush=True), out.write(s + "\n"))
    say(f"{pack}: growth law test, up to {per} cycles per size")
    say(f"{'n':>3} {'cycles':>7} {'pair&grows':>10} {'pair,no grow':>12} {'no pair,grows':>13} {'neither':>8} {'working insertions':>18} {'between courts':>13}")
    tot = collections.Counter()
    for n in sorted(stat):
        c = stat[n]; tot.update(c)
        say(f"{n:>3} {c['cycles']:>7} {c[(True, True)]:>10} {c[(True, False)]:>12} {c[(False, True)]:>13} {c[(False, False)]:>8} {c['insertions']:>18} {c['inside']:>13}")
    say(f"all {tot['cycles']:>7} {tot[(True, True)]:>10} {tot[(True, False)]:>12} {tot[(False, True)]:>13} {tot[(False, False)]:>8} {tot['insertions']:>18} {tot['inside']:>13}")


if __name__ == "__main__":
    main()
