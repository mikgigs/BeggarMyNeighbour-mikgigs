import sys
from collections import deque, defaultdict
PEN = {"J": 1, "Q": 2, "K": 3, "A": 4}

def trick(h0, h1, mover):
    hands = [deque(h0), deque(h1)]
    pile, owed, pay = [], 1, False
    while owed > 0 and hands[mover]:
        c = hands[mover].popleft(); pile.append(c)
        if c in PEN:
            owed, pay = PEN[c], True; mover ^= 1
        elif pay:
            owed -= 1
        else:
            mover ^= 1
    mover ^= 1
    if not hands[0] or not hands[1]:
        if owed > 0: return None
    hands[mover].extend(pile)
    if not hands[0] or not hands[1]: return None
    return "".join(hands[0]), "".join(hands[1]), mover

def cycle_of(deal, maxt=100000):
    a, b = deal.split("/"); st = (a, b, 0); seen = {}; seq = []
    while st and st not in seen:
        seen[st] = len(seq); seq.append(st)
        if len(seq) > maxt: return None
        st = trick(*st)
    if st is None: return None
    return seq[seen[st]:]

def canon(cyc):
    keys = []
    for a, b, m in cyc:
        keys.append((a, b, m)); keys.append((b, a, 1 - m))
    return min(keys)

if __name__ == "__main__":
    by = defaultdict(dict)
    for line in open(sys.argv[1]):
        n, d = line.split(); n = int(n)
        cyc = cycle_of(d)
        if cyc is None: print("NOT INFINITE", d); continue
        k = canon(cyc)
        if k not in by[n]: by[n][k] = (d, cyc, 0)
        dd, cc, cnt = by[n][k]; by[n][k] = (dd, cc, cnt + 1)
    for n in sorted(by):
        print(f"=== n={n}: {len(by[n])} cycles")
        for k, (d, cyc, cnt) in by[n].items():
            closest = max(min(len(a), len(b)) for a, b, m in cyc)
            junc = [(a, b, m) for a, b, m in cyc if min(len(a), len(b)) == 2]
            wins1 = sum(1 for i in range(len(cyc)) if cyc[(i+1) % len(cyc)][2] == 0)
            print(f" len={len(cyc)} deals={cnt} closest={closest} junctions={len(junc)} p1wins={wins1} deal={d}")
            for a, b, m in junc[:3]:
                small, big = (a, b) if len(a) == 2 else (b, a)
                print(f"    junction small={small} big={big}")
