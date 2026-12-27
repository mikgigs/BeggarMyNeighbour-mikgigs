"""Atlas: ALL cycles of a pack at a size, reachable or not, by brute force over every position. CPU.

A position is (leader's hand, other hand) at the start of a trick; the leader is written first, so the mover is
implicit. Every position goes, after one trick, to one position or to the end of the game. For one size, all
positions (every arrangement of the courts and blanks, every split h = 1..n-1) are mapped once; the loops of this
map are all cycles of that size, of any period. A cycle is reachable if some equal deal (h = n/2, n even) leads into
it. Reachable cycles are compared with ALL_INFINITE_DECKS_MASTER.txt.
Resumable: one result line per size in OUT (sizes already there are skipped); cycles in OUT_cycles.txt.
Usage (project root): python -u gpu_bmn/plan/atlas.py COURTS NMIN NMAX OUT [PROCS]
  COURTS: courts per rank (1 = one J, Q, K, A)
"""
import itertools, json, multiprocessing, os, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn"))
import process_skeleton as ps

PEN = {"-": 0, "J": 1, "Q": 2, "K": 3, "A": 4}


def step(lead, oth):
    """One trick from (leader, other); returns the next (leader, other) or None if the game ends."""
    hands = [list(lead), list(oth)]; ix = [0, 0]; p = 0; pile = []; battle, tp = False, 1
    while tp > 0:
        if ix[p] >= len(hands[p]):
            return None
        c = hands[p][ix[p]]; ix[p] += 1; pile.append(c)
        if c == "-":
            if battle:
                tp -= 1
            else:
                p ^= 1
        else:
            battle, tp = True, PEN[c]; p ^= 1
    w = p ^ 1                                 # the player who played the last court wins
    rest = ["".join(hands[0][ix[0]:]), "".join(hands[1][ix[1]:])]
    rest[w] += "".join(pile)
    if not rest[0] or not rest[1]:
        return None
    return (rest[w], rest[1 - w])


def positions(n, courts):
    # arrangements: choose places for the courts, then their order (distinct permutations of the court multiset)
    corder = sorted(set(itertools.permutations(courts)))
    for places in itertools.combinations(range(n), len(courts)):
        for co in corder:
            s = ["-"] * n
            for pl, c in zip(places, co):
                s[pl] = c
            s = "".join(s)
            for h in range(1, n):
                yield s[:h], s[h:]


def census(args):
    n, courts = args
    t0 = time.time()
    nxt = {}
    for pos in positions(n, courts):
        nxt[pos] = step(*pos)
    # cycles of the functional graph
    color = {}; cycles = []
    for start in nxt:
        if start in color:
            continue
        path = []; x = start
        while x is not None and x not in color:
            color[x] = 1; path.append(x); x = nxt[x]
        if x is not None and color[x] == 1:          # a new cycle closes inside this path
            i = path.index(x); cycles.append(path[i:])
        for y in path:
            color[y] = 2
    # reachability from equal deals
    cyc_of = {}
    for ci, c in enumerate(cycles):
        for s in c:
            cyc_of[s] = ci
    reach = set()
    if n % 2 == 0:
        memo = {}
        for pos in nxt:
            if len(pos[0]) != n // 2:
                continue
            x = pos; seen = []
            while x is not None and x not in cyc_of and x not in memo:
                seen.append(x); x = nxt[x]
            r = cyc_of.get(x) if x is not None and x not in memo else memo.get(x)
            for y in seen:
                memo[y] = r
            if r is not None:
                reach.add(r)
    out = []
    for ci, c in enumerate(cycles):
        key = min(c)
        sm = [min(len(a), len(b)) for a, b in c]
        out.append(dict(key="/".join(key), tricks=len(c), smallest=min(sm), closest=max(sm), reachable=ci in reach))
    return n, len(nxt), out, time.time() - t0


def main():
    c, nmin, nmax, outf = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    procs = int(sys.argv[5]) if len(sys.argv) > 5 else 8
    courts = "JQKA" * c
    done = set()
    if os.path.exists(outf):
        done = {json.loads(l)["n"] for l in open(outf)}
    master = {}
    for l in open("ALL_INFINITE_DECKS_MASTER.txt"):
        w = l.split()
        if len(w) > 3 and w[0] == str(c):
            x, y = w[3].split("/"); st = ps.loop_of((x, y, 0))
            if st:
                key = min(((a, b) if p == 0 else (b, a)) for a, b, p in st)
                master.setdefault(int(w[1]), set()).add("/".join(key))
    todo = [n for n in range(nmin, nmax + 1) if n not in done and n >= len(courts) + 1]
    print(f"{c} court(s): sizes {todo}, {procs} processes", flush=True)
    with multiprocessing.Pool(procs) as pool, open(outf, "a") as fo, open(outf.replace(".txt", "") + "_cycles.txt", "a") as fc:
        for n, npos, cyc, sec in pool.imap_unordered(census, [(n, courts) for n in sorted(todo, reverse=True)]):
            r = [x for x in cyc if x["reachable"]]
            known = master.get(n, set())
            rk = {x["key"] for x in r}
            line = dict(n=n, positions=npos, cycles=len(cyc), reachable=len(r), unreachable=len(cyc) - len(r),
                        master_reachable=len(known), reachable_not_in_master=len(rk - known),
                        master_not_found=len(known - rk), tricks=sorted({x["tricks"] for x in cyc}), sec=round(sec))
            fo.write(json.dumps(line) + "\n"); fo.flush()
            for x in cyc:
                fc.write(json.dumps(dict(n=n, **x)) + "\n")
            fc.flush()
            print(json.dumps(line), flush=True)


if __name__ == "__main__":
    main()
