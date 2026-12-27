"""Which packs (c copies of each rank in S) and even sizes have no known infinite equal deal yet.
Sources: results_subsets.tsv (complete GPU searches), hunt_sample.tsv (random sampling), master file (full pack).
Usage: python3 gap_table.py -> GAPS.md"""
import itertools, collections
comp = {}; samp = collections.defaultdict(int); has = set()
for l in open("results_subsets.tsv"):
    f = l.rstrip("\n").split("\t")
    if f[0] == "c": continue
    k = (int(f[0]), f[1], int(f[2])); comp[k] = int(f[4])
    if int(f[4]) > 0: has.add(k)
for l in open("hunt_sample.tsv"):
    f = l.rstrip("\n").split("\t")
    if f[0] == "pass" or int(f[3]) % 2: continue
    k = (int(f[1]), f[2], int(f[3])); samp[k] += int(f[4]) if f[4].isdigit() else 0
    if int(f[6]) > 0: has.add(k)
import glob, re as _re
for f in glob.glob("extend/DEALS_*.txt"):   # deals found by extend_maps.py (growth vectors)
    m = _re.match(r"extend/DEALS_(\d)_(\w+)_(\d+)\.txt", f)
    if m and open(f).read().strip(): has.add((int(m.group(1)), m.group(2), int(m.group(3))))
for l in open("../ALL_INFINITE_DECKS_MASTER.txt"):
    f = l.split()
    if f and f[0] in "1234": has.add((int(f[0]), "JQKA", int(f[1])))
out = ["# Packs and sizes without a known infinite equal deal (2026-11-07)", "",
       "Legend: **none** = complete search, proven no infinite deal; `?` = sampled (number of deals) without a hit, open;",
       "`untried` = never searched. Full pack JQKA: presence from ALL_INFINITE_DECKS_MASTER.txt only (completeness not tracked here).", "",
       "| c | ranks | sizes with infinite deals | proven none | open (sampled, no hit) | untried |", "|---|---|---|---|---|---|"]
for c in (1, 2, 3, 4):
    for r in (1, 2, 3, 4):
        for S in itertools.combinations("JQKA", r):
            S = "".join(S); lo = c * r + (c * r) % 2
            yes, none, op, un = [], [], [], []
            for n in range(max(lo, 2), 53, 2):
                k = (c, S, n)
                if k in has: yes.append(n)
                elif k in comp: none.append(n)
                elif samp[k]: op.append(f"{n} ({samp[k]:.0e})")
                else: un.append(n)
            fmt = lambda v: ", ".join(map(str, v)) if v else "-"
            def rng(v):
                if not v: return "-"
                s, out_ = v[0], []; p = s
                for x in v[1:] + [None]:
                    if x != p + 2:
                        out_.append(f"{s}" if s == p else f"{s}-{p}"); s = x
                    p = x if x else p
                return ", ".join(out_)
            out.append(f"| {c} | {S} | {rng(yes)} | {rng(none)} | {fmt(op)} | {rng(un)} |")
open("GAPS.md", "w").write("\n".join(out) + "\n")
print("\n".join(out))
