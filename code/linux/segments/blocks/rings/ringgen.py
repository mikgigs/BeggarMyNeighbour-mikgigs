"""Rings of three periodic blocks (paper 3, block theorem): every triple of strict one-Jack periodic blocks with
3 J, 4 Q, 4 K, 4 A and N-3 cards in all, written as the position  x y z - / J-  (long hand to move).
Usage: python3 ringgen.py N [BLOCKS.gz] | cyckeys > ring_N.txt     (cyckeys: code/linux/cyckeys.c, distinct cycles)
BLOCKS default: blocks_known_23029.txt.gz = the 52 pool + onejack/blocks_j1_b12 + onejack/blocks_j1_c6 (strict)."""
import sys, gzip, collections, os
f = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blocks_known_23029.txt.gz')
G = collections.defaultdict(list)
for l in gzip.open(f, 'rt'):
    b = l.strip()
    if b.count('J') == 1: G[(b.count('A'), b.count('K'), b.count('Q'), len(b))].append(b)
n = int(sys.argv[1]); L = n - 3; out = sys.stdout
for s1 in list(G):
    for s2 in list(G):
        t = (4 - s1[0] - s2[0], 4 - s1[1] - s2[1], 4 - s1[2] - s2[2], L - s1[3] - s2[3])
        if t not in G: continue
        for x in G[s1]:
            for y in G[s2]:
                out.write(''.join(x + y + z + '-/J-\n' for z in G[t]))
