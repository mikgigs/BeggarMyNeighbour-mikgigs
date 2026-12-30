# Rings of periodic blocks in reduced packs: 207,436 new cycles (2026-12-30)

The block theorem of paper 3 (any periodic blocks, then `-`, against `J-`), applied to packs with other courts than the full pack.

- **207,436 cycles that no bank had**, 18 to 40 cards, 138 sets of courts.
- 97,146 have an even size, all rewound completely: **6,111 are reached, from 163,556 equal deals**; 91,035 are not. The other 110,290 have an odd size.
- Reached cycles are in the main bank (`yes`), the others in the generated bank (`no`, `odd`).

## Checks
- Every deal replayed by two programs written from the rules: `dealck.c` (`results/rings_engines_20261230/`) and `enter.py`, which also
  checks that the deal enters the cycle it is listed under. No failure.
- Banks before and after: the old lines plus the new ones, nothing else.

```
python3 results/rings_reduced_20261230/enter.py results/rings_reduced_20261230/NEW_DEALS_REDUCED.txt
```

## Files
`NEW_DEALS_REDUCED.txt` (all deals, by pack, size and cycle), `reached_by_pack.tsv`, `new_cycles.txt.gz` (`cycle tricks`), `enter.py`.
All packs together: [`results/ALL_PACKS.txt`](../ALL_PACKS.txt).
