# Full-pack cycles at 54-60 cards from rings of periodic blocks (2026-12-28)

**235,621 new cycles** of the full pack (4 J, 4 Q, 4 K, 4 A) with 38-44 blanks: 54: 204,879; 56: 28,558; 58: 1,884;
60: 300. None was in the cycle bank (which had no full-pack cycle at these sizes from a census).

How: block theorem of paper 3 - any concatenation of (strictly) periodic blocks + `-` against `J-`, the long hand
leading, is on a cycle. Every triple of one-Jack strict periodic blocks with 3 J, 4 Q, 4 K, 4 A and n-3 cards in all,
from the census-free block lists (`code/linux/segments/blocks/rings/blocks_known_22173.txt.gz`: all strict one-Jack blocks with
<= 12 blanks and all with <= 6 courts, any blanks, plus the 52 pool), was played into its cycle and named by the bank key (`code/linux/cyckeys.c`): 0 decks
ended. A random 300 were replayed again: 300 cycles, all distinct.

Same construction at 28-52 (cut-free check of the `J-` class of the census): every ring cycle is in the bank, 0 new,
at every size; at 30, 32 and 52 the rings give the whole bank, cycle for cycle (183,336 / 627,272 / 625,686).

Counts at 54-60 are LOWER BOUNDS: blocks with >= 7 courts and > 12 blanks are not in the lists yet (still being searched), and cycles outside the block construction (longer anchors, smallest hand >= 3) are not covered.
Tricks per period: 72 (138,860), 36 (53,450), 41 (22,914), 82 (16,666), others.

File: `cycles_54_60.txt.gz` (`key pack n tricks reach`, reach `unknown`: no rewind yet). Added to the cycle bank as the
eighth batch.
