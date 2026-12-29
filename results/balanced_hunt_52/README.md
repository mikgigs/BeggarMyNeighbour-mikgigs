# Balanced hunt of the standard pack at 52 cards

The pieces of the [balanced census](../balanced_census_52/README.md) run in hunt mode: learned cuts that keep C. D. Long's
six-trick cycle and keep the known cycles of the other classes, and a budget of positions per piece, beyond which a piece is split into work items
for later passes (nothing is searched twice). Fast, **not exhaustive**; instructions in
[`contribute/BALANCED_52.md`](../../contribute/BALANCED_52.md#the-hunt). Progress: [`PROGRESS.md`](PROGRESS.md); cycles
found: [`cycles.txt`](cycles.txt); returned chunks: [`returned/`](returned/).

`returned_dip/`: chunks and the sample run with the earlier dip limit (`DIP=-1`), kept for reference; they are run again
without it. `returned_dip/sample_52.txt`: the 42 sample pieces (every 100,000th piece) and Long's piece, run in hunt mode: 4.7 s per piece
on average, 2 pieces stopped by the budget; Long's cycle found.
