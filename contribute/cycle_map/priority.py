"""Maintainer tool: writes priority/<deck>.tsv, the pieces to search first, from the known cycles.
stdin: lines whose last word is a cycle in its start form (output of code/linux/census_lazy/cutaudit.c).
  holds      the piece holds known cycles
  points     the same place holds cycles in a deck one or two cards away
  around     the same place with a smallest hand one card longer or shorter (from the two groups above)
The files only grow: rows already there keep their number, new pieces are added at the end."""
import sys, os
from collections import Counter, defaultdict
from decks import *
cyc = defaultdict(Counter)                                   # deck -> place -> cycles
for line in sys.stdin:
    w = line.split()
    if not w or '/' not in w[-1]: continue
    n = len(w[-1]) - 1
    if min(DECKS) - 2 <= n <= max(DECKS) + 2: cyc[n][locate(w[-1])[2]] += 1
os.makedirs(os.path.join(HERE, 'priority'), exist_ok=True)
for n in DECKS:
    fn = os.path.join(HERE, 'priority', '%d.tsv' % n); rows, seen = [], set()
    if os.path.exists(fn):
        for l in list(open(fn))[1:]: r = l.rstrip('\n').split('\t'); rows.append(r[1:]); seen.add((r[1], int(r[2])))
    old = len(rows); known = {piece_at(n, p): c for p, c in cyc[n].items()}
    for r in rows: r[3] = str(known.get((r[0], int(r[1])), 0))
    def add(places, why, order):
        for p in sorted(places, key=order):
            c = piece_at(n, p)
            if c and c not in seen: seen.add(c); rows.append([c[0], str(c[1]), why, str(known.get(c, 0))])
    near = Counter()
    for d in (-2, -1, 1, 2): near.update(cyc[n + d])
    add(cyc[n], 'holds', lambda p: (-cyc[n][p], p)); add(near, 'points', lambda p: (-near[p], p))
    ring = {p[:2] + (p[2] + d,) + p[3:] for p in list(cyc[n]) + list(near) for d in (-1, 1)}
    add(ring, 'around', lambda p: p)
    with open(fn, 'w') as f:
        f.write('row\tclass\tpiece\twhy\tknown_cycles\n'); f.writelines('%d\t%s\n' % (i, '\t'.join(r)) for i, r in enumerate(rows))
    print(n, 'rows', len(rows), 'new', len(rows) - old, dict(Counter(r[2] for r in rows)), 'known cycles', sum(known.values()))
