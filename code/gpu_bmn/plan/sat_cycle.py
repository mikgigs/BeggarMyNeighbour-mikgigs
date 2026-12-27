"""Cycle search by constraint solving (OR-Tools CP-SAT through sat_runner.exe): is there a cycle of exactly T tricks
and N played cards per period?

No assumption on the hands (no junction, no block word, no smallest hand). The unknown is the symbol sequence of the
N cards played in one period. Facts used:
  - the play is a finite automaton over the symbols (player to move, battle flag, penalty still to pay);
  - a hand is a queue and piles are appended in play order, so the cards that player p wins in a period, in time
    order, are the cards p plays, in order, shifted by p's hand size h_p at the period start (cyclically, mod L_p,
    the number of cards p plays per period = the number p wins);
  - a card can only be played after the trick that won it has ended, and both hands are non-empty at every trick end;
  - the start position (hand p = the first h_p cards p plays) has exactly the deck's cards.
Limit of the encoding: h_p <= 2 L_p (mod L_p with at most two wraps); it is a constraint, so a cycle outside it is
not found, never mis-reported. Every solution is replayed with process_skeleton.loop_of.
The model is written as a CpModelProto text file and solved by OR-Tools' sat_runner.exe (env SAT_RUNNER or the
default path below); no ortools Python package is needed.
Usage (project root):
  python -u gpu_bmn/plan/sat_cycle.py N_CARDS COURTS T PLAYS [SECONDS] [WORKERS]
  python -u gpu_bmn/plan/sat_cycle.py --from X/Y [SECONDS] [WORKERS] [--log] [--v2] [--params=k:v,k:v] [--tag=NAME] [--opt=multiset,skel,freecomp] [--fix=h0:A,L0:B,cJ:j,cQ:q,cK:k,cA:a] [--chunk=SECONDS  resumable: saved after each chunk, restart continues]  (opt/fix need --v2)   control: T and PLAYS from a known cycle
  SECONDS 0 = no time limit; --log streams the solver's progress to the model path + .log
"""
import os, sys, time
from collections import deque
sys.path.insert(0, os.path.abspath("gpu_bmn"))
sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
import process_skeleton as ps
import cpsat_text

DEFAULT_RUNNER = "ortools/bin/sat_runner.exe"  # path to the OR-Tools sat_runner binary
SYM = "-JQKA"
PEN = {"-": 0, "J": 1, "Q": 2, "K": 3, "A": 4}


