"""Rung rule of the smaller hand's climb. For every climb step (smaller hand grows over one trick) of the sample cycles:
classify the trick. 'pure' = the bigger hand plays only blanks; then the smaller hand wins and
  s' = s + i + pen(c) + (1 if the bigger hand led else 0), with c its first court and i the blanks before c.
Other steps: record the court sequence of the trick (who played which court)."""
import collections
exec(open('ceil_s.py').read().split('def one')[0])
from multiprocessing import Pool
PEN = {'-': 0, 'J': 1, 'Q': 2, 'K': 3, 'A': 4}
def trick(a, b, p):
    h = [list(a), list(b)]; pile = []; battle, tp = False, 1
    while tp > 0 and h[p]:
        c = h[p].pop(0); pile.append((p, c))
        if c == '-':
            if battle: tp -= 1
            else: p ^= 1
        else: battle, tp = True, PEN[c]; p ^= 1
    return pile, p ^ 1
def one(x):
    n, s, p, r, m = x
    if int(m) < 0: return []
    st = cyc(s); L = len(st); out = []
    for k in range(L):
        a, b, q = st[k]; a2, b2, _ = st[(k + 1) % L]
        sm = 0 if len(a) < len(b) else 1
        if len(a) == len(b): continue
        s0 = len((a, b)[sm]); s1 = len((a2, b2)[sm])
        if s1 <= s0: continue
        pile, w = trick(a, b, q); assert w == sm
        hand = (a, b)[sm]; i = next(j for j, c in enumerate(hand) if c != '-'); c = hand[i]
        bigc = [cc for pl, cc in pile if pl != sm and cc != '-']
        lead = 'small' if q == sm else 'big'
        if not bigc:
            pred = s0 + i + PEN[c] + (lead == 'big')
            out.append(('pure', s0, s1, pred == s1, lead, ''.join(cc for pl, cc in pile if cc != '-' and pl == sm)))
        else:
            seq = ''.join(('s' if pl == sm else 'b') + cc for pl, cc in pile if cc != '-')
            out.append(('fight', s0, s1, None, lead, seq))
    return out
R = [l.rstrip('\n').split('\t') for l in open('ceil_s.tsv')]
allst = []
with Pool(10) as pool:
    for o in pool.imap_unordered(one, R): allst += o
pure = [x for x in allst if x[0] == 'pure']; fight = [x for x in allst if x[0] == 'fight']
print(f'climb steps {len(allst)}: pure {len(pure)} (formula right {sum(x[3] for x in pure)}), with a court of the bigger hand {len(fight)}')
print('pure steps by leader:', collections.Counter(x[4] for x in pure))
print('pure steps: smaller hand court that ends the trick:', collections.Counter(x[5] for x in pure).most_common(6))
print('fights: court sequence (s=smaller, b=bigger) -> count, growth s1-s0:')
fc = collections.defaultdict(collections.Counter)
for x in fight: fc[x[5]][x[2] - x[1]] += 1
for seq, c in sorted(fc.items(), key=lambda t: -sum(t[1].values()))[:12]: print(f'  {seq:12s} {sum(c.values()):5d}  growth {dict(c)}')
lone = [x for x in pure if x[4] == 'small' and x[2] == 2 * x[1] - 1]
print('pure steps with s1 = 2 s0 - 1 (lone Jack at the end, smaller hand leads):', len(lone))
