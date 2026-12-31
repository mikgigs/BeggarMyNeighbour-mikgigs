# Search for pieces with two or three Jacks

- `run.sh THREADS QUEUE`: searches every line `ORDER BLANKS` of the queue with `bwj` (= `results/rings_engines_20261230/two_jack/bsearch_wordj.c`, compiled into this
  folder); can be stopped and started again. Make the folders `b` (pieces found) and `tmp` first. `qa`: the queue of 31 December 2026, 44,383 orders.
- `rings_from_pieces.cpp`: `g HAND PILE CARDS < pieces` joins pieces (lines `N piece` for new, `K piece` for known) into rings with 16 courts; with the
  environment variable `DIRECT=1` and `- J-` rings against `J-`.
- `verify.py`: checks cycles (`nr`) and deals (`rd`) from the rules.

Results: `results/two_jack_pieces_20261231/`.
