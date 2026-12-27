"""Validate sat_bmn.py against brute force: for small packs, enumerate every equal deal, find whether an infinite deal
with transient <= AMAX and transient + period <= S exists, and compare with the SAT answer.
Usage: .venv_sat/bin/python sat_validate.py"""
import itertools, subprocess, sys
from cycles import trick
def info(deal):
    a, b = deal.split("/"); st = (a, b, 0); seen = {}; t = 0
    while st and st not in seen:
        seen[st] = t; t += 1
        if t > 5000: return None
        st = trick(*st)
    if st is None: return None
    return seen[st], t - seen[st]       # transient, period
def deals(n, c, ranks):
    cards = "".join(r * c for r in ranks) + "-" * (n - c * len(ranks))
    for p in set(itertools.permutations(cards)):
        s = "".join(p); yield s[:n // 2] + "/" + s[n // 2:]
cases = [(6, 2, "J"), (8, 2, "J"), (10, 2, "J"), (10, 1, "JQ"), (12, 1, "JQ"), (10, 2, "Q"), (12, 2, "J"), (12, 1, "JK")]
for n, c, ranks in cases:
    tp = [x for x in (info(d) for d in deals(n, c, ranks)) if x]
    for S, A in ((4, 1), (6, 2), (8, 3), (12, 4)):
        brute = any(t <= A and t + p <= S for t, p in tp)
        out = subprocess.run([".venv_sat/bin/python", "sat_bmn.py", str(n), str(c), ranks, str(S), str(A)], capture_output=True, text=True).stdout
        sat = "SAT" in out.split("\n")[1][:4] if len(out.split("\n")) > 1 else None
        ok = "INFINITE" in out if sat else True
        print(f"n={n} c={c} {ranks:3} S={S:2} A={A}: brute force {'exists' if brute else 'none':6} | SAT says {'SAT' if sat else 'UNSAT'}"
              f"{'' if ok else ' (replay FINITE!)'} -> {'AGREE' if brute == sat and ok else 'DISAGREE'}  (infinite deals: {len(tp)})", flush=True)
