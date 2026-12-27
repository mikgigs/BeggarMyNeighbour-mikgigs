"""SAT search for infinite EQUAL deals with bounded transient + period (bounded model checking with a lasso).
Unknown: an equal deal (n/2 cards each, left hand leads) of a pack with c copies of each rank in RANKS.
Constraint: play S tricks exactly by the rules of cycles.trick (card by card, hands are queues, the pile goes to the
bottom of the winner's hand, no hand may run out), and some position repeats: state_a == state_b with
a <= AMAX (transient bound) and a < b <= S.
UNSAT = proof that no infinite equal deal has transient <= AMAX and transient + period <= S (every smallest hand).
SAT = a deal, replayed with cycles.cycle_of to confirm.
Usage: .venv_sat/bin/python sat_bmn.py N C RANKS S AMAX [MAXTRICK]"""
import sys, time
from pysat.formula import IDPool
from pysat.card import CardEnc, EncType
from pysat.solvers import Cadical153

N, Cc, RANKS, S, AMAX = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
M = int(sys.argv[6]) if len(sys.argv) > 6 else N          # max cards in one trick (N is always enough)
PEN = {1: 1, 2: 2, 3: 3, 4: 4}; RV = {"J": 1, "Q": 2, "K": 3, "A": 4}
V = [0] + sorted(RV[r] for r in RANKS)                    # values present
pool = IDPool(); cls = []
def var(*k): return pool.id(k)
def add(*c): cls.append(list(c))
def eo(lits):
    cls.append(list(lits))
    if len(lits) > 1: cls.extend(CardEnc.atmost(lits, 1, vpool=pool, encoding=EncType.seqcounter).clauses)
def eq_if(cond, a, b):        # cond (list of literals, all true) -> (a <-> b)
    neg = [-x for x in cond]; add(*neg, -a, b); add(*neg, a, -b)
def imp(cond, lit):           # cond -> lit
    add(*[-x for x in cond], lit)

X = lambda s, p, k, v: var("X", s, p, k, v)               # hand p of state s, position k holds value v (blank if k >= len)
LEN = lambda s, l: var("L", s, l)                          # player 0 holds l cards (player 1: N - l), 1 <= l <= N-1
LGE = lambda s, l: var("LGE", s, l)                        # player 0 holds >= l cards
LD = lambda s: var("LD", s)                                # player 1 leads trick s
def lenlit(s, p, l):          # literal "player p holds l cards" or None if impossible
    l0 = l if p == 0 else N - l
    return LEN(s, l0) if 1 <= l0 <= N - 1 else None
def lenge(s, p, t):           # literal "player p holds >= t cards"; True/False as None-handling
    if p == 0:
        if t <= 1: return True
        if t >= N: return False
        return LGE(s, t)
    # player 1 holds >= t  <=>  player 0 holds <= N - t  <=>  not (player 0 holds >= N - t + 1)
    u = N - t + 1
    if u <= 1: return False
    if u >= N: return True
    return -LGE(s, u)

def state(s):
    eo([LEN(s, l) for l in range(1, N)])
    for t in range(2, N):     # order encoding LGE(t) <-> OR_{l >= t} LEN(l)
        add(-LGE(s, t), *[LEN(s, l) for l in range(t, N)])
        for l in range(t, N): add(-LEN(s, l), LGE(s, t))
        if t + 1 < N: add(-LGE(s, t + 1), LGE(s, t))
    for p in (0, 1):
        for k in range(N):
            eo([X(s, p, k, v) for v in V])
            for l in range(1, N):     # positions beyond the length are blank
                L_ = lenlit(s, p, l)
                if L_ and k >= l: imp([L_], X(s, p, k, 0))

