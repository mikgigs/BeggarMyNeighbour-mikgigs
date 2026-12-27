"""Squeeze the minimal-hand / junction searches with proved pruning (LEMMAS.md, Lemma 5 extended):
a big-hand prefix p is DEAD at a position (small hand S, big hand leads) if, whatever follows p,
  - the small hand runs out (game ends), or
  - the small hand holds only blanks (Lemma 1: game ends), or
  - [MINHAND mode] the small hand drops below |S| cards between tricks (S is assumed the smallest hand of the cycle),
before the big hand plays past p. Prefixes are explored as a tree: a prefix is extended only while undecided.
Shares are EXACT for the part's composition (body of L cards with the remaining courts, all arrangements equally weighted).
Usage: python3 squeeze.py N PACK DEPTH [minhand|junction] -> squeeze/<N>_<mode>_<DEPTH>.txt"""
import sys, os, itertools, time
from fractions import Fraction
from math import comb
from multiprocessing import Pool
os.chdir(os.path.dirname(os.path.abspath(__file__)))
PEN = {"J": 1, "Q": 2, "K": 3, "A": 4}

def judge(S, p, minhand):
    """'dead', 'need' (big hand must play past p) or 'open' (undecided within the trick limit)."""
    h = [list(p) + [None], list(S)]; mover = 0; m = len(S)
    for _ in range(300):
        pile = []; owed, pay = 1, False
        while owed > 0:
            if not h[mover]:
                return "dead" if mover == 1 else "need"
            c = h[mover].pop(0)
            if c is None: return "need"
            pile.append(c)
            if c in PEN: owed, pay = PEN[c], True; mover ^= 1
            elif pay: owed -= 1
            else: mover ^= 1
        mover ^= 1
        # won pile goes behind the unknown rest of the big hand (h[0] keeps None in place) or to the small hand's bottom
        h[mover] += pile
        sm = h[1]
        if not sm: return "dead"
        if not any(x in PEN for x in sm): return "dead"
        if minhand and len(sm) < m: return "dead"
    return "open"

def explore(args):
    """DFS from a first card; returns (dead_weight, open_weight, nodes) as Fractions of all arrangements."""
    S, counts, L, depth, minhand, first = args
    dead = Fraction(0); opn = Fraction(0); nodes = 0
    stack = [(first, Fraction(counts[first], L), dict(counts, **{first: counts[first] - 1}))]
    while stack:
        p, w, cnt = stack.pop(); nodes += 1
        r = judge(S, p, minhand)
        if r == "dead": dead += w; continue
        if r == "open" or len(p) >= depth: opn += w; continue
        left = L - len(p)
        for c, k in cnt.items():
            if k: stack.append((p + c, w * Fraction(k, left), dict(cnt, **{c: k - 1})))
    return dead, opn, nodes

def part_counts(N, pack, S, T):
    cnt = {"-": 0, "J": 0, "Q": 0, "K": 0, "A": 0}
    for ch in pack: cnt[ch] += 1
    for ch in S + T:
        if ch != "-": cnt[ch] -= 1
    L = N - len(S) - len(T); cnt["-"] = L - sum(v for k, v in cnt.items() if k != "-")
    return cnt, L

def size(cnt, L):
    k = sum(v for c, v in cnt.items() if c != "-"); n = comb(L, k); r = k
    for c in "JQKA":
        n *= comb(r, cnt[c]); r -= cnt[c]
    return n

if __name__ == "__main__":
    N, pack, depth = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]); mode = sys.argv[4] if len(sys.argv) > 4 else "minhand"
    minhand = mode == "minhand"
    if mode == "minhand":
        parts = [(S, T) for S in ("Q--", "QJ-", "KJ-", "AJ-", "JJ-", "-J-") for T in ("J-", "Q--", "K---", "A----")]
    else:   # J- junction search (smallest hand 2): small hand J-, every tail
        parts = [("J-", T) for T in ("J-", "Q--", "K---", "A----")]
    os.makedirs("squeeze", exist_ok=True)
    out = open(f"squeeze/{N}_{mode}_{depth}.txt", "w")
    say = lambda s: (print(s, flush=True), out.write(s + "\n"), out.flush())
    say(f"N={N} pack={pack} mode={mode} depth={depth}")
    tot_before = tot_after = 0; t0 = time.time()
    with Pool(int(os.environ.get("NPROC", "8"))) as pool:
        for S, T in parts:
            cnt, L = part_counts(N, pack, S, T)
            if min(cnt.values()) < 0: continue
            n = size(cnt, L)
            res = pool.map(explore, [(S, cnt, L, depth, minhand, c) for c in cnt if cnt[c]])
            dead = sum(r[0] for r in res); opn = sum(r[1] for r in res); nodes = sum(r[2] for r in res)
            tot_before += n; tot_after += n * (1 - dead)
            say(f"  {S:4} / {T:6}: positions {n:.3g}, provably dead {100 * float(dead):.2f}%, left {n * (1 - float(dead)):.3g} "
                f"(undecided at depth {depth}: {100 * float(opn):.2f}%; {nodes} tree nodes, {time.time() - t0:.0f} s)")
    say(f"TOTAL positions {tot_before:.4g} -> {tot_after:.4g} after pruning ({100 * (1 - tot_after / tot_before):.1f}% removed)")
