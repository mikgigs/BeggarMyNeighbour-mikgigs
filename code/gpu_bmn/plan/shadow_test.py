"""Test A (shadowing): do long finite games pass close to known cycles, and does a single card swap at their closest
positions land on a cycle? CPU only, minutes.

For each brute-force search TAG: long-game examples from brute/TAG/*.log ('longest=L example=X/Y'), known cycles
from brute/analysis_cycles.txt. Per long game: play it, and at every trick compare the position with every cycle
position of the same hand sizes (cards that differ, mover aligned). Report the minimum. Then, at the K closest
positions of the game, try every swap of two cards of different kind and play to a repeat (cap); count loops found
and whether they are known.
Usage (project root): python -u gpu_bmn/plan/shadow_test.py TAG [K] [THREADS]  -> gpu_bmn/plan/shadow_TAG.txt
"""
import glob, multiprocessing, os, re, sys, time
from collections import deque
sys.path.insert(0, os.path.abspath("gpu_bmn"))
import process_skeleton as ps

PEN = {"-": 0, "J": 1, "Q": 2, "K": 3, "A": 4}
CAP = 60000   # cards played before a swapped position counts as finite


def states_of(x, y, cap=100000):
    """Positions (a, b, p) at trick starts of a game, until it ends or repeats."""
    a, b, p = deque(x), deque(y), 0
    out, played = [], 0
    while a and b and played < cap:
        out.append(("".join(a), "".join(b), p))
        hands = (a, b); pile = []; battle, tp = False, 1
        while tp > 0:
            h = hands[p]
            if not h:
                return out
            c = h.popleft(); pile.append(c); played += 1
            if c == "-":
                if battle:
                    tp -= 1
                else:
                    p ^= 1
            else:
                battle, tp = True, PEN[c]; p ^= 1
        p ^= 1
        hands[p].extend(pile)
    return out


def diff(s, t):
    (a, b, p), (c, d, q) = s, t
    if p != q:
        c, d = d, c
    if len(a) != len(c):
        return 99
    return sum(u != v for u, v in zip(a + b, c + d))


def swap_job(args):
    a, b, p, known = args
    s = a + b; n = len(a); found = {}
    for i in range(len(s)):
        for j in range(i + 1, len(s)):
            if s[i] == s[j]:
                continue
            t = list(s); t[i], t[j] = t[j], t[i]; t = "".join(t)
            st = ps.loop_of((t[:n], t[n:], p))
            if st:
                k = "/".join(min(ps.norm(q) for q in st))
                found[k] = (len(st), k in known)
    return found


def main():
    tag = sys.argv[1]; K = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    threads = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    out = open(f"gpu_bmn/plan/shadow_{tag}.txt", "w")
    say = lambda s: (print(s, flush=True), out.write(s + "\n"), out.flush())
    games = []
    for f in glob.glob(f"gpu_bmn/plan/brute/{tag}/*.log"):
        for m in re.finditer(r"longest=(\d+) example=(\S+)/(\S+)", open(f).read()):
            games.append((int(m.group(1)), m.group(2), m.group(3)))
    games = sorted(set(games), reverse=True)
    cyc, known = [], set()
    for l in open("gpu_bmn/plan/brute/analysis_cycles.txt"):
        w = l.split()
        if w and w[0] == tag:
            k = w[w.index("cycle") + 1]; known.add(k)
            cyc += ps.loop_of(tuple(k.split("/")) + (0,))
    say(f"{tag}: {len(games)} long games (longest {games[0][0]} cards), {len(known)} known cycles, {len(cyc)} cycle positions")
    t0 = time.time()
    with multiprocessing.Pool(threads) as pool:
        for L, x, y in games[:10]:
            st = states_of(x, y)
            dist = [(min(diff(s, c) for c in cyc), i) for i, s in enumerate(st)]
            best = sorted(dist)[:K]
            say(f"game {L} cards, {len(st)} tricks: closest approach to a known cycle {best[0][0]} cards different "
                f"(at trick {best[0][1]}); positions within 4 cards: {sum(d <= 4 for d, _ in dist)}")
            res = pool.map(swap_job, [st[i] + (known,) for _, i in best])
            loops = {}
            for r in res:
                loops.update(r)
            say(f"   single swaps at its {K} closest positions: {len(loops)} loops "
                f"({sum(1 for v in loops.values() if v[1])} known, {sum(1 for v in loops.values() if not v[1])} new)"
                + "".join(f"\n     NEW {k} ({v[0]} tricks)" for k, v in loops.items() if not v[1]) + f"  ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
