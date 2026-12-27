"""Wildcard (W) tools: play positions containing W (a court whose payment never completes), find the cycle, the most
blanks paid to each W card on the cycle, and expand a W-cycle into real cycles by every rank placement allowed by the
per-card exchange lemma (pen(rank) > d(W))."""
import sys, collections
sys.path.insert(0, './code/gpu_bmn')
import process_skeleton as ps
PEN = {'J': 1, 'Q': 2, 'K': 3, 'A': 4, 'W': 99}
key = lambda st: min(((a, b) if p == 0 else (b, a)) for a, b, p in st)


def trick(h, mover, rank, paid):
    pile = []; owed = 1; pay = False; active = None
    while owed > 0:
        if not h[mover]: return None, pile
        c = h[mover].pop(0); pile.append(c); r = rank[c]
        if r in PEN:
            active = c; owed = PEN[r]; pay = True; mover ^= 1
            if paid is not None: paid[c] = max(paid.get(c, 0), 0)
        elif pay:
            owed -= 1
            if paid is not None: paid[active] = max(paid[active], PEN[rank[active]] - owed)
        else:
            mover ^= 1
    return mover ^ 1, pile


def wcycle(a, b, p, maxt=100000):
    """cycle of the W-game from (a, b, p): returns (entry state as strings, period, {W position on entry: d}) or None"""
    rank = list(a + b); h = [list(range(len(a))), list(range(len(a), len(a) + len(b)))]; mover = p
    seen = {}; t = 0
    while True:
        s = (''.join(rank[c] for c in h[0]), ''.join(rank[c] for c in h[1]), mover)
        if s in seen: i = seen[s]; per = t - i; break
        seen[s] = t
        w, pile = trick(h, mover, rank, None)
        if w is None: return None
        h[w] += pile; mover = w; t += 1
        if not h[0] or not h[1] or t > maxt: return None
    # replay to the entry, then label W cards and measure their payments over whole label period
    h = [list(range(len(a))), list(range(len(a), len(a) + len(b)))]; mover = p
    for _ in range(i):
        w, pile = trick(h, mover, rank, None); h[w] += pile; mover = w
    entry = (tuple(h[0]), tuple(h[1]), mover); paid = {}; n = 0
    while True:
        for _ in range(per):
            w, pile = trick(h, mover, rank, paid); h[w] += pile; mover = w
        n += 1
        if (tuple(h[0]), tuple(h[1]), mover) == entry or n > 2000: break
    A = ''.join(rank[c] for c in entry[0]); B = ''.join(rank[c] for c in entry[1])
    pos = {c: k for k, c in enumerate(entry[0] + entry[1])}
    dW = {pos[c]: paid.get(c, 0) for c in pos if rank[c] == 'W'}
    return (A, B, entry[2]), per, dW


def expand(state, dW, ranks):
    """every assignment of the multiset `ranks` to the W positions with PEN > d; returns {real cycle key: tricks}"""
    A, B, p = state; s = list(A + B); cut = len(A); wpos = sorted(dW); cnt = collections.Counter(ranks); out = {}
    def rec(k):
        if k == len(wpos):
            t = ''.join(s); st = ps.loop_of((t[:cut], t[cut:], p))
            if st: out[key(st)] = len(st)
            else: out.setdefault(('NOT A CYCLE', t), 0)
            return
        for r in list(cnt):
            if cnt[r] and PEN[r] > dW[wpos[k]]:
                cnt[r] -= 1; s[wpos[k]] = r; rec(k + 1); cnt[r] += 1
        s[wpos[k]] = 'W'
    rec(0); return out
