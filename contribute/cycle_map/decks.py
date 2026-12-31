"""Pieces of the cycle map: numbering (the same as in lcbal.c), classes and look-up. No packages needed.

A piece is a set of start positions: the last court of each hand, the lengths of the hands, and the first cards
(blank or court) of the hands. Every cycle has exactly one start, so it lies in exactly one piece.
Classes by the smallest hand of the cycle:  S = 2 cards,  M = 3 to 17 cards,  B = 18 cards or more."""
import os
PEN = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}
DECKS = [36, 38, 40, 42, 44, 46, 48, 50, 52]
ON_HOLD = set()                              # decks on the map that give out no tasks
CLASSES = {'S': (2, 2), 'M': (3, 17), 'B': (18, 99)}
SPLITK = 14
SUBK = 10                                    # a subpiece fixes the next 10 places of the first hand (b = blank, c = court)
CHUNK = 8192                                 # pieces in one chunk of a sweep
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
RES = os.path.join(ROOT, 'results', 'cycle_map')
_cache = {}

def table(n, cls):
    """{(court0, court1, a): (first piece, preset cards, choices of the other hand's first card, h0, h1)}, number of pieces"""
    if (n, cls) in _cache: return _cache[n, cls]
    lo, hi = CLASSES[cls]; t = {}; nj = 0
    for x in 'JQKA':
        for y in 'JQKA':
            ls = n - 2 - PEN[x] - PEN[y]
            if n - 16 - PEN[x] - PEN[y] < 0: continue
            for a in range(ls + 1):
                h0, h1 = a + 1 + PEN[x], ls - a + 1 + PEN[y]
                if not lo <= min(h0, h1) <= hi: continue
                k = (1 if a > 0 else 0) if h0 <= h1 else min(a, SPLITK)
                if k < 1 and a > 0: k = 1
                c0, c1 = (1 << k if a > 0 else 1), (2 if a < ls else 1)
                t[x, y, a] = (nj, k, c1, h0, h1); nj += c0 * c1
    _cache[n, cls] = t, nj
    return t, nj

def count(n, cls): return table(n, cls)[1]

def class_of(start):
    m = min(map(len, start.split('/')))
    return 'S' if m == 2 else 'M' if m < 18 else 'B'

def locate(start):
    """(class, piece, place) of a cycle in its start form; the place names the same piece in every deck."""
    p, q = start.split('/'); n = len(p) + len(q); cls = class_of(start)
    x, y = p.rstrip('-')[-1], q.rstrip('-')[-1]; a = len(p) - 1 - PEN[x]
    b, k, c1, h0, h1 = table(n, cls)[0][x, y, a]
    f0 = sum(1 << i for i in range(k) if a > 0 and p[i] != '-'); f1 = int(c1 == 2 and q[0] != '-')
    return cls, b + f0 * c1 + f1, (x, y, min(h0, h1), h0 > h1, f0, f1)

def piece_at(n, place):
    """The piece of deck n at a place, or None if the deck has no such piece."""
    x, y, m, first_longer, f0, f1 = place
    if m < 2: return None
    cls = 'S' if m == 2 else 'M' if m < 18 else 'B'; h0 = n - m if first_longer else m; a = h0 - 1 - PEN[x]
    r = table(n, cls)[0].get((x, y, a))
    if r is None: return None
    b, k, c1, _, _ = r
    if f0 >= (1 << k if a > 0 else 1) or f1 >= c1: return None
    return cls, b + f0 * c1 + f1
