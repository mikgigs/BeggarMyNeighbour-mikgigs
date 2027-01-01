# Search for pieces with two or three Jacks

- `run.sh THREADS QUEUE`: searches every line `ORDER BLANKS` of the queue with `bwj` (= `results/rings_engines_20261230/two_jack/bsearch_wordj.c`, compiled into this
  folder); can be stopped and started again. Make the folders `b` (pieces found) and `tmp` first. `qa`: the queue of 31 December 2026, 44,383 orders.
- `rings_from_pieces.cpp`: `g HAND PILE CARDS < pieces` joins pieces (lines `N piece` for new, `K piece` for known) into rings with 16 courts; with the
  environment variable `DIRECT=1` and `- J-` rings against `J-`.
- `verify.py`: checks cycles (`nr`) and deals (`rd`) from the rules.

Results: `results/two_jack_pieces_20261231/`.

## Complete at 52 cards for pieces with up to 11 courts

A full-pack ring with a two-Jack piece has the piece, one known block with one Jack, and the fourth Jack in the short hand. So each known block fixes the
courts of the piece and the number of its blanks. `coverage.py` lists all orders of courts that arise in this way, **38,417 orders of 2 to 11 courts**, and
checks that each was searched up to the blanks that 52 cards allow (`orders_searched.txt.gz`: order, blanks, pieces found; `*` = any rank;
`blocks_known.txt.gz`: the 32,951 blocks used). All were.

**Result: only the 14 cycles already published** (12 of 56 tricks, 2 of 81), and the search finds all 14 by itself. It covers pieces in which no lap ends
between the two Jacks, and known one-Jack blocks. Pieces with 12 or more courts are not complete.

**12 courts, 18 blanks: none.** This is the smallest 12-court case that a known block completes to 52 cards (piece with 2 Q, 4 K, 4 A and 2 J, joined with a
block with one Jack, two Queens and 16 blanks). All 34,650 orders were searched and no piece exists; they are in `orders_searched.txt.gz` too. The other
12-court cases need 28 to 31 blanks and are open.

**13 courts, 16 blanks: none.** All 138,600 orders (3 Q, 4 K, 4 A, 2 J) were searched.

**14 courts, 14 blanks: none, because the 34-card list is complete.** Such a piece with `--J` and a blank against `J-` would be a full-pack cycle with 34 cards.
All 603,849 cycles of that size are known from a search without cuts. `lapj.c` (`lapj < KEYS`) cuts cycles at the ends of their laps and counts the Jacks the long
hand plays in each lap: 578,393 of the cycles visit `J-`, and their laps play one or three Jacks, never two. Control: among the 273 cycles at 52 cards that equal
deals reach, it finds exactly the 14 with a two-Jack piece. A direct search of 226,076 of the 450,450 orders found none either.
