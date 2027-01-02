"""Draws where the infinite cycles of the full pack are for the odd decks of 25 to 51 cards, like cycles.py for the even ones. Needs numpy and matplotlib.
Counts: results/cycle_map/odd/<deck>.tsv and lengths.tsv. Written again from a list of cycles, one start and its number of tricks on a line, with
  python contribute/cycle_map/odd.py STARTS        (start = smallest position with the smallest hand, as code/linux/census_lazy/balanced/patterns/starts.c prints it)
Usage: python contribute/cycle_map/odd.py"""
import sys
from collections import Counter
import cycles as C
from state import *
ODD = list(range(25, 52, 2)); SOLVED = [25, 27, 29, 31]; OUT = os.path.join(RES, 'odd')

def field(s):
    """row and smallest hand of a start, as on the other maps"""
    p, q = s.split('/'); f = p[:5]
    if len(p) <= len(q): return (33 if f.strip('-') else 32), len(p)
    return sum((f[i] != '-') << (4 - i) for i in range(5)), min(len(p), len(q))

def count_starts(f):
    F = {n: Counter() for n in ODD}; T = Counter()
    for l in open(f):
        s, t = l.split(); n = len(s) - 1
        if n in F: F[n][field(s)] += 1; T[n, int(t)] += 1
    os.makedirs(OUT, exist_ok=True)
    for n in ODD:
        with open(os.path.join(OUT, '%d.tsv' % n), 'w') as h:
            h.write('# %d cards\nrow\tsmallest_hand\tcycles\n' % n); h.writelines('%d\t%d\t%d\n' % (r, m, v) for (r, m), v in sorted(F[n].items()))
    with open(os.path.join(OUT, 'lengths.tsv'), 'w') as h: h.write('cards\ttricks\tcycles\n'); h.writelines('%d\t%d\t%d\n' % (n, t, v) for (n, t), v in sorted(T.items()))

def main():
    if len(sys.argv) > 1: count_starts(sys.argv[1])
    C.SOLVED, C.OUTD = SOLVED, OUT; D = {}
    for n in ODD: D[n] = [tuple(map(int, l.split('\t'))) for l in open(os.path.join(OUT, '%d.tsv' % n)).read().split('\n')[2:] if l], None, None
    L = C.lengths(); C.overview(D); print('decks whose two totals differ:', [n for n in ODD if L[n] != sum(v for _, _, v in D[n][0])])
    for n, d in D.items(): C.draw_map(n, *d)
if __name__ == '__main__': main()
