"""Words as equations (2026-11-09). A known cycle is replayed with its blank runs as unknowns. Every step of its play gives a
linear inequality or equation on the runs (which run ends first, whether a penalty is paid in full), and closing the cycle gives
linear equations. Every integer solution is a cycle with the same play, at any pack size, so one cycle yields a family, found by
solving and not by searching. Solutions are replayed with the normal engine.
Usage, from the project root: trace_equations.py OUT [MAX_DECKS_PER_SIZE]   (sizes above 52 are never produced)"""
import collections, ctypes, hashlib, os, pickle, random, sys, time
from fractions import Fraction
from math import gcd
import numpy as np
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from cycle_surgery import key

PEN = {"J": 1, "Q": 2, "K": 3, "A": 4}
MAX_POINTS, MAX_SIZE = 400, 52
MAX_SECONDS, MAX_MB = 3, 8000   # per cycle; the whole program stops itself above the memory limit
timed = 0


class PMC(ctypes.Structure):
    _fields_ = [("cb", ctypes.c_ulong), ("faults", ctypes.c_ulong)] + [(f, ctypes.c_size_t) for f in
               ("peak", "rss", "a", "b", "c", "d", "e", "f")]


def rss_mb():
    """this process's memory in MB (Windows)"""
    h = ctypes.windll.kernel32.GetCurrentProcess; h.restype = ctypes.c_void_p
    g = ctypes.windll.psapi.GetProcessMemoryInfo; g.argtypes = [ctypes.c_void_p, ctypes.POINTER(PMC), ctypes.c_ulong]
    m = PMC(); m.cb = ctypes.sizeof(PMC); g(h(), ctypes.byref(m), m.cb)
    return m.rss / 1e6


class E:
    """linear expression: constant + sum of coefficient * variable"""
    __slots__ = ("c", "v")
    def __init__(self, c=0, v=None): self.c, self.v = c, v or {}
    def __add__(self, o):
        v = dict(self.v)
        for k, x in o.v.items():
            v[k] = v.get(k, 0) + x
            if not v[k]: del v[k]
        return E(self.c + o.c, v)
    def __sub__(self, o): return self + E(-o.c, {k: -x for k, x in o.v.items()})
    def val(self, x): return self.c + sum(a * x[k] for k, a in self.v.items())

def const(c): return E(c)


def segments(hand, nv):
    """hand as [run, court, run, ..., run] with one variable per run"""
    out, r, x = [], 0, []
    for c in hand:
        if c == "-": r += 1
        else:
            out += [E(0, {nv + len(x): 1}), c]; x.append(r); r = 0
    out.append(E(0, {nv + len(x): 1})); x.append(r)
    return out, x


def linearize(state, L):
    """(values, inequalities expr >= 0, equalities expr == 0, courts of both hands) for the cycle of L tricks from state"""
    a, b, m = state
    A, xa = segments(a, 0); B, xb = segments(b, len(xa)); x = xa + xb
    start = ([s for s in A], [s for s in B])
    h = [list(A), list(B)]
    ineq, eq = [], []
    def need(e):
        ineq.append(e)
    for _ in range(L):
        pile = [const(0)]; cur, oth = m, 1 - m
        u, v = h[cur][0], h[oth][0]
        if u.val(x) <= v.val(x):
            need(v - u); blanks = u + u
            h[oth][0] = v - u; h[cur].pop(0)
            court = h[cur].pop(0); pile[-1] = pile[-1] + blanks; pile += [court, const(0)]; P = cur
        else:
            need(u - v - const(1)); blanks = v + v + const(1)
            h[cur][0] = u - v - const(1); h[oth].pop(0)
            court = h[oth].pop(0); pile[-1] = pile[-1] + blanks; pile += [court, const(0)]; P = oth
        owed = PEN[court]
        while True:
            Q = 1 - P; t = h[Q][0]
            if t.val(x) >= owed:
                need(t - const(owed)); h[Q][0] = t - const(owed); pile[-1] = pile[-1] + const(owed); break
            need(const(owed - 1) - t); pile[-1] = pile[-1] + t; h[Q].pop(0)
            court = h[Q].pop(0); pile += [court, const(0)]; P = Q; owed = PEN[court]
        h[P][-1] = h[P][-1] + pile[0]; h[P] += pile[1:]; m = P
    for side in (0, 1):
        for s, f in zip(start[side], h[side]):
            if isinstance(s, E): eq.append(f - s)
    return x, ineq, eq, "".join(s for s in A if isinstance(s, str)), "".join(s for s in B if isinstance(s, str)), len(xa)


