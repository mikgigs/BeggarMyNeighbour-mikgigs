"""Openings of the cycles at other sizes for the wide search at 46: each hand up to its Nth court, none of them a Jack."""
import collections, glob, math, sys
n = int(sys.argv[1])
fronts = collections.defaultdict(set)
for path in ["gaps42", "gaps44", "gaps48", "gaps50", "focus8", "gaps46"]:
    for l in open(f"gpu_bmn/plan/{path}.infinite.txt"):
        if "/" not in l:
            continue
        h = l.split()[0].split("/")[0]
        c, i = 0, 0
        while c < n and i < len(h) and h[i] != "J":
            c += h[i] != "-"
            i += 1
        if c == n:
            fronts[h[:i]].add(path)
for f, s in sorted(fronts.items(), key=lambda x: (-len(x[1]), x[0])):
    rest, courts = 44 - len(f), 15 - n
    print(f, len(f), "layouts", math.comb(rest, courts), sorted(s))
