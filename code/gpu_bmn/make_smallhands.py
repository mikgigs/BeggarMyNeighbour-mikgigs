"""Layouts for 52-card positions whose small hand is not court + blank, built around the known hit layouts.

Every known loop passes through a 2-card hand X-. This looks for loops that may not, using small hands of 2, 3 and 4
cards. The long hand keeps the blank structure of a known hit, with blanks and courts removed or added to fit.
Writes gpu_bmn/layouts_small_{50,49,48}_list.txt.
"""
import itertools
import sys

sys.path.insert(0, "gpu_bmn")

SMALL = {50: ["-X", "XX"], 49: ["X--", "-X-", "--X", "XX-", "X-X", "-XX"], 48: ["--X-", "X-X-", "-XX-", "X---", "-X--", "---X"]}
FILES = ["gpu_bmn/layouts52_base_hits.infinite.txt", "gpu_bmn/piece52_hits.infinite.txt", "gpu_bmn/piece52c_hits.infinite.txt", "gpu_bmn/piece52d_hits.infinite.txt"]


def shape(s):
    return "".join("X" if c != "-" else "-" for c in s)


bases = set()
for f in FILES:
    for line in open(f):
        if line.strip():
            d = shape(line.split()[1].split("/")[0])
            if len(d) == 50 and d.count("X") == 15:
                bases.add(d)
bases = sorted(bases)


def run_starts(d):
    return [i for i, c in enumerate(d) if c == "-" and (i == 0 or d[i - 1] != "-")]


def less_blanks(d, n):
    if n == 0:
        return {d}
    out = set()
    for i in run_starts(d):
        out |= less_blanks(d[:i] + d[i + 1:], n - 1)
    return out


def more_blanks(d, n):
    if n == 0:
        return {d}
    out = set()
    for i in range(len(d) + 1):
        if i == 0 or d[i - 1] != "-":
            out |= more_blanks(d[:i] + "-" + d[i:], n - 1)
    return out


def less_courts(d, n):
    if n == 0:
        return {d}
    out = set()
    for i, c in enumerate(d):
        if c == "X":
            out |= less_courts(d[:i] + d[i + 1:], n - 1)
    return out


total = 0
for split, hands in SMALL.items():
    seen = {}
    for sm in hands:
        m, c = len(sm), sm.count("X")
        blanks = m - c - 1
        for b in bases:
            for x in less_courts(b, c - 1):
                adj = less_blanks(x, blanks) if blanks >= 0 else more_blanks(x, -blanks)
                for d in adj:
                    assert len(d) == split and d.count("X") == 16 - c
                    seen[d + "/" + sm] = 1
    with open(f"gpu_bmn/layouts_small_{split}_list.txt", "w", newline="\n") as o:
        for k in seen:
            o.write(k + "\n")
    print(split, "layouts", len(seen), "positions", len(seen) * 63063000)
    total += len(seen)
print("bases", len(bases), "total layouts", total, "positions", total * 63063000)
