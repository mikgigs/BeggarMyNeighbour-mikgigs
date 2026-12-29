# Mid-hand hunt of the standard pack at 52 cards

**On hold since 2026-12-30:** the budgets are too small to reach the cycles we know.

Cycles whose smallest hand has 3 to 17 cards, the class between the census from the smallest hand (`J-`) and the balanced
class (18 or more, the class of C. D. Long's cycle). The pieces of `M0MIN=3 M0MAX=17` run in hunt mode: the learned cuts
`J0CUT JSEQ JCC CC2=3` and a budget of positions per piece. `JRUN` is not used: it loses all 48 known cycles at 52 with
the smallest hand `Q--`. The cuts can still lose cycles like the second J0 family at 34 and 36. Fast, **not exhaustive**; instructions in
[`contribute/BALANCED_52.md`](../../contribute/BALANCED_52.md#the-mid-hand-hunt). Progress: [`PROGRESS.md`](PROGRESS.md);
cycles found: [`cycles.txt`](cycles.txt); returned chunks: [`returned/`](returned/).

`returned/sample_52.txt`: 41 sample pieces (every 180,000th), budget 30 million positions: 13 stopped by the budget, no cycle.
