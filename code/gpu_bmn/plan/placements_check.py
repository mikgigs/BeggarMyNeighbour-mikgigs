"""All court-rank placements of solver hits (2026-11-17, after the 39 debug): the block solver reports one rank placement
per court skeleton, so the other placements of each hit can be cycles too. For every hit position: every arrangement of
its non-Jack courts on the same places (Jacks and blanks fixed), each played to its loop; distinct cycles compared with
the bank; new ones banked (source placements_<TAG>_20261117), grown/shrunk by one blank to the even neighbours and
rewound completely. One process.
Usage (project root): python -u gpu_bmn/plan/placements_check.py PACK SIZE TAG HITFILE [HITFILE ...]"""
import itertools, json, sys
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from cycle_bank import add
pack, z, tag, files = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4:]
def key(st): return min("/".join(ps.norm(s)) for s in st)
bank = set()
for f in ("gpu_bmn/plan/cycle_bank.jsonl", "gpu_bmn/plan/cycle_bank_inbox.jsonl"):
    for l in open(f):
        if f'"{pack}"' in l:
            j = l.find('"key": "'); bank.add(l[j + 8:l.index('"', j + 8)])
hits = set()
for f in files:
    for l in open(f):
        if "/" in l: hits.add(l.split()[0])
found = set()
for w in hits:
    s = w.replace("/", ""); cut = w.index("/"); slots = [i for i, c in enumerate(s) if c in "QKA"]
    for p in set(itertools.permutations([s[i] for i in slots])):
        t = list(s)
        for i, c in zip(slots, p): t[i] = c
        t = "".join(t); st = ps.loop_of((t[:cut], t[cut:], 0))
        if st: found.add(key(st))
new = found - bank
for k in new: add(pack, k, f"placements_{tag}_20261117")
by = {}
for k in new:
    a, b = k.split("/")
    for side in (0, 1):
        h = (a, b)[side]
        for hh in {h[:i] + "-" + h[i:] for i in range(len(h) + 1)} | {h[:i] + h[i + 1:] for i in range(len(h)) if h[i] == "-"}:
            p = (hh, b, 0) if side == 0 else (a, hh, 0); st = ps.loop_of(p)
            if st:
                kk = key(st); n = len(kk) - 1
                if n % 2 == 0 and kk not in by.get(n, {}):
                    by.setdefault(n, {})[kk] = st
deals = {}
for n, cs in by.items():
    for kk, st in cs.items():
        if kk not in bank: add(pack, kk, f"placements_{tag}_grow_20261117")
        d, _ = ps.rewind(st, n // 2, 1e9)
        deals.setdefault(n, set()).update(x for x in d if ps.loop_of((x[:n // 2], x[n // 2:], 0)))
print(f"{tag}: {len(hits)} hit positions -> {len(found)} cycles at {z}, {len(found & bank)} in bank, {len(new)} NEW; "
      + "; ".join(f"even {n}: {len(cs)} cycles, {len(deals.get(n, ()))} infinite deals" for n, cs in sorted(by.items())), flush=True)
for n, ds in deals.items():
    if ds:
        open(f"gpu_bmn/plan/placements_{tag}_deals_{n}.txt", "w").write("".join(f"{x[:n // 2]}/{x[n // 2:]}\n" for x in sorted(ds)))
