"""Regime of an infinite deal: play to a repeat, record the most cards paid to each court rank (J needs 1, Q 2, K 3, A 4).
level 1 = no Q/K/A ever gets 2 cards paid; level 2 = no K/A gets 3; level 3 = otherwise (K or A may be paid 3 or win)."""
import sys, collections
NEED = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}
def regime(deal, cap=200000):
    a, b = deal.split('/'); hands = [list(a), list(b)]; pile = []; p = 0
    seen = set(); maxpaid = collections.Counter(); owe = 0; last = None; t = 0
    while t < cap:
        st = (''.join(hands[0]), ''.join(hands[1]), p, owe, last, ''.join(pile))
        if st in seen: return maxpaid, True
        seen.add(st); t += 1
        if not hands[p]:
            return maxpaid, False
        c = hands[p].pop(0); pile.append(c)
        if c in NEED:
            last, owe = c, NEED[c]; paid = 0; p ^= 1; cnt = 0
            # opponent pays
            while True:
                if not hands[p]: return maxpaid, False
                d = hands[p].pop(0); pile.append(d); cnt += 1
                if d in NEED:
                    maxpaid[last] = max(maxpaid[last], cnt - 1)
                    last, owe = d, NEED[d]; p ^= 1; cnt = 0; continue
                maxpaid[last] = max(maxpaid[last], cnt)
                if cnt == owe:
                    w = p ^ 1; hands[w] += pile; pile = []; p = w; last = None; owe = 0; break
        else:
            p ^= 1
    return maxpaid, None
lv = collections.Counter(); n = 0
for l in open(sys.argv[1]):
    w = l.split()
    if len(w) < 4 or w[0] != sys.argv[2] or w[1] != sys.argv[3]: continue
    m, ok = regime(w[3]); n += 1
    L = 1 if max(m['Q'], m['K'], m['A']) < 2 else (2 if max(m['K'], m['A']) < 3 else 3)
    qwin = m['Q'] >= 2; kawin = max(m['K'] >= 3, m['A'] >= 4)
    lv[(L, ok)] += 1
print(sys.argv[2], sys.argv[3], n, 'deals; (level, repeats):', dict(lv))
