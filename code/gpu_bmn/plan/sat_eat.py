"""Complete SAT map of one (deck, T, N) by eating regions (CP-SAT via sat_runner), resumable.

The space of canonical cycle starts is cut by h0 (leader's start hand) and L0 (cards the leader plays per period).
One worker per h0, one thread each. A worker asks about a whole interval of L0 at once:
  INFEASIBLE -> the interval is eaten (proved empty), never asked again;
  cycle      -> recorded (replayed, all its canonical start positions blocked), the interval is asked again;
  UNKNOWN    -> the interval is halved; a single L0 that stays UNKNOWN is split by the courts of each rank in the
                leader's start hand (sub-pieces), and a sub-piece that stays UNKNOWN is retried with a doubled limit.
Every result is appended to MAP (one line per region), so a restart skips everything already eaten.
Usage (project root):
  python -u gpu_bmn/plan/sat_eat.py --from X/Y --map FILE [--par 15] [--limit 10]
"""
import argparse, itertools, json, os, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
import process_skeleton as ps
import cpsat_text
from sat_cycle import build2, period, DEFAULT_RUNNER, SYM, PEN

LOCK = threading.Lock()


def canonical_starts(st):
    """Start positions (leader hand, other hand) of a cycle at the trick ends with the smallest leader hand."""
    res = []
    for a, b, p in st:
        lead, oth = (a, b) if p == 0 else (b, a)
        res.append((len(lead), lead, oth))
    m = min(r[0] for r in res)
    return sorted({(l, o) for k, l, o in res if k == m})


class Eater:
    def __init__(self, deck, mapfile, limit, opts=()):
        self.n, self.courts, self.T, self.N = period(*deck.split("/"))
        self.map = mapfile; self.limit = limit; self.opts = tuple(opts)
        self.done = set(); self.cycles = {}
        if os.path.exists(mapfile):
            for l in open(mapfile):
                r = json.loads(l)
                self.done.add(r["region"])
                if r.get("cycle"):
                    self.cycles[r["cycle"]] = r
        self.blocks = {}
        for k, r in self.cycles.items():
            for a, c in r["starts"]:
                self.blocks.setdefault(len(a), []).append((a, c))

    def log(self, rec):
        with LOCK:
            with open(self.map, "a") as f:
                f.write(json.dumps(rec) + "\n")
            print(json.dumps(rec), flush=True)

    def solve(self, region, lim):
        fix = dict(region)
        fix["block"] = self.blocks.get(fix["h0"], [])
        M, h, H = build2(self.n, self.courts, self.T, self.N, opts=self.opts, fix=fix)
        tag = "eat_" + "_".join(f"{k}{v}" for k, v in region)
        path = f"gpu_bmn/plan/sat/{tag}.pb.txt"
        t0 = time.time()
        status, sol = M.solve(path, lim, 1)
        for ext in ("", ".resp.txt"):
            try:
                os.remove(path + ext)
            except OSError:
                pass
        if "UNKNOWN" in status or "NO_RESPONSE" in status:
            status = "UNKNOWN"
        pos = None
        if sol:
            pos = ("".join(SYM[sol[z]] for z in H[0][:sol[h[0]]]), "".join(SYM[sol[z]] for z in H[1][:sol[h[1]]]))
        return status, pos, time.time() - t0

    def key(self, region):
        return ",".join(f"{k}:{v}" for k, v in region)

    def work(self, region, lim):
        """Process one region completely (recursively)."""
        k = self.key(region)
        if k in self.done:
            return
        status, pos, sec = self.solve(region, lim)
        if status == "INFEASIBLE":
            self.done.add(k)
            self.log({"region": k, "status": "EMPTY", "sec": round(sec, 1), "limit": lim})
            return
        if pos:
            st = ps.loop_of((pos[0], pos[1], 0))
            if not st:
                self.log({"region": k, "status": "BAD_SOLUTION", "pos": "/".join(pos)})
                return
            ck = "/".join(min(ps.norm(q) for q in st))
            starts = canonical_starts(st)
            rec = {"region": k, "status": "CYCLE", "sec": round(sec, 1), "cycle": ck, "tricks": len(st),
                   "starts": starts, "pos": "/".join(pos)}
            with LOCK:
                for a, c in starts:
                    self.blocks.setdefault(len(a), []).append((a, c))
                self.cycles[ck] = rec
            self.log({"region": k, "status": "CYCLE", "sec": round(sec, 1), "cycle": ck, "tricks": len(st),
                      "starts": starts, "pos": "/".join(pos)})
            self.work(region, lim)            # same region again, with this cycle blocked
            return
        d = dict(region)
        lo, hi = d.get("L0lo"), d.get("L0hi")
        if lo is not None and hi > lo:        # halve the L0 interval
            mid = (lo + hi) // 2
            base = [(a, b) for a, b in region if a not in ("L0lo", "L0hi")]
            for a, b in ((lo, mid), (mid + 1, hi)):
                self.work(tuple(base + ([("L0", a)] if a == b else [("L0lo", a), ("L0hi", b)])), lim)
            return
        if lo is not None and hi == lo:
            region = tuple([(a, b) for a, b in region if a not in ("L0lo", "L0hi")] + [("L0", lo)])
            return self.work(region, lim)
        if "cJ" not in d:                     # single piece: split by the courts in the leader's hand
            h0 = d["h0"]
            caps = [self.courts.count(r) for r in "JQKA"]       # cards of each rank in the deck (4 in the standard deck)
            if "freecomp" in self.opts:
                caps = [h0] * 4
            for c in itertools.product(*[range(min(cp, h0) + 1) for cp in caps]):
                if 1 <= sum(c) <= h0:
                    self.work(tuple(list(region) + [("c" + r, v) for r, v in zip("JQKA", c)]), lim)
            self.done.add(k)
            self.log({"region": k, "status": "SPLIT_DONE"})
            return
        self.log({"region": k, "status": "UNKNOWN", "sec": round(sec, 1), "limit": lim})
        self.work(region, lim * 2)            # a sub-piece: retry with a doubled limit

    def band(self, h0):
        t0 = time.time()
        self.work((("h0", h0), ("L0lo", self.T), ("L0hi", self.N - self.T)), self.limit)
        print(f"band h0={h0} complete in {time.time() - t0:.0f} s", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="deck"); ap.add_argument("--map")
    ap.add_argument("--par", type=int, default=15); ap.add_argument("--limit", type=int, default=10)
    ap.add_argument("--opt", default="", help="model options, e.g. freecomp (any court mix)")
    a = ap.parse_args()
    cpsat_text.RUNNER = os.environ.get("SAT_RUNNER", DEFAULT_RUNNER)
    E = Eater(a.deck, a.map, a.limit, [o for o in a.opt.split(",") if o])
    print(f"n={E.n} {E.courts} T={E.T} N={E.N}: bands h0=1..{E.n // 2}, L0 {E.T}..{E.N - E.T}, "
          f"{len(E.done)} regions already done, {len(E.cycles)} cycles known", flush=True)
    t0 = time.time()
    with ThreadPoolExecutor(a.par) as ex:
        list(ex.map(E.band, range(1, E.n // 2 + 1)))
    print(f"MAP COMPLETE in {time.time() - t0:.0f} s: {len(E.cycles)} cycles", flush=True)
    for k, r in E.cycles.items():
        print(f"  cycle {k} tricks {r['tricks']} starts {r['starts']}", flush=True)


if __name__ == "__main__":
    main()
