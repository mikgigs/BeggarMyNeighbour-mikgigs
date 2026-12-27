"""Layouts for the follow-up: balancing piece with one or two courts moved, placed first in the hand or after --J.

The other cards use the block layouts of the hits so far. Output order: piece first, then --J + piece.
Small hand stays X-.
"""

PIECE = "".join("X" if c != "-" else "-" for c in "--------K---------Q-Q-K---Q-KAQJ-")
SHORT = "--X"


def moved(p):
    out = set()
    courts = [i for i, c in enumerate(p) if c == "X"]
    blanks = [i for i, c in enumerate(p) if c == "-"]
    for i in courts:
        for j in blanks:
            x = list(p)
            x[i], x[j] = "-", "X"
            out.add("".join(x))
    return out


def layouts_of(path):
    return [l.split()[1] for l in open(path) if l.strip()]


hits = layouts_of("gpu_bmn/piece52_hits.infinite.txt")
firsts = sorted({"".join("X" if c != "-" else "-" for c in h[:17]) for h in hits})
one = moved(PIECE)
pieces = set(one)
for p in one:
    pieces |= moved(p)
pieces.discard(PIECE)
pieces = sorted(pieces)
out = []
for f in firsts:
    for p in pieces:
        out.append(p + f)
for f in firsts:
    if f.endswith(SHORT):
        for p in pieces:
            out.append(SHORT + p + f[:-3])
assert all(len(d) == 50 and d.count("X") == 15 for d in out)
seen = list(dict.fromkeys(out))
with open("gpu_bmn/layouts52_piece4.txt", "w", newline="\n") as o:
    for d in seen:
        o.write(d + "/X-\n")
print("first blocks", len(firsts), "pieces", len(pieces), "layouts", len(seen), "positions", len(seen) * 63063000)