def build(n, courts, T, N, mover=0):
    M = cpsat_text.Model()
    neg = M.neg
    s = [M.int(0, 4) for _ in range(N)]
    o = [M.bool() for _ in range(N + 1)]        # player to play (1 = player 1)
    b = [M.bool() for _ in range(N + 1)]        # in a battle
    r = [M.int(0, 4) for _ in range(N + 1)]     # penalty still to pay
    e = [M.bool() for _ in range(N)]            # the trick ends with card t
    wt = [M.bool() for _ in range(N)]           # winner of card t's trick
    M.eq([(o[0], 1)], mover); M.eq([(b[0], 1)], 0); M.eq([(r[0], 1)], 0)
    M.eq([(o[N], 1), (o[0], -1)], 0); M.eq([(b[N], 1)], 0); M.eq([(r[N], 1)], 0)
    M.eq([(e[N - 1], 1)], 1); M.eq([(x, 1) for x in e], T)
    for t in range(N + 1):
        M.linear([(r[t], 1)], 1, 4, enf=[b[t]]); M.eq([(r[t], 1)], 0, enf=[neg(b[t])])
    for t in range(N):
        blank = M.reify_eq(s[t], 0); r1 = M.reify_eq(r[t], 1)
        M.bool_and([b[t], blank, r1], enf=[e[t]]); M.bool_or([neg(b[t]), neg(blank), neg(r1)], enf=[neg(e[t])])
        cont = M.bool()
        M.bool_and([b[t], blank, neg(e[t])], enf=[cont]); M.bool_or([neg(b[t]), neg(blank), e[t]], enf=[neg(cont)])
        nb = [neg(blank)]
        M.eq([(o[t + 1], 1), (o[t], 1)], 1, enf=nb); M.eq([(b[t + 1], 1)], 1, enf=nb)
        M.eq([(r[t + 1], 1), (s[t], -1)], 0, enf=nb)
        M.eq([(o[t + 1], 1), (o[t], -1)], 0, enf=[cont]); M.eq([(b[t + 1], 1)], 1, enf=[cont])
        M.eq([(r[t + 1], 1), (r[t], -1)], -1, enf=[cont])
        M.eq([(o[t + 1], 1), (o[t], 1)], 1, enf=[blank, neg(cont)]); M.eq([(b[t + 1], 1)], 0, enf=[blank, neg(cont)])
        M.eq([(wt[t], 1), (o[t], 1)], 1, enf=[e[t]])
        if t < N - 1:
            M.eq([(wt[t], 1), (wt[t + 1], -1)], 0, enf=[neg(e[t])])
    h = [M.int(1, n - 1), M.int(1, n - 1)]
    M.eq([(h[0], 1), (h[1], 1)], n)
    counts = [n - len(courts)] + [courts.count(c) for c in "JQKA"]
    comp = [[] for _ in range(5)]
    hands = []

    def mod_into(k, terms, const, L, enf):
        """k = (sum terms + const) mod L, given 0 <= value < 3L, when enf holds."""
        q = [M.bool() for _ in range(3)]
        M.eq([(x, 1) for x in q], 1)
        for j in range(3):
            M.eq([(k, 1)] + [(v, -c) for v, c in terms] + [(L, j)], const, enf=[q[j]] + enf)
        M.linear([(k, 1), (L, -1)], -10**6, -1, enf=enf)

    for p in (0, 1):
        def lit_terms(v):                     # literal "p plays/wins" as (terms, const): p=1 -> v, p=0 -> 1-v
            return ([(v, 1)], 0) if p else ([(v, -1)], 1)
        play = [o[t] if p else neg(o[t]) for t in range(N)]
        win = [wt[t] if p else neg(wt[t]) for t in range(N)]
        cq = [M.int(0, N) for _ in range(N + 1)]
        cw = [M.int(0, N) for _ in range(N + 1)]
        CW = [M.int(0, N) for _ in range(N + 1)]
        M.eq([(cq[0], 1)], 0); M.eq([(cw[0], 1)], 0); M.eq([(CW[0], 1)], 0)
        PS = [M.int(0, 4) for _ in range(N + 1)]     # p's k-th play (slot N: dummy)
        WS = [M.int(0, 4) for _ in range(N + 1)]     # p's k-th won card (slot N: dummy)
        for t in range(N):
            tp, cp = lit_terms(o[t]); tw, cwc = lit_terms(wt[t])
            M.eq([(cq[t + 1], 1), (cq[t], -1)] + [(v, -c) for v, c in tp], cp)
            M.eq([(cw[t + 1], 1), (cw[t], -1)] + [(v, -c) for v, c in tw], cwc)
            M.eq([(CW[t + 1], 1), (cw[t + 1], -1)], 0, enf=[e[t]])
            M.eq([(CW[t + 1], 1), (CW[t], -1)], 0, enf=[neg(e[t])])
            M.linear([(h[p], 1), (CW[t], 1), (cq[t], -1)], 1, 10**6, enf=[play[t]])
            M.linear([(h[p], 1), (CW[t + 1], 1), (cq[t + 1], -1)], 1, 10**6, enf=[e[t]])
            for flag, cnt, arr in ((play[t], cq[t], PS), (win[t], cw[t], WS)):
                ix = M.int(0, N); x = M.int(0, 4)
                M.eq([(ix, 1), (cnt, -1)], 0, enf=[flag]); M.eq([(ix, 1)], N, enf=[neg(flag)])
                M.element(ix, arr, x); M.eq([(x, 1), (s[t], -1)], 0, enf=[flag])
        L = cq[N]
        M.eq([(cw[N], 1), (cq[N], -1)], 0); M.linear([(L, 1)], 1, N)
        M.linear([(h[p], 1), (L, -2)], -10**6, 0)
        for i in range(N):                               # won card i is played at (h + i) mod L
            act = M.bool()
            M.linear([(L, 1)], i + 1, N, enf=[act]); M.linear([(L, 1)], 0, i, enf=[neg(act)])
            k = M.int(0, N); ix = M.int(0, N); y = M.int(0, 4)
            mod_into(k, [(h[p], 1)], i, L, [act])
            M.eq([(ix, 1), (k, -1)], 0, enf=[act]); M.eq([(ix, 1)], N, enf=[neg(act)])
            M.element(ix, PS, y); M.eq([(y, 1), (WS[i], -1)], 0, enf=[act])
        hp = []
        for j in range(n):                               # start hand: the first h cards p plays
            act = M.bool()
            M.linear([(h[p], 1)], j + 1, n, enf=[act]); M.linear([(h[p], 1)], 0, j, enf=[neg(act)])
            k = M.int(0, N); z = M.int(0, 4)
            mod_into(k, [], j, L, [act])
            M.element(k, PS, z)
            hp.append(z)
            for v in range(5):
                ev = M.reify_eq(z, v); bv = M.bool()
                M.bool_and([ev, act], enf=[bv]); M.bool_or([neg(ev), neg(act)], enf=[neg(bv)])
                comp[v].append(bv)
        hands.append(hp)
    for v in range(5):
        M.eq([(x, 1) for x in comp[v]], counts[v])
    return M, h, hands


