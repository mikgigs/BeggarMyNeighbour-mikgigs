"""Lazy complete search of equal deals: cards are unknown until played, court ranks are only bounded below
until a payment forces them. Each leaf stands for every deal consistent with what was revealed.

  python3 lazy_tree.py exact N COURTS_PER_RANK [CAP]   full DFS, weighted counts (validation on small packs)
  python3 lazy_tree.py probe N COURTS_PER_RANK PROBES   Knuth estimate of tree size and work
"""
import sys, math, random
from collections import deque

RANKS = (1, 2, 3, 4)


def assignments(groups, rem):
    """Ways to give ranks to courts whose rank is only bounded below. groups[lb] = number of courts with rank >= lb
    (exact ranks already removed from rem). rem[r] = rank-r cards still unassigned. Courts are distinct, cards of one
    rank are not. Returns the number of ways (0 if infeasible)."""
    # process lb = 4, 3, 2, 1: courts with lb take ranks >= lb
    def rec(lb, rem):
        if lb == 0:
            return 1
        g = groups[lb]
        avail = [r for r in RANKS if r >= lb]
        total = 0
        # distribute g courts among ranks in avail
        def dist(i, left, rem, ways):
            nonlocal total
            if i == len(avail) - 1:
                r = avail[i]
                if left <= rem[r]:
                    r2 = list(rem); r2[r] -= left
                    total += ways * rec(lb - 1, r2)
                return
            r = avail[i]
            for x in range(0, min(left, rem[r]) + 1):
                r2 = list(rem); r2[r] -= x
                dist(i + 1, left - x, r2, ways * math.comb(left, x))
        dist(0, g, rem, 1)
        return total
    return rec(4, list(rem))


class Game:
    __slots__ = ("hands", "kind", "lb", "exact", "ub", "uc", "rem")

    def copy(self):
        g = Game.__new__(Game)
        g.hands = [deque(self.hands[0]), deque(self.hands[1])]
        g.kind = list(self.kind); g.lb = list(self.lb); g.exact = list(self.exact)
        g.ub, g.uc = self.ub, self.uc; g.rem = list(self.rem)
        return g


def start(n, c):
    g = Game.__new__(Game)
    h = n // 2
    g.hands = [deque(range(h)), deque(range(h, n))]
    g.kind = [-1] * n; g.lb = [1] * n; g.exact = [0] * n
    g.uc = 4 * c; g.ub = n - 4 * c
    g.rem = [0, c, c, c, c]
    return g


def feasible(g):
    groups = [0] * 5
    for s in range(len(g.kind)):
        if g.kind[s] == 1 and not g.exact[s]:
            groups[g.lb[s]] += 1
    # unrevealed courts can take any rank: count them as lb=1
    groups[1] += g.uc
    return assignments(groups, g.rem) > 0


def weight(g):
    groups = [0] * 5
    for s in range(len(g.kind)):
        if g.kind[s] == 1 and not g.exact[s]:
            groups[g.lb[s]] += 1
    unknown_slots = g.ub + g.uc
    groups[1] += g.uc
    return math.comb(unknown_slots, g.uc) * assignments(groups, g.rem)


def run(g, mover, cards, cap, cont):
    """Play from a between-tricks position (or resume). Branch points call cont-style recursion via explore().
    Implemented as an explicit generator of events to keep the DFS simple."""
    raise NotImplementedError


# The DFS is written as one recursive function over a "machine state":
# (game, mover, phase vars of the current trick). Phase: pile list, owed info.
def step_all(g, st, cap, visit):
    """Advance deterministically until a branch is needed or the game ends. st = dict of trick state.
    Returns ('branch', kind, slot) or ('end', result)."""
    while True:
        m = st["mover"]
        if st["cards"] > cap:
            return ("end", "cap")
        if not g.hands[m]:
            return ("end", "finite")
        s = g.hands[m][0]
        if g.kind[s] == -1:
            return ("branch", "reveal", s)
        if st["need_rank_check"]:
            c = st["court"]
            p = st["paid"]
            if g.exact[c]:
                done = g.exact[c] == p
            elif g.lb[c] > p:
                done = False
            else:
                return ("branch", "rank", c)
            st["need_rank_check"] = False
            if done:
                if end_trick(g, st):
                    return ("end", "finite")
                visit(st)
                continue
            continue
        g.hands[m].popleft(); st["pile"].append(s); st["cards"] += 1
        if g.kind[s] == 1:
            st["court"] = s; st["paid"] = 0; st["pay"] = True; st["mover"] ^= 1
        elif st["pay"]:
            st["paid"] += 1; st["need_rank_check"] = True
        else:
            st["mover"] ^= 1


