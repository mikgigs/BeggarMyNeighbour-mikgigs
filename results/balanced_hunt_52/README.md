# Balanced hunt of the standard pack at 52 cards

The pieces of the [balanced census](../balanced_census_52/README.md) run in hunt mode: learned cuts that keep C. D. Long's
six-trick cycle and keep the known cycles of the other classes, and a budget of positions per piece, beyond which a piece is split into work items
for later passes (nothing is searched twice). Fast, **not exhaustive**; instructions in
[`contribute/BALANCED_52.md`](../../contribute/BALANCED_52.md#the-hunt). Progress: [`PROGRESS.md`](PROGRESS.md); cycles
found: [`cycles.txt`](cycles.txt); returned chunks: [`returned/`](returned/).

Since 2026-12-30 the hunt runs without the cut `JRUN`. Chunks run with it go to `returned_jrun/` and are run again. `sample_no_jrun.txt`:
42 sample pieces (`USTEP=100000 UOFF=7`) without it; `long_piece_no_jrun.txt`: the piece of Long's cycle, budget 3 billion.

`returned_dip/`: chunks and the sample run with the earlier dip limit (`DIP=-1`), kept for reference; they are run again
without it. `returned_dip/sample_52.txt`: the 42 sample pieces (every 100,000th piece) and Long's piece, run in hunt mode: 4.7 s per piece
on average, 2 pieces stopped by the budget; Long's cycle found.
