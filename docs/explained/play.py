"""Beggar-My-Neighbour for the explanation pages: plays one trick at a time. A hand is a string, top card first; - is a blank.
Usage: python play.py "--J-/J-"      prints the game trick by trick until a position comes back"""
import sys
PENALTY = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}

def trick(hands, leader):
    """plays one trick; returns (hands, who leads next, the pile) or None when a player runs out of cards"""
    h = list(hands); who = leader; pile = ''; owner = None; debt = 0
    while True:
        if not h[who]: return None
        card, h[who] = h[who][0], h[who][1:]; pile += card
        if card in PENALTY: owner, debt, who = who, PENALTY[card], 1 - who
        elif owner is None: who = 1 - who
        else:
            debt -= 1
            if debt == 0: h[owner] += pile; return tuple(h), owner, pile

def loop(deal):
    """list of positions (hands, leader) from the deal on, and the index at which the loop starts (None: the game ends)"""
    pos = (tuple(deal.split('/')), 0); seen = {}; out = []
    while pos not in seen:
        seen[pos] = len(out); out.append(pos); r = trick(*pos)
        if r is None: return out, None
        pos = r[:2]
    return out, seen[pos]

if __name__ == '__main__':
    out, start = loop(sys.argv[1])
    for i, (h, l) in enumerate(out): print('%4d  %s%-30s  %s%s' % (i, '*' if l == 0 else ' ', h[0], '*' if l else ' ', h[1]))
    print('the game ends' if start is None else 'back to position %d: a loop of %d tricks' % (start, len(out) - start))