def end_trick(g, st):
    w = st["mover"] ^ 1
    g.hands[w].extend(st["pile"])
    st.update(mover=w, pile=[], pay=False, court=-1, paid=0, need_rank_check=False, tricks=st["tricks"] + 1)
    return not g.hands[0] or not g.hands[1]


def children(g, st, br):
    kind, s = br[1], br[2]
    out = []
    if kind == "reveal":
        if g.ub > 0:
            g2 = g.copy(); g2.kind[s] = 0; g2.ub -= 1; out.append((g2, dict(st, pile=list(st["pile"]))))
        if g.uc > 0:
            g2 = g.copy(); g2.kind[s] = 1; g2.uc -= 1
            if feasible(g2): out.append((g2, dict(st, pile=list(st["pile"]))))
    else:
        p = st["paid"]
        if g.rem[p] > 0:
            g2 = g.copy(); g2.exact[s] = p; g2.rem[p] -= 1
            if feasible(g2):
                s2 = dict(st, pile=list(st["pile"])); s2["need_rank_check"] = True; out.append((g2, s2))
        if p < 4:
            g2 = g.copy(); g2.lb[s] = p + 1
            if feasible(g2):
                s2 = dict(st, pile=list(st["pile"])); s2["need_rank_check"] = True; out.append((g2, s2))
    return out


def new_state():
    return dict(mover=0, pile=[], pay=False, court=-1, paid=0, need_rank_check=False, cards=0, tricks=0)


def exact(n, c, cap):
    stats = dict(nodes=0, leaves=0, w_total=0, w_inf=0, inf_leaves=0)
    sys.setrecursionlimit(100000)
    stack = [(start(n, c), new_state())]
    while stack:
        g, st = stack.pop()
        stats["nodes"] += 1
        br = step_all(g, st, cap, lambda s: None)
        if br[0] == "end":
            w = weight(g)
            stats["leaves"] += 1; stats["w_total"] += w
            if br[1] == "cap":
                stats["w_inf"] += w; stats["inf_leaves"] += 1
            continue
        stack.extend(children(g, st, br))
    return stats


def probe(n, c, cap, rng):
    """One Knuth probe: returns (estimated nodes, estimated leaves, estimated cards played)."""
    g, st = start(n, c), new_state()
    mult, nodes, work = 1, 0, 0
    while True:
        nodes += mult
        before = st["cards"]
        br = step_all(g, st, cap, lambda s: None)
        work += mult * (st["cards"] - before)
        if br[0] == "end":
            return nodes, mult, work, br[1]
        ch = children(g, st, br)
        mult *= len(ch)
        g, st = rng.choice(ch)


if __name__ == "__main__":
    mode, n, c = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    if mode == "exact":
        cap = int(sys.argv[4]) if len(sys.argv) > 4 else 20000
        s = exact(n, c, cap)
        deals = math.comb(n, 4 * c) * math.factorial(4 * c) // math.factorial(c) ** 4
        print(f"n={n} c={c} deals={deals} weighted total={s['w_total']} weighted infinite={s['w_inf']} "
              f"leaves={s['leaves']} nodes={s['nodes']} infinite leaves={s['inf_leaves']}")
    else:
        probes = int(sys.argv[4]); rng = random.Random(1)
        N = L = W = 0
        for i in range(probes):
            a, b, w, _ = probe(n, c, 20000, rng); N += a; L += b; W += w
        deals = math.comb(n, 4 * c) * math.factorial(4 * c) // math.factorial(c) ** 4
        print(f"n={n} c={c} probes={probes} deals={deals:.3g} est nodes={N/probes:.3g} est leaves={L/probes:.3g} "
              f"est cards played in tree={W/probes:.3g}  (brute force ~ deals x mean game length)")