for s in range(S + 1): state(s)
# state 0: equal deal, player 0 leads, exactly C of each rank
add(LEN(0, N // 2)); add(-LD(0))
for r in V[1:]:
    lits = [X(0, p, k, r) for p in (0, 1) for k in range(N // 2)]
    cls.extend(CardEnc.equals(lits, Cc, vpool=pool, encoding=EncType.seqcounter).clauses)

for s in range(S):            # trick s: state s -> state s+1
    I = lambda m, a: var("I", s, m, a); J = lambda m, b: var("J", s, m, b)
    MV = lambda m: var("MV", s, m); PY = lambda m: var("PY", s, m); DN = lambda m: var("DN", s, m)
    OW = lambda m, o: var("OW", s, m, o); CD = lambda m, v: var("CD", s, m, v)
    for m in range(M + 1):
        eo([I(m, a) for a in range(N + 1)]); eo([J(m, b) for b in range(N + 1)]); eo([OW(m, o) for o in range(5)])
    for m in range(M): eo([CD(m, v) for v in V])
    add(I(0, 0)); add(J(0, 0)); add(OW(0, 1)); add(-PY(0)); add(-DN(0))
    eq_if([], MV(0), LD(s))
    for m in range(M):
        d, mv = DN(m), MV(m)
        # finished: copy
        for a in range(N + 1): eq_if([d], I(m, a), I(m + 1, a)); eq_if([d], J(m, a), J(m + 1, a))
        for o in range(5): eq_if([d], OW(m, o), OW(m + 1, o))
        eq_if([d], MV(m), MV(m + 1)); eq_if([d], PY(m), PY(m + 1)); imp([d], DN(m + 1))
        # active: read the card, the mover must have it
        for k in range(N):
            for p, P_ in ((0, I), (1, J)):
                cond = [-d, (-mv if p == 0 else mv), P_(m, k)]
                for v in V: eq_if(cond, CD(m, v), X(s, p, k, v))
                g = lenge(s, p, k + 1)
                if g is False: add(*[-x for x in cond])
                elif g is not True: imp(cond, g)
                imp(cond, P_(m + 1, k + 1))
            imp([-d, -mv, I(m, k)], I(m + 1, k + 1)) if False else None
        for a in range(N + 1):      # the other pointer stays
            eq_if([-d, -mv], J(m, a), J(m + 1, a)); eq_if([-d, mv], I(m, a), I(m + 1, a))
        for p_ in (I, J): imp([-d, p_(m, N)], -p_(m, N)) if False else None
        add(d, -(I(m, N)), mv)      # cannot read past the end
        add(d, -(J(m, N)), -mv)
        blank = CD(m, 0)
        for v in V[1:]:             # court: owed = pen, pay, other player moves
            c = [-d, CD(m, v)]
            imp(c, OW(m + 1, PEN[v])); imp(c, PY(m + 1)); imp(c, -DN(m + 1))
            add(d, -CD(m, v), mv, MV(m + 1)); add(d, -CD(m, v), -mv, -MV(m + 1))
        # blank while paying: owed - 1, same mover, done when owed reaches 0
        for o in range(1, 5):
            c = [-d, blank, PY(m), OW(m, o)]
            imp(c, OW(m + 1, o - 1)); imp(c, PY(m + 1))
            if o == 1: imp(c, DN(m + 1))
            else: imp(c, -DN(m + 1))
        c = [-d, blank, PY(m)]; eq_if(c, MV(m), MV(m + 1))
        add(d, -blank, -PY(m), -OW(m, 0))     # owed is never 0 while active
        # blank free lead: other player moves, owed stays 1, no pay
        c = [-d, blank, -PY(m)]
        imp(c, OW(m + 1, 1)); imp(c, -PY(m + 1)); imp(c, -DN(m + 1))
        add(d, -blank, PY(m), mv, MV(m + 1)); add(d, -blank, PY(m), -mv, -MV(m + 1))
    add(DN(M))                     # trick finished within M cards
    # winner = the player who did not pay last; leads next trick
    eq_if([], LD(s + 1), -MV(M))   # LD(s+1) true <-> player 1 won <-> payer (MV) was player 0
    # consumed counts, pile length, remaining lengths
    PL = lambda q: var("PL", s, q); PLG = lambda q: var("PLG", s, q)
    eo([PL(q) for q in range(N + 1)])
    for a in range(N + 1):
        for b in range(N + 1 - a): imp([I(M, a), J(M, b)], PL(a + b))
        for b in range(N + 1 - a, N + 1): add(-I(M, a), -J(M, b))
    for q in range(1, N + 1):
        add(-PLG(q), *[PL(t) for t in range(q, N + 1)])
        for t in range(q, N + 1): add(-PL(t), PLG(q))
    REM = lambda p, r: var("REM", s, p, r); RGE = lambda p, r: var("RGE", s, p, r)
    for p, P_ in ((0, I), (1, J)):
        eo([REM(p, r) for r in range(N + 1)])
        for l in range(1, N):
            L_ = lenlit(s, p, l)
            if not L_: continue
            for c_ in range(0, l + 1): imp([L_, P_(M, c_)], REM(p, l - c_))
            for c_ in range(l + 1, N + 1): add(-L_, -P_(M, c_))
        for r in range(1, N + 1):
            add(-RGE(p, r), *[REM(p, t) for t in range(r, N + 1)])
            for t in range(r, N + 1): add(-REM(p, t), RGE(p, r))
        win = LD(s + 1) if p == 1 else -LD(s + 1)
        imp([-win], RGE(p, 1))      # the loser keeps at least one card
        # shifted hand Y[k] = X[k + consumed]
        Y = lambda k, v: var("Y", s, p, k, v)
        for k in range(N):
            eo([Y(k, v) for v in V])
            for c_ in range(N + 1):
                if k + c_ < N:
                    for v in V: eq_if([P_(M, c_)], Y(k, v), X(s, p, k + c_, v))
                else: imp([P_(M, c_)], Y(k, 0))
        Z = lambda q, v: var("Z", s, q, v)          # pile position q (blank past the pile)
        for k in range(N):
            for v in V: eq_if([RGE(p, k + 1)], X(s + 1, p, k, v), Y(k, v))
            imp([-RGE(p, k + 1), -win], X(s + 1, p, k, 0))
            for r in range(0, k + 1):
                for v in V: eq_if([REM(p, r), win], X(s + 1, p, k, v), Z(k - r, v))
        # new length of player 0
        if p == 0:
            for r in range(N + 1):
                for q in range(N + 1):
                    if 1 <= r + q <= N - 1: imp([REM(0, r), PL(q), -LD(s + 1)], LEN(s + 1, r + q))
                    else: add(-REM(0, r), -PL(q), LD(s + 1))
                if 1 <= r <= N - 1: imp([REM(0, r), LD(s + 1)], LEN(s + 1, r))
                else: add(-REM(0, r), -LD(s + 1))
    for q in range(N):
        eo([var("Z", s, q, v) for v in V])
        if q < M:
            for v in V: eq_if([PLG(q + 1)], var("Z", s, q, v), CD(q, v))
        imp([-PLG(q + 1)], var("Z", s, q, 0))

# lasso: some state a <= AMAX repeats at b > a
eqs = []
for a in range(0, min(AMAX, S - 1) + 1):
    for b in range(a + 1, S + 1):
        e = var("EQ", a, b); eqs.append(e)
        for l in range(1, N): eq_if([e], LEN(a, l), LEN(b, l))
        eq_if([e], LD(a), LD(b))
        for p in (0, 1):
            for k in range(N):
                for v in V: eq_if([e], X(a, p, k, v), X(b, p, k, v))
add(*eqs)

t0 = time.time()
print(f"N={N} c={Cc} ranks={RANKS} S={S} AMAX={AMAX} M={M}: {pool.top} variables, {len(cls)} clauses", flush=True)
with Cadical153(bootstrap_with=cls) as sol:
    res = sol.solve(); el = time.time() - t0
    if not res:
        print(f"UNSAT in {el:.1f} s: no infinite equal deal with transient <= {AMAX} and transient + period <= {S}")
    else:
        mdl = set(x for x in sol.get_model() if x > 0)
        hand = lambda p: "".join("-JQKA"[next(v for v in V if X(0, p, k, v) in mdl)] for k in range(N // 2))
        deal = hand(0) + "/" + hand(1)
        sys.path.insert(0, "."); from cycles import cycle_of
        c = cycle_of(deal, 100000)
        print(f"SAT in {el:.1f} s: deal {deal} -> replay: {'INFINITE, cycle of %d tricks' % len(c) if c else 'FINITE (encoding bug!)'}")
