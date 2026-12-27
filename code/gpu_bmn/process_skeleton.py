"""Turn --skeleton hits into cycles and 26/26-style deals.

Usage: process_skeleton.py SIZE HITS_FILE DEALS_OUT [SECONDS]
Each hit is a pattern with H for K or A. Plays one real deck per pattern, groups into cycles, rewinds cycles from
closest to even first, replays every deal found, and writes the deals that are not in the master file.
"""
import collections
import json
import sys
import time
from collections import deque

PEN = {"-": 0, "J": 1, "Q": 2, "K": 3, "A": 4}
MASTER = "ALL_INFINITE_DECKS_MASTER.txt"


def loop_of(state):
    x, y, p = state
    a, b = deque(x), deque(y)
    seen = {}
    states = []
    while a and b:
        key = ("".join(a), "".join(b), p)
        if key in seen:
            return states[seen[key]:]
        seen[key] = len(states)
        states.append(key)
        hands = (a, b)
        pile = []
        battle, to_play = False, 1
        while to_play > 0:
            h = hands[p]
            if not h:
                break
            c = h.popleft()
            pile.append(c)
            if c == "-":
                if battle:
                    to_play -= 1
                else:
                    p ^= 1
            else:
                battle, to_play = True, PEN[c]
                p ^= 1
        p ^= 1
        hands[p].extend(pile)
    return None


def norm(s):
    return (s[0], s[1]) if s[2] == 0 else (s[1], s[0])


def replay_pile(pile, q):
    got = ([], [])
    p = q
    battle, to_play = False, 1
    for c in pile:
        if to_play <= 0:
            return None
        got[p].append(c)
        if c == "-":
            if battle:
                to_play -= 1
            else:
                p ^= 1
        else:
            battle, to_play = True, PEN[c]
            p ^= 1
    if to_play != 0 or not battle:
        return None
    return "".join(got[0]), "".join(got[1]), p ^ 1


def predecessors(state):
    a, b, p = state
    w = (a, b)[p]
    out = []
    for L in range(2, len(w) + 1):
        pile = w[-L:]
        if pile[-1] != "-":
            continue
        rest = [a, b]
        rest[p] = w[:-L]
        for q in (0, 1):
            r = replay_pile(pile, q)
            if r is not None and r[2] == p:
                out.append((r[0] + rest[0], r[1] + rest[1], q))
    return out


def rewind(st, half, seconds):
    frontier = set(st)
    seen = set(frontier)
    deals = {(a + b if p == 0 else b + a) for a, b, p in seen if len(a) == half}
    t = time.time()
    while frontier and time.time() - t < seconds and len(seen) < 300000:
        nxt = set()
        for s in frontier:
            for x in predecessors(s):
                if x not in seen:
                    seen.add(x)
                    nxt.add(x)
                    if len(x[0]) == half:
                        deals.add(x[0] + x[1] if x[2] == 0 else x[1] + x[0])
        frontier = nxt
    return deals, not frontier


def expand(deal):
    """Every K/A assignment of a real deal's H slots gives an infinite deal in this regime; used only for reporting."""
    return deal


def real_deck(pattern):
    out, seen = [], 0
    for ch in pattern:
        if ch == "H":
            out.append("K" if seen < 4 else "A")
            seen += 1
        else:
            out.append(ch)
    return "".join(out)


def main():
    size, hits, out_path = int(sys.argv[1]), sys.argv[2], sys.argv[3]
    budget = float(sys.argv[4]) if len(sys.argv) > 4 else 300
    half = size // 2
    known = set()
    for line in open(MASTER, encoding="utf-8"):
        if not line.startswith("#"):
            f = line.split()
            if f[:2] == ["4", str(size)]:
                known.add(f[3].replace("/", ""))
    loops = {}
    patterns = 0
    for line in open(hits):
        if line.strip():
            patterns += 1
            x, y = real_deck(line.split()[1]).split("/")
            st = loop_of((x, y, 0))
            if st:
                loops.setdefault(min(norm(s) for s in st), st)
    spread = {k: min(abs(len(s[0]) - half) for s in st) for k, st in loops.items()}
    print(f"size {size}: patterns {patterns}, cycles {len(loops)}, closest to even: {sorted(collections.Counter(spread.values()).items())[:8]}, lengths: {collections.Counter(len(s) for s in loops.values()).most_common(6)}", flush=True)
    t0 = time.time()
    done = reach = cut = 0
    fresh = set()
    alldeals = set()
    with open(out_path, "w") as out:
        for k in sorted(loops, key=lambda z: spread[z]):
            if time.time() - t0 > budget:
                break
            done += 1
            deals, complete = rewind(loops[k], half, 30)
            cut += not complete
            good = {d for d in deals if loop_of((d[:half], d[half:], 0))}
            assert good == deals, "a rewound deal did not loop"
            if deals:
                reach += 1
                alldeals |= deals
                new = deals - known
                fresh |= new
                out.write(f"# cycle {len(loops[k])} tricks, closest {spread[k]}, deals {len(deals)}, key {k[0]}/{k[1]}\n")
                for d in sorted(new):
                    out.write(f"{d[:half]}/{d[half:]}\n")
                out.flush()
    print(f"size {size}: rewound {done} of {len(loops)} cycles, stopped at the time limit {cut}; reachable from an even deal: {reach}; even deals {len(alldeals)}, not in master {len(fresh)}", flush=True)


if __name__ == "__main__":
    main()