def nullspace(eq, n):
    """integer basis of the homogeneous solutions of the equations"""
    rows = []
    for e in eq:
        r = [Fraction(0)] * n
        for k, a in e.v.items(): r[k] = Fraction(a)
        if any(r): rows.append(r)
    piv, row = [], 0
    for col in range(n):
        p = next((i for i in range(row, len(rows)) if rows[i][col]), None)
        if p is None: continue
        rows[row], rows[p] = rows[p], rows[row]
        d = rows[row][col]; rows[row] = [z / d for z in rows[row]]
        for i in range(len(rows)):
            if i != row and rows[i][col]:
                f = rows[i][col]; rows[i] = [y - f * w for y, w in zip(rows[i], rows[row])]
        piv.append(col); row += 1
    basis = []
    for f in (c for c in range(n) if c not in piv):
        v = [Fraction(0)] * n; v[f] = Fraction(1)
        for i, c in enumerate(piv): v[c] = -rows[i][f]
        lcd = 1
        for z in v: lcd = lcd * z.denominator // gcd(lcd, z.denominator)
        v = [int(z * lcd) for z in v]; g = 0
        for z in v: g = gcd(g, abs(z))
        basis.append([z // g for z in v])
    return basis


def reduce_basis(basis):
    """pairwise size reduction: replaces the long vectors of the nullspace basis by short integer combinations"""
    b = [list(v) for v in basis]
    for _ in range(40):
        changed = False
        b.sort(key=lambda v: sum(z * z for z in v))
        for i in range(len(b)):
            for j in range(len(b)):
                if i == j: continue
                nj = sum(z * z for z in b[j])
                if not nj: continue
                dot = sum(x * y for x, y in zip(b[i], b[j]))
                mu = (2 * dot + nj) // (2 * nj)
                if mu:
                    old = sum(z * z for z in b[i])
                    w = [x - mu * y for x, y in zip(b[i], b[j])]
                    if sum(z * z for z in w) < old:
                        b[i] = w; changed = True
        if not changed: break
    return [v for v in b if any(v)]


def family(x0, ineq, eq, courts):
    """integer solutions reachable from x0 by basis steps, inequalities kept, at most MAX_POINTS"""
    n = len(x0); basis = nullspace(eq, n)
    if not basis: return [tuple(x0)], 0
    M = np.zeros((len(ineq), n), dtype=object); c = np.zeros(len(ineq), dtype=object)   # coefficients double along the trace
    for i, e in enumerate(ineq):
        c[i] = e.c
        for k, a in e.v.items(): M[i, k] = a
    basis = [b for b in reduce_basis(basis) if max(abs(z) for z in b) <= MAX_SIZE]   # a longer step leaves the box at once
    if not basis: return [tuple(x0)], 0
    steps = [np.array(b, dtype=np.int64) for b in basis]; steps += [-s for s in steps]
    start = np.array(x0, dtype=np.int64); seen = {tuple(x0)}; todo = [start]; out = [tuple(x0)]
    global timed
    t0 = time.time()
    while todo and len(out) < MAX_POINTS:
        if time.time() - t0 > MAX_SECONDS:
            timed += 1; break
        p = todo.pop()
        for s in steps:
            q = p + s; t = tuple(q.tolist())
            if t in seen or q.min() < 0 or q.sum() + courts > MAX_SIZE: continue
            seen.add(t)
            if (M @ q.astype(object) + c).min() >= 0:
                out.append(t); todo.append(q)
                if len(out) >= MAX_POINTS: break
    return out, len(basis)


def build(ca, cb, x, na):
    def hand(cs, r): return "".join("-" * y + z for y, z in zip(r, cs)) + "-" * r[-1]
    return hand(ca, x[:na]), hand(cb, x[na:])


def fp(obj):
    """stable fingerprint (Python's hash of strings changes from run to run)"""
    return int.from_bytes(hashlib.md5(repr(obj).encode()).digest()[:8], "big")


def save(ckpt, state):
    with open(ckpt + ".tmp", "wb") as f:
        pickle.dump(state, f)
    os.replace(ckpt + ".tmp", ckpt)


def main():
    out_path = sys.argv[1]; MAXD = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
    ckpt = sys.argv[3] if len(sys.argv) > 3 else out_path + ".ckpt"
    random.seed(1); bk = collections.defaultdict(list); seen = collections.Counter()
    for l in open("ALL_INFINITE_DECKS_MASTER.txt", errors="replace"):
        p = l.split()
        if len(p) < 4 or p[0] not in ("3", "4"): continue
        k = (int(p[0]), int(p[1])); seen[k] += 1; b = bk[k]
        if len(b) < MAXD: b.append(p[3])
        else:
            j = random.randrange(seen[k])
            if j < MAXD: b[j] = p[3]
    src = {}
    for k, ds in bk.items():
        for d in ds:
            x, y = d.split("/"); st = ps.loop_of((x, y, 0))
            if st: src.setdefault((k, key(st)), st)
    known = collections.defaultdict(set)
    for (k, kk) in src: known[k].add(fp(kk))
    complete_listing = {k for k in bk if seen[k] <= MAXD}
    print("source cycles", len(src), "sizes fully listed", sorted(complete_listing), flush=True)
    st8 = {"done": set(), "found": collections.defaultdict(set), "dims": collections.Counter(), "fam": collections.Counter(), "bad": 0, "pts": 0}
    new = collections.defaultdict(set)
    if os.path.exists(ckpt):
        with open(ckpt, "rb") as f: st8 = pickle.load(f)
        print("resuming: skipping", len(st8["done"]), "cycles already done", flush=True)
    if os.path.exists(ckpt) and os.path.exists(out_path):
        for l in open(out_path):
            w = l.split()
            if len(w) == 7: new[int(w[0]), int(w[1])].add(int(w[6]))
    newfile = open(out_path, "a" if os.path.exists(ckpt) else "w")
    done_set, found, dims, fam = st8["done"], st8["found"], st8["dims"], st8["fam"]
    t0 = time.time(); last = 0; last_save = time.time(); stopped = False
    for i, ((k, kk), st) in enumerate(src.items()):
        cid = fp((k, kk))
        if cid in done_set: continue
        c, n0 = k
        try:
            x, ineq, eq, ca, cb, na = linearize(st[0], len(st))
            ok = not (any(e.val(x) != 0 for e in eq) or any(e.val(x) < 0 for e in ineq))
        except (IndexError, KeyError):
            ok = False
        if not ok:
            st8["bad"] += 1
        else:
            sol, d = family(x, ineq, eq, len(ca) + len(cb)); dims[d] += 1; sizes = set()
            for t in sol:
                n = sum(t) + len(ca) + len(cb)
                if n % 2 or n > MAX_SIZE: continue
                st8["pts"] += 1
                a, b = build(ca, cb, list(t), na)
                s2 = ps.loop_of((a, b, st[0][2]))
                if not s2 or len(s2) != len(st):
                    st8["bad"] += 1; continue
                q = fp(key(s2)); kk2 = (c, n); found[kk2].add(q); sizes.add(n)
                if q not in known[kk2] and q not in new[kk2]:
                    new[kk2].add(q)
                    newfile.write(f"{c} {n} {len(s2)} {max(min(len(u), len(v)) for u, v, _ in s2)} {s2[0][0]}/{s2[0][1]} {s2[0][2]} {q}\n"); newfile.flush()
            fam[len(sizes)] += 1
        done_set.add(cid)
        now = time.time()
        if now - last >= 20:
            last = now; mem = rss_mb()
            print(time.strftime("%H:%M:%S"), f"cycles done {len(done_set)} of {len(src)}, {now - t0:.0f} s this run, solutions {st8['pts']}, bad {st8['bad']}, new {sum(map(len, new.values()))}, cut at the time limit {timed}, memory {mem:.0f} MB", flush=True)
            if mem > MAX_MB:
                print("STOPPED: memory limit reached; progress saved, restart to continue", flush=True); stopped = True; break
        if now - last_save >= 60:
            save(ckpt, st8); last_save = now
    save(ckpt, st8); newfile.close()
    print("failures", st8["bad"], "solutions played", st8["pts"], "free dimensions", sorted(dims.items())[:10], "sizes per family", sorted(fam.items())[:10])
    for k in sorted(found):
        print(k, "cycles from equations", len(found[k]), "known in the sample", len(known[k]), "not in the sample", len(new[k]),
              "(sample is the full list)" if k in complete_listing else "(sample only)")
    print("STOPPED" if stopped else "FINISHED", "new cycles", sum(map(len, new.values())), flush=True)


if __name__ == "__main__":
    main()
