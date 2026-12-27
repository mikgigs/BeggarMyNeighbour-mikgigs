"""Test C: laws that hold in every known cycle (candidate period-free necessary conditions). CPU, minutes.

For distinct cycles from ALL_INFINITE_DECKS_MASTER.txt (up to MAXPER per pack and size) and brute/analysis_cycles.txt:
deck size n, courts c (per rank), tricks T, cards played N, tricks won and cards played per player per period
(labels fixed along the cycle), smallest and largest hand. Then candidate laws are checked on all of them and the
ones without a counterexample are listed.
Usage (project root): python -u gpu_bmn/plan/invariant_test.py [MAXPER]  -> gpu_bmn/plan/invariant_test.txt
"""
import collections, os, random, sys
from collections import deque
sys.path.insert(0, os.path.abspath("gpu_bmn"))
import process_skeleton as ps

PEN = {"-": 0, "J": 1, "Q": 2, "K": 3, "A": 4}


def stats(st):
    """Per period, with player labels fixed: tricks won W, cards played P, cards won C, per player."""
    a, b, p = st[0]
    hs = [deque(a), deque(b)]
    W, P, C, S = [0, 0], [0, 0], [0, 0], [0, 0]   # S: penalty blanks paid by each player
    piles = []
    for _ in range(len(st)):
        pile = []; battle, tp = False, 1; last = None
        while tp > 0:
            c = hs[p].popleft(); pile.append(c); P[p] += 1
            if c == "-":
                if battle:
                    tp -= 1; S[p] += 1
                else:
                    p ^= 1
            else:
                battle, tp, last = True, PEN[c], c; p ^= 1
        p ^= 1
        hs[p].extend(pile); W[p] += 1; C[p] += len(pile); piles.append((len(pile), last))
    return W, P, C, S, piles


def main():
    maxper = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    random.seed(7)
    by = collections.defaultdict(list)
    for l in open("ALL_INFINITE_DECKS_MASTER.txt"):
        w = l.split()
        if len(w) > 3 and "/" in w[3] and int(w[1]) <= 52:
            by[(int(w[0]), int(w[1]))].append(w[3])
    rows, seen = [], set()
    for (c, n), decks in sorted(by.items()):
        k = 0
        for d in random.sample(decks, min(len(decks), 600)):
            x, y = d.split("/"); st = ps.loop_of((x, y, 0))
            if not st:
                continue
            key = min(ps.norm(q) for q in st)
            if key in seen:
                continue
            seen.add(key)
            W, P, C, S, piles = stats(st)
            hands = [len(s[0]) for s in st]
            courts = "".join(ch for ch in x + y if ch != "-")
            rows.append(dict(c=c, n=n, T=len(st), N=sum(P), W=W, P=P, C=C, S=S, nc=len(courts),
                             blanks=n - len(courts), hmin=min(min(h, n - h) for h in hands),
                             piles=piles, lastJ=sum(1 for _, r in piles if r == "J")))
            k += 1
            if k >= maxper:
                break
    out = open("gpu_bmn/plan/invariant_test.txt", "w")
    say = lambda s: (print(s, flush=True), out.write(s + "\n"))
    say(f"{len(rows)} distinct cycles, packs {sorted({(r['c'], r['n']) for r in rows})[:3]} ... "
        f"sizes {min(r['n'] for r in rows)}-{max(r['n'] for r in rows)}")
    laws = {
        "both players play the same number of cards per period (P0 = P1)": lambda r: r["P"][0] == r["P"][1],
        "each player wins as many cards as it plays (C = P), sanity": lambda r: r["C"] == r["P"],
        "both players win the same number of tricks (W0 = W1)": lambda r: r["W"][0] == r["W"][1],
        "N is even": lambda r: r["N"] % 2 == 0,
        "T is even": lambda r: r["T"] % 2 == 0,
        "N is a multiple of n (each card played equally often)": lambda r: r["N"] % r["n"] == 0,
        "every trick of the period ends with a Jack": lambda r: r["lastJ"] == r["T"],
        "at least one trick ends with a Jack": lambda r: r["lastJ"] >= 1,
        "penalty blanks paid by the two players are equal": lambda r: r["S"][0] == r["S"][1],
        "blanks <= 1.25 x courts (blank budget)": lambda r: r["blanks"] <= 1.25 * r["nc"],
        "smallest hand <= 2": lambda r: r["hmin"] <= 2,
        "N / T between 5 and 9": lambda r: 5 <= r["N"] / r["T"] <= 9,
    }
    for name, f in laws.items():
        bad = [r for r in rows if not f(r)]
        say(f"{'HOLDS ' if not bad else 'fails '} {name}: {len(rows) - len(bad)} of {len(rows)}"
            + (f"; e.g. courts {bad[0]['c']} n={bad[0]['n']} T={bad[0]['T']} N={bad[0]['N']} W={bad[0]['W']} P={bad[0]['P']}" if bad else ""))
    r1 = collections.Counter(round(r["N"] / r["T"], 1) for r in rows)
    say(f"N/T spread: min {min(r['N'] / r['T'] for r in rows):.2f}, max {max(r['N'] / r['T'] for r in rows):.2f}")
    g = collections.Counter((r["W"][0] - r["W"][1]) for r in rows)
    say(f"trick-win difference W0-W1 (labels as at the start): {sorted(g.items())[:12]}")


if __name__ == "__main__":
    main()
