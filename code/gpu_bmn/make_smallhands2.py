"""Wider small-hand layouts: same small hands as make_smallhands.py, with long hands from the balancing-piece layouts.

A random sample, leaving out layouts already in the first lists. Writes gpu_bmn/layouts_smallx_{50,49,48}_list.txt.
"""
import random

SMALL = {50: ["-X", "XX"], 49: ["X--", "-X-", "--X", "XX-", "X-X", "-XX"], 48: ["--X-", "X-X-", "-XX-", "X---", "-X--", "---X"]}
PER_SPLIT = 30000
random.seed(20261103)
bases = []
for f in ("gpu_bmn/layouts52_piece.txt", "gpu_bmn/layouts52_piece2.txt", "gpu_bmn/layouts52_piece3.txt"):
    for line in open(f):
        d = line.split()[-1].split("/")[0]
        if len(d) == 50 and d.count("X") == 15:
            bases.append(d)
bases = sorted(set(bases))
print("bases", len(bases))


def starts(d):
    return [i for i, c in enumerate(d) if c == "-" and (i == 0 or d[i - 1] != "-")]


def fit(base, sm):
    d = base
    for _ in range(sm.count("X") - 1):
        i = random.choice([i for i, c in enumerate(d) if c == "X"])
        d = d[:i] + d[i + 1:]
    n = len(sm) - sm.count("X") - 1
    for _ in range(max(n, 0)):
        i = random.choice(starts(d))
        d = d[:i] + d[i + 1:]
    for _ in range(max(-n, 0)):
        i = random.choice([0] + [k + 1 for k, c in enumerate(d) if c == "X"])
        d = d[:i] + "-" + d[i:]
    return d


for split, hands in SMALL.items():
    old = {l.strip() for l in open(f"gpu_bmn/layouts_small_{split}_list.txt")}
    seen = set()
    while len(seen) < PER_SPLIT:
        sm = random.choice(hands)
        d = fit(random.choice(bases), sm)
        assert len(d) == split and d.count("X") == 16 - sm.count("X")
        k = d + "/" + sm
        if k not in old:
            seen.add(k)
    with open(f"gpu_bmn/layouts_smallx_{split}_list.txt", "w", newline="\n") as o:
        for k in sorted(seen):
            o.write(k + "\n")
    print(split, len(seen))