def build2(n, courts, T, N, mover=0, opts=(), fix=None):
    """Version 2: play rules as one table constraint over (state, card, next state, trick end), states
    player*5 + penalty still due (0 = no battle); symmetry breaking (the period starts at a trick end where the
    leader's hand is smallest); pile-tail lemma on both start hands."""
    M = cpsat_text.Model()
    neg = M.neg
    s = [M.int(0, 4) for _ in range(N)]
    st = [M.int(0, 9) for _ in range(N + 1)]
    o = [M.bool() for _ in range(N + 1)]
    e = [M.bool() for _ in range(N)]
    wt = [M.bool() for _ in range(N)]
    rows = []
    for a in range(10):
        pl, r = divmod(a, 5)
        for c in range(5):
            if c:
                rows.append((a, c, (1 - pl) * 5 + c, 0))
            elif r == 1:
                rows.append((a, c, (1 - pl) * 5, 1))
            elif r > 1:
                rows.append((a, c, pl * 5 + r - 1, 0))
            else:
                rows.append((a, c, (1 - pl) * 5, 0))
    for t in range(N + 1):
        M.linear([(st[t], 1), (o[t], -5)], 0, 4)
    for t in range(N):
        M.table([st[t], s[t], st[t + 1], e[t]], rows)
        M.eq([(wt[t], 1), (o[t], 1)], 1, enf=[e[t]])
        if t < N - 1:
            M.eq([(wt[t], 1), (wt[t + 1], -1)], 0, enf=[neg(e[t])])
    M.eq([(st[0], 1)], 5 * mover); M.eq([(st[N], 1), (st[0], -1)], 0)
    M.eq([(e[N - 1], 1)], 1); M.eq([(x, 1) for x in e], T)
    h = [M.int(1, n - 1), M.int(1, n - 1)]
    M.eq([(h[0], 1), (h[1], 1)], n)
    counts = [n - len(courts)] + [courts.count(c) for c in "JQKA"]
    comp = [[] for _ in range(5)]
    compP = [[[] for _ in range(5)] for _ in range(2)]
    hands, CQ, CWs, WIN, LS, PLAY = [], [], [], [], [], []

    def mod_into(k, terms, const, L, enf):
        q = [M.bool() for _ in range(3)]
        M.eq([(x, 1) for x in q], 1)
        for j in range(3):
            M.eq([(k, 1)] + [(v, -c) for v, c in terms] + [(L, j)], const, enf=[q[j]] + enf)
        M.linear([(k, 1), (L, -1)], -10**6, -1, enf=enf)

    for p in (0, 1):
        def lit_terms(v):
            return ([(v, 1)], 0) if p else ([(v, -1)], 1)
        play = [o[t] if p else neg(o[t]) for t in range(N)]
        win = [wt[t] if p else neg(wt[t]) for t in range(N)]
        cq = [M.int(0, N) for _ in range(N + 1)]
        cw = [M.int(0, N) for _ in range(N + 1)]
        CW = [M.int(0, N) for _ in range(N + 1)]
        M.eq([(cq[0], 1)], 0); M.eq([(cw[0], 1)], 0); M.eq([(CW[0], 1)], 0)
        PS = [M.int(0, 4) for _ in range(N + 1)]
        WS = [M.int(0, 4) for _ in range(N + 1)]
        for t in range(N):
            tp, cp = lit_terms(o[t]); tw, cwc = lit_terms(wt[t])
            M.eq([(cq[t + 1], 1), (cq[t], -1)] + [(v, -c) for v, c in tp], cp)
            M.eq([(cw[t + 1], 1), (cw[t], -1)] + [(v, -c) for v, c in tw], cwc)
            M.eq([(CW[t + 1], 1), (cw[t + 1], -1)], 0, enf=[e[t]])
            M.eq([(CW[t + 1], 1), (CW[t], -1)], 0, enf=[neg(e[t])])
            M.linear([(h[p], 1), (CW[t], 1), (cq[t], -1)], 1, 10**6, enf=[play[t]])
            M.linear([(h[p], 1), (CW[t + 1], 1), (cq[t + 1], -1)], 1, 10**6, enf=[e[t]])
            for flag, cnt, arr in ((play[t], cq[t], PS), (win[t], cw[t], WS)):
                ix = M.int(0, N); x = M.int(0, 4)
                M.eq([(ix, 1), (cnt, -1)], 0, enf=[flag]); M.eq([(ix, 1)], N, enf=[neg(flag)])
                M.element(ix, arr, x); M.eq([(x, 1), (s[t], -1)], 0, enf=[flag])
        L = cq[N]
        M.eq([(cw[N], 1), (cq[N], -1)], 0); M.linear([(L, 1)], 1, N)
        M.linear([(h[p], 1), (L, -2)], -10**6, 0)
        for i in range(N):
            act = M.bool()
            M.linear([(L, 1)], i + 1, N, enf=[act]); M.linear([(L, 1)], 0, i, enf=[neg(act)])
            k = M.int(0, N); ix = M.int(0, N); y = M.int(0, 4)
            mod_into(k, [(h[p], 1)], i, L, [act])
            M.eq([(ix, 1), (k, -1)], 0, enf=[act]); M.eq([(ix, 1)], N, enf=[neg(act)])
            M.element(ix, PS, y); M.eq([(y, 1), (WS[i], -1)], 0, enf=[act])
        hp = []
        for j in range(n):
            act = M.bool()
            M.linear([(h[p], 1)], j + 1, n, enf=[act]); M.linear([(h[p], 1)], 0, j, enf=[neg(act)])
            k = M.int(0, N); z = M.int(0, 4)
            mod_into(k, [], j, L, [act])
            M.element(k, PS, z)
            hp.append(z)
            for v in range(5):
                ev = M.reify_eq(z, v); bv = M.bool()
                M.bool_and([ev, act], enf=[bv]); M.bool_or([neg(ev), neg(act)], enf=[neg(bv)])
                comp[v].append(bv); compP[p][v].append(bv)
        # pile-tail lemma: the hand ends with a court X and exactly PEN(X) blanks, or is <= 4 blanks
        for j in range(n):
            last = M.bool()
            M.eq([(h[p], 1)], j + 1, enf=[last]); M.ne([(h[p], 1)], j + 1, enf=[neg(last)], lo=1, hi=n)
            opts = []
            for d in range(1, 5):
                if j - d >= 0:
                    od = M.bool(); opts.append(od)
                    for k in range(d):
                        M.eq([(hp[j - k], 1)], 0, enf=[od])
                    M.eq([(hp[j - d], 1)], d, enf=[od])
            if j <= 3:
                ob = M.bool(); opts.append(ob)
                for k in range(j + 1):
                    M.eq([(hp[k], 1)], 0, enf=[ob])
            if opts:
                M.bool_or(opts, enf=[last])
            else:
                M.bool_or([neg(last)])
        hands.append(hp); CQ.append(cq); CWs.append(CW); WIN.append(win); LS.append(L); PLAY.append(play)
    if "freecomp" in opts:    # level-A abstraction: any court mix (at least one court), deck size n fixed
        M.linear([(x, 1) for v in range(1, 5) for x in comp[v]], 1, n)
    else:
        for v in range(5):
            M.eq([(x, 1) for x in comp[v]], counts[v])
    # symmetry: the leader's hand at the start is not larger than the leader's hand at any trick end
    for t in range(N):
        for q in (0, 1):
            M.linear([(h[0], 1), (h[q], -1), (CWs[q][t + 1], -1), (CQ[q][t + 1], 1)], -10**6, 0, enf=[e[t], WIN[q][t]])
    if "multiset" in opts:   # per player and rank: as many cards played as won in a period
        sv = [[M.reify_eq(s[t], v) for v in range(5)] for t in range(N)]
        for p in (0, 1):
            for v in range(5):
                pl, wn = [], []
                for t in range(N):
                    a = M.bool(); M.bool_and([PLAY[p][t], sv[t][v]], enf=[a]); M.bool_or([neg(PLAY[p][t]), neg(sv[t][v])], enf=[neg(a)])
                    w = M.bool(); M.bool_and([WIN[p][t], sv[t][v]], enf=[w]); M.bool_or([neg(WIN[p][t]), neg(sv[t][v])], enf=[neg(w)])
                    pl.append(a); wn.append(w)
                M.eq([(x, 1) for x in pl] + [(x, -1) for x in wn], 0)
    if "skel" in opts:       # decide the skeleton first: trick ends, then winners, in time order
        M.strategy(e)
        M.strategy(wt)
    if fix:                  # decomposition: fixed start hand and cards played per period for player 0
        if "h0" in fix:
            M.eq([(h[0], 1)], fix["h0"])
        if "L0" in fix:
            M.eq([(LS[0], 1)], fix["L0"])
        if "L0lo" in fix or "L0hi" in fix:     # region: an interval of L0
            M.linear([(LS[0], 1)], fix.get("L0lo", 0), fix.get("L0hi", N))
        for a, c in fix.get("block", []):      # forbid start positions already found (hands a / c)
            lits = []
            for hp, hand in ((hands[0], a), (hands[1], c)):
                for j, ch in enumerate(hand):
                    l = M.bool(); M.ne([(hp[j], 1)], SYM.index(ch), enf=[l], lo=0, hi=4); lits.append(l)
            if len(a) == fix.get("h0", len(a)):
                M.bool_or(lits)
        for r, c in zip("JQKA", range(1, 5)):   # finer split: courts of each rank in the leader's start hand
            if "c" + r in fix:
                M.eq([(x, 1) for x in compP[0][c]], fix["c" + r])
    return M, h, hands


