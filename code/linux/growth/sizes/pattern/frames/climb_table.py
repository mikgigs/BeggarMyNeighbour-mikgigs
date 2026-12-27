"""Climb automaton: smaller hand 'J-', bigger hand = front F (length 24, up to 3 courts) + 40 blanks, bigger hand leads.
Play tricks while the smaller hand wins; M = its largest size before the first lost trick (or 'runs on' if the front
is used up). Table: M against the first courts of the front."""
import itertools, collections
PEN = {'-': 0, 'J': 1, 'Q': 2, 'K': 3, 'A': 4}
def trick(h, p):
    pile = []; battle, tp = False, 1
    while tp > 0 and h[p]:
        c = h[p].pop(0); pile.append(c)
        if c == '-':
            if battle: tp -= 1
            else: p ^= 1
        else: battle, tp = True, PEN[c]; p ^= 1
    return pile, p ^ 1
def climb(F):
    h = [list(F) + ['-'] * 40, list('J-')]; p = 0; M = 2; eaten = 0
    while True:
        b0 = len(h[0]); pile, w = trick(h, p); h[w] += pile; p = w
        if w == 0: return M, eaten
        eaten += b0 - len(h[0]); M = len(h[1])
        if eaten > len(F): return None, eaten
res = collections.defaultdict(list)
L = 24
for k in range(0, 4):
    for pos in itertools.combinations(range(L), k):
        for rk in itertools.product('JQKA', repeat=k):
            F = ['-'] * L
            for q, r in zip(pos, rk): F[q] = r
            M, e = climb(''.join(F)); res[M].append((''.join(F), e))
print('M -> number of fronts (up to 3 courts in 24 cards):', {m: len(v) for m, v in sorted(res.items(), key=lambda t: (t[0] is None, t[0] or 0))})
# the eaten block decides M: group by eaten prefix
blk = collections.defaultdict(set)
for M, v in res.items():
    for F, e in v:
        if M: blk[F[:e]].add(M)
print('eaten blocks giving each M (first examples):')
byM = collections.defaultdict(list)
for b, ms in blk.items(): byM[min(ms)].append(b)
for m in sorted(byM): print(f'  M={m:2d}: {len(byM[m]):4d} blocks, e.g. {sorted(byM[m], key=len)[:4]}')
