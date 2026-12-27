"""Progress of a sat_eat.py map: share of the (h0, L0) space already processed, cycles found.

Usage: python gpu_bmn/plan/sat_eat_progress.py MAP T N HMAX [CARDS_PER_RANK]
A point (h0, L0) is done when an EMPTY region covers it or its hand-content split is complete; a point being split
counts by the share of its sub-pieces already eaten.
"""
import itertools, json, sys
mp, T, N, H = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
pts = {(h, L) for h in range(1, H + 1) for L in range(T, N - T + 1)}
done, sub, cyc, unk = set(), {}, {}, 0
for l in open(mp):
    r = json.loads(l)
    d = dict(x.split(":") for x in r["region"].split(","))
    h = int(d["h0"])
    if r["status"] in ("EMPTY", "SPLIT_DONE") and "cJ" not in d:
        lo, hi = (int(d["L0"]), int(d["L0"])) if "L0" in d else (int(d["L0lo"]), int(d["L0hi"]))
        done |= {(h, L) for L in range(lo, hi + 1)}
    elif r["status"] == "EMPTY":
        sub[(h, int(d["L0"]))] = sub.get((h, int(d["L0"])), 0) + 1
    elif r["status"] == "CYCLE":
        cyc[r["cycle"]] = r
    elif r["status"] == "UNKNOWN":
        unk += 1
CAP = int(sys.argv[5]) if len(sys.argv) > 5 else 3      # cards of each rank in the deck
nsub = lambda h: sum(1 for c in itertools.product(range(min(CAP, h) + 1), repeat=4) if 1 <= sum(c) <= h)
part = sum(min(v, nsub(p[0])) / nsub(p[0]) for p, v in sub.items() if p not in done)
pct = 100 * (len(done & pts) + part) / len(pts)
print(f"processed {pct:.1f}% of {len(pts)} points ({len(done & pts)} complete, {len([p for p in sub if p not in done])} being split); "
      f"cycles {len(cyc)}; sub-piece timeouts {unk}")
for k, r in cyc.items():
    print(f"  cycle {k} ({r['tricks']} tricks) found in {r['region']}")