def period(x, y):
    st = ps.loop_of((x, y, 0))
    tot = 0
    for a, c, p in st:
        hs = (deque(a), deque(c)); battle, tp = False, 1
        while tp > 0:
            ch = hs[p].popleft(); tot += 1
            if ch == "-":
                if battle:
                    tp -= 1
                else:
                    p ^= 1
            else:
                battle, tp = True, PEN[ch]; p ^= 1
    a, c, _ = st[0]
    return len(a + c), "".join(sorted(ch for ch in a + c if ch != "-")), len(st), tot


def main():
    if sys.argv[1] == "--from":
        n, courts, T, N = period(*sys.argv[2].split("/"))
        rest = sys.argv[3:]
    else:
        n, courts, T, N = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
        rest = sys.argv[5:]
    log = "--log" in rest
    v2 = "--v2" in rest
    extra = next((a.split("=", 1)[1] for a in rest if a.startswith("--params=")), "")
    tag = next((a.split("=", 1)[1] for a in rest if a.startswith("--tag=")), "")
    opts = next((a.split("=", 1)[1].split(",") for a in rest if a.startswith("--opt=")), [])
    fixs = next((a.split("=", 1)[1] for a in rest if a.startswith("--fix=")), "")
    fix = {k: int(v) for k, v in (x.split(":") for x in fixs.split(",") if x)} if fixs else None
    chunk = next((int(a.split("=", 1)[1]) for a in rest if a.startswith("--chunk=")), 0)
    rest = [a for a in rest if not a.startswith("--chunk=")]
    rest = [a for a in rest if a not in ("--log", "--v2") and not a.startswith(("--params=", "--tag=", "--opt=", "--fix="))]
    secs = float(rest[0]) if rest else 600              # 0 = no time limit
    workers = int(rest[1]) if len(rest) > 1 else 12
    cpsat_text.RUNNER = os.environ.get("SAT_RUNNER", DEFAULT_RUNNER)
    t0 = time.time()
    M, h, H = build2(n, courts, T, N, opts=opts, fix=fix) if v2 else build(n, courts, T, N)
    os.makedirs("gpu_bmn/plan/sat", exist_ok=True)
    path = f"gpu_bmn/plan/sat/c{n}_{courts}_T{T}_N{N}{'_v2' if v2 else ''}{'_' + tag if tag else ''}.pb.txt"
    print(f"{'v2 ' if v2 else ''}n={n} {courts} T={T} N={N}: {len(M.vars)} variables, {len(M.cons)} constraints, built in "
          f"{time.time() - t0:.1f} s; solving ({workers} workers, {'no' if secs <= 0 else f'{secs:.0f} s'} limit{', log ' + path + '.log' if log else ''}{', params ' + extra if extra else ''})", flush=True)
    status, sol = M.solve_chunked(path, chunk, workers, secs, extra) if chunk else M.solve(path, secs, workers, log, extra)
    print(f"status {status} in {time.time() - t0:.0f} s", flush=True)
    if sol:
        h0, h1 = sol[h[0]], sol[h[1]]
        a = "".join(SYM[sol[z]] for z in H[0][:h0])
        c = "".join(SYM[sol[z]] for z in H[1][:h1])
        cyc = ps.loop_of((a, c, 0))
        print(f"position {a}/{c}, replay: {'cycle of ' + str(len(cyc)) + ' tricks' if cyc else 'NOT a cycle'}", flush=True)
        if cyc:
            print("cycle key " + "/".join(min(ps.norm(q) for q in cyc)), flush=True)


if __name__ == "__main__":
    main()
