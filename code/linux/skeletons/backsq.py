"""Backward squeeze (candidate Lemma 7, the mirror of Lemma 5). At a junction (small hand S known, big hand leads,
the small hand just lost), the big hand = U + s with U unknown and s its last L cards. A cycle position always has a
predecessor ON the cycle, so it can be played backward forever, and every position met obeys Lemmas 1-3 (no hand of
1 card, a 2-card hand is J-, no hand without a court, every hand ends in a pile tail) and, in minhand mode, no hand
smaller than |S|. Undoing a trick removes the last pile of the winner's hand (Lemma R1) and puts the played cards back
on the FRONTS of the hands, so while the piles stay inside s the backward play is fully known.
s is DEAD if every backward path gets stuck while still inside s; dead suffixes cannot occur at junctions of cycles.
judge(S, s, depth, minhand) -> 'dead' | 'live' ('live': some path reaches depth, or needs a card of U)."""
import sys
sys.path.insert(0, './code/gpu_bmn')
from process_skeleton import replay_pile
PEN = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}


def tail_ok(h):
    """Lemma 2 for a hand whose end h is known: last court + exactly pen blanks; if h has no court, its court is
    further up (unknown) and h must be at most 4 blanks"""
    k = 0
    for c in reversed(h):
        if c == '-': k += 1
        else: return k == PEN[c]
    return len(h) <= 4


def inside_one_pile(h):
    """h can be the final part of a single pile: every court but the last is followed by fewer than pen blanks before
    the next court, and the last court by exactly pen blanks (if h has no court: at most 4 blanks)"""
    last = None; k = 0
    for c in h:
        if c in PEN:
            if last is not None and k >= PEN[last]: return False
            last = c; k = 0
        else:
            k += 1
    return (k == PEN[last]) if last is not None else len(h) <= 4


def small_ok(h, m):
    if len(h) < max(2, m): return False
    if len(h) == 2 and h != 'J-': return False
    if not any(c in PEN for c in h): return False
    return tail_ok(h)


def judge(S, s, depth, minhand=True):
    m = len(S) if minhand else 2
    seen = set(); stack = [(('', s, S, 'B'), 0)]          # (big front, big back, small, leader), depth
    while stack:
        (bf, bb, sm, lead), d = stack.pop()
        if d >= depth: return 'live'
        if lead == 'B':
            # a pile reaching into U: possible iff the known back itself can end a pile -> undecided
            if inside_one_pile(bb): return 'live'
            w = bb
        else:
            w = sm
        for L in range(2, len(w) + 1):
            pile = w[-L:]
            if pile[-1] != '-': continue
            for qi, q in ((0, 'B'), (1, 'S')):                  # who led that trick
                r = replay_pile(pile, qi)
                if r is None or (r[2] == 0) != (lead == 'B'): continue
                pB, pS = r[0], r[1]
                if lead == 'B': nbf, nbb, nsm = pB + bf, bb[:-L], pS + sm
                else:           nbf, nbb, nsm = pB + bf, bb, pS + sm[:-L]
                if not small_ok(nsm, m): continue
                if nbb and not tail_ok(nbb): continue
                key = (nbf, nbb, nsm, q)
                if key not in seen:
                    seen.add(key); stack.append(((nbf, nbb, nsm, q), d + 1))
    return 'dead'
