"""Run many SAT pieces (sat_cycle.py --v2 --fix=...) in parallel, one thread each, with resume.

Each piece is a set of fixed values (h0, L0, and optionally the courts of each rank in the leader's start hand).
Results go to OUT, one line per piece: the piece, status (OPTIMAL = cycle found, INFEASIBLE = proved empty,
UNKNOWN = time limit), seconds, and the cycle key if found. Pieces already in OUT are skipped (pause/resume:
stop the script any time, start it again with the same arguments).
Usage (project root):
  python -u gpu_bmn/plan/sat_pieces.py --from X/Y --pieces FILE --out FILE [--par 6] [--limit 300]
  FILE of pieces: one per line, e.g.  h0:10,L0:31,cJ:1,cQ:0,cK:2,cA:1
Split helper: python -u gpu_bmn/plan/sat_pieces.py --split h0:10,L0:31 --n 30 > pieces.txt
  writes every court content of the leader's start hand (0-3 of each rank, at least one court, at most h0 cards).
"""
import argparse, itertools, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))


def split(base, n):
    h0 = int(dict(x.split(":") for x in base.split(","))["h0"])
    for c in itertools.product(range(4), repeat=4):
        if 1 <= sum(c) <= h0:
            yield base + "," + ",".join(f"c{r}:{v}" for r, v in zip("JQKA", c))


def run(deck, piece, limit):
    tag = "p_" + re.sub(r"[^0-9a-zA-Z]+", "_", piece)
    t0 = time.time()
    p = subprocess.run([sys.executable, "-u", os.path.join(HERE, "sat_cycle.py"), "--from", deck, str(limit), "1",
                        "--v2", f"--fix={piece}", f"--tag={tag}"], capture_output=True, text=True)
    out = p.stdout + p.stderr
    m = re.search(r"status:\s*(\w+)", out) or re.search(r"status (\w+) in", out)
    st = m.group(1) if m else "ERROR"
    if "status NO_RESPONSE" in out and "status: UNKNOWN" in out:
        st = "UNKNOWN"
    k = re.search(r"cycle key (\S+)", out)
    rep = "NOT a cycle" if "NOT a cycle" in out else ""
    for f in os.listdir(os.path.join(HERE, "sat")):          # model files of pieces are not kept
        if tag in f:
            try:
                os.remove(os.path.join(HERE, "sat", f))
            except OSError:
                pass
    return piece, st, time.time() - t0, (k.group(1) if k else "") + (" " + rep if rep else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--from", dest="deck"); ap.add_argument("--pieces"); ap.add_argument("--out")
    ap.add_argument("--par", type=int, default=6); ap.add_argument("--limit", type=int, default=300)
    ap.add_argument("--limits", help="rising limits, e.g. 5,30,180: each round runs the pieces still UNKNOWN")
    ap.add_argument("--stop-first", action="store_true", help="stop at the first cycle found")
    ap.add_argument("--split"); ap.add_argument("--n", type=int)
    a = ap.parse_args()
    if a.split:
        for p in split(a.split, a.n):
            print(p)
        return
    pieces = [l.strip() for l in open(a.pieces) if l.strip()]
    limits = [int(x) for x in a.limits.split(",")] if a.limits else [a.limit]
    t0 = time.time(); cnt = {}
    for rnd, lim in enumerate(limits, 1):
        # a piece is open if never run, or only UNKNOWN so far at limits below this round's
        decided, lims = set(), {}
        if os.path.exists(a.out):
            for l in open(a.out):
                w = l.split()
                if len(w) < 2:
                    continue
                if w[1] != "UNKNOWN":
                    decided.add(w[0])
                lim_w = next((int(x[6:]) for x in w if x.startswith("limit=")), 10**9)
                lims[w[0]] = max(lims.get(w[0], 0), lim_w)
        todo = [p for p in pieces if p not in decided and lims.get(p, 0) < lim]
        print(f"round {rnd}: limit {lim} s, {len(todo)} open pieces of {len(pieces)}, {a.par} at a time", flush=True)
        found = False
        with ThreadPoolExecutor(a.par) as ex, open(a.out, "a") as fo:
            futs = {ex.submit(run, a.deck, p, lim): p for p in todo}
            for i, f in enumerate(as_completed(futs), 1):
                piece, st, sec, key = f.result()
                fo.write(f"{piece} {st} {sec:.0f} limit={lim} {key}\n"); fo.flush()
                cnt[st] = cnt.get(st, 0) + 1
                if st not in ("INFEASIBLE", "UNKNOWN") or i % 50 == 0 or i == len(todo):
                    print(f"[round {rnd} {i}/{len(todo)} {time.time() - t0:.0f} s] {piece} {st} {sec:.0f} s {key}  totals {cnt}", flush=True)
                if st in ("OPTIMAL", "FEASIBLE") and a.stop_first:
                    found = True
                    print(f"FIRST CYCLE after {time.time() - t0:.0f} s: {piece} {key}", flush=True)
                    for g in futs:
                        g.cancel()
                    os.system("taskkill /F /IM sat_runner.exe >nul 2>&1")   # the running pieces of this hunt
                    break
        if found:
            break
    print(f"done in {time.time() - t0:.0f} s, totals {cnt}", flush=True)


if __name__ == "__main__":
    main()
