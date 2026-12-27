"""Cost of the minimal-hand ladder, CPU only: no games are searched.

A ladder step (N cards, pack, smallest hand m) plays every position with a small hand S of exactly m cards and the big
hand leading. Monte Carlo over all arrangements of the pack split at m:
  1. tails (pile-tail lemma, proved): a hand of 5+ cards ends with its last won pile, a court X followed by exactly
     PEN(X) blanks (J-, Q--, K---, A----); for hands of 2-4 cards it ends with a suffix of such a pile;
  2. Lemma 5 in minhand mode (squeeze.judge, as gen_prefixes.py): the big hand's first DEPTH cards are a dead prefix.
Positions = arrangements x share passing 1 and 2. GPU time at 1e8 and 3e8 positions/s (minhand_enum5 runs measured
0.7-1.1e8 with the GPU shared). The shares are estimates with their standard errors.
Usage (project root): python -u gpu_bmn/plan/ladder_count.py [SAMPLES] [THREADS]  -> gpu_bmn/plan/ladder_count.txt
"""
import math, os, random, sys, time
OUT = os.path.abspath("gpu_bmn/plan/ladder_count.txt")   # squeeze changes the working directory on import
from multiprocessing import Pool
sys.path.insert(0, os.path.abspath("gpu_bmn"))
from squeeze import judge

PEN = {"J": 1, "Q": 2, "K": 3, "A": 4}
DEPTH = 16
CASES = [  # (label, N, courts, m list)
    ("control JQKA3_34 (balanced cycle m=5)", 34, "JJJQQQKKKAAA", [5]),
    ("control JJJQQQKKK_52 (m=6)", 52, "JJJQQQKKK", [6]),
    ("control JJJQQQKKK_44 (m=7, 8)", 44, "JJJQQQKKK", [7, 8]),
    ("gap 3 courts 42", 42, "JJJQQQKKKAAA", [4, 5, 6, 7, 8, 9]),
    ("gap 3 courts 50", 50, "JJJQQQKKKAAA", [4, 5, 6, 7, 8, 9]),
]


def tail_ok(h):
    """The hand ends with (a suffix of) its last won pile: court X then exactly PEN(X) blanks."""
    i = len(h) - 1
    while i >= 0 and h[i] == "-":
        i -= 1
    nb = len(h) - 1 - i
    if i < 0:                       # only blanks: allowed only as a short suffix of a pile (hand of <= 4 cards)
        return nb <= 4
    return nb == PEN[h[i]]


def arrangements(n, courts):
    a = math.factorial(n) // math.factorial(n - len(courts))
    for c in set(courts):
        a //= math.factorial(courts.count(c))
    return a


def work(args):
    n, courts, m, k, seed = args
    rnd = random.Random(seed)
    deck = list(courts + "-" * (n - len(courts)))
    tails = live = 0
    for _ in range(k):
        rnd.shuffle(deck)
        S, B = "".join(deck[:m]), "".join(deck[m:])
        if not (tail_ok(S) and tail_ok(B)):
            continue
        tails += 1
        if judge(S, B[:DEPTH], True) != "dead":
            live += 1
    return tails, live


def main():
    samples = int(sys.argv[1]) if len(sys.argv) > 1 else 400000
    threads = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    out = open(OUT, "w")
    say = lambda s: (print(s, flush=True), out.write(s + "\n"), out.flush())
    say(f"Minimal-hand ladder cost, {time.strftime('%Y-%m-%d %H:%M')}: {samples:,} random positions per step, prefix depth {DEPTH}")
    t0 = time.time()
    with Pool(threads) as pool:
        for label, n, courts, ms in CASES:
            A = arrangements(n, courts)
            say(f"\n{label}: {A:.3e} arrangements")
            tot = 0.0
            for m in ms:
                per = samples // threads
                res = pool.map(work, [(n, courts, m, per, 1000 * m + n * 7 + i) for i in range(threads)])
                k = per * threads
                tails, live = sum(r[0] for r in res), sum(r[1] for r in res)
                share = live / k
                err = math.sqrt(max(live, 1)) / k
                pos = A * share
                tot += pos
                say(f"  m={m}: tails pass {100 * tails / k:.2f}%, live after Lemma 5 {100 * share:.3f}% (+-{100 * err:.3f}) "
                    f"-> {pos:.3e} positions = {pos / 1e8 / 3600:,.1f} h at 1e8/s, {pos / 3e8 / 3600:,.1f} h at 3e8/s "
                    f"({time.time() - t0:.0f} s)")
            if len(ms) > 1:
                say(f"  all m {ms[0]}-{ms[-1]}: {tot:.3e} positions = {tot / 1e8 / 86400:,.1f} days at 1e8/s, "
                    f"{tot / 3e8 / 86400:,.1f} days at 3e8/s")
    say(f"\ndone in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
