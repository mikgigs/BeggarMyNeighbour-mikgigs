"""Maintainer tool: writes priority/<deck>.tsv, the pieces to search first, from the known cycles.
stdin: lines whose last word is a cycle in its start form (output of code/linux/census_lazy/cutaudit.c).
  holds      the piece holds known cycles
  points     the same place holds cycles in a deck one or two cards away
  around     the same place with a smallest hand one card longer or shorter (from the two groups above)
  elsewhere  the same place holds cycles in some other deck of 24 to 54 cards, however far away
score = in how many of the four decks one or two cards away the same place holds known cycles (0 to 4).
Order of new rows: 'points' with score 3-4, 'holds', 'points' with score 2 and 1, 'around', 'elsewhere' (places that hold cycles in the most decks first).
The files only grow: rows already there keep their number, new pieces are added at the end."""
import sys, os
from collections import Counter, defaultdict
from decks import *
cyc = defaultdict(Counter)                                   # deck -> place -> cycles
for line in sys.stdin:
    w = line.split()
    if not w or '/' not in w[-1]: continue
    n = len(w[-1]) - 1
    if 24 <= n <= max(DECKS) + 2: cyc[n][locate(w[-1])[2]] += 1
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
            if c and c not in seen: seen.add(c); rows.append([c[0], str(c[1]), why, str(known.get(c, 0)), '0'])
    near, score = Counter(), Counter()
    for d in (-2, -1, 1, 2): near.update(cyc[n + d]); score.update(cyc[n + d].keys())
    best = lambda p: (-score[p], -near[p], p); new = [p for p in near if p not in cyc[n]]
    add([p for p in new if score[p] >= 3], 'points', best); add(cyc[n], 'holds', lambda p: (-cyc[n][p], p)); add(new, 'points', best)
    ring = {p[:2] + (p[2] + d,) + p[3:] for p in list(cyc[n]) + list(near) for d in (-1, 1)}
    add(ring, 'around', lambda p: p)
    decks = Counter(p for d in cyc for p in cyc[d]); add(decks, 'elsewhere', lambda p: (-decks[p], p))
    sc = {piece_at(n, p): k for p, k in score.items()}
    for r in rows: r[4] = str(sc.get((r[0], int(r[1])), 0))
    with open(fn, 'w') as f:
        f.write('row\tclass\tpiece\twhy\tknown_cycles\tscore\n'); f.writelines('%d\t%s\n' % (i, '\t'.join(r)) for i, r in enumerate(rows))
    print(n, 'rows', len(rows), 'new', len(rows) - old, dict(Counter(r[2] for r in rows)), 'known cycles', sum(known.values()), 'score 3-4 without known cycles:', sum(int(r[4]) >= 3 and r[3] == '0' for r in rows))
