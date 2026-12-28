# Cycles of the exhaustive reduced-pack searches (2026-12-28)

Deeper analysis of the 76 reduced-pack deal sets of `results/brute_exact_20261223/` (complete GPU brute force,
three ranks with 3 or 4 copies each). Every infinite deal was played into its cycle (`code/gpu_bmn/plan/brute_analysis/
deal2cycle.c`; Brent cycle detection) and reduced to its bank key (minimum over the cycle's
trick-boundary positions of (leader hand, other hand)); then compared with the cycle bank (`results/cycle_bank/`;
keys rechecked with `code/linux/cyckeys.c`).

**Totals: 258,918 deals, all enter a cycle; 2,825 distinct cycles; 2,702 were in the bank export, 123 are new** (added
as the sixth batch of `results/cycle_bank/`, deals in `code/linux/bank_sync/bank_added_2026-12-28.txt`).

| Copies | Deal sets | Deals | Cycles | New cycles |
|---|---|---|---|---|
| 4 each | 16 | 202,284 | 1,057 | 87 |
| 3 each | 60 | 56,634 | 1,768 | 36 |

New cycles by set: J K A 4 each 28: 31, 30: 2; J Q A 4 each 28: 31, 30: 3; J Q K 4 each 28: 20; J K A 3 each 30: 1,
32: 3, 36: 1, 38: 2, 40: 1; J Q A 3 each 42: 2, 44: 2, 46: 3, 50: 1; J Q K 3 each 36: 1, 38: 2, 40: 2, 48: 1, 50: 2;
Q K A 3 each 32: 1, 34: 2, 36: 3, 38: 1, 40: 2, 42: 1, 52: 2. The 4-each sets at 28 hold most of them: these sets were searched
exhaustively only on 12-20 to 12-22, so earlier hunts had only part of their deals.

Other numbers: the longest cycle has 1,692 tricks (J K A, 4 each, 28); the most-entered cycle is reached from 3,096 deals
(same set). Smallest hand on the cycle: 2 cards in 44 sets, 3 in 14, 4 in 4, 7, 8 and 11 in 2 each (8 sets have no
infinite deal). Most common rank-blind short-hand words of the key at 28, 4 each: J K A `J-` 27, `--H-H-H-H-J-` 8,
`H-J--J-` 7; J Q A `J-` 19, `--H-H-H-H-J-` 8, `H-J--J-` 7; J Q K `--J-` 42, `--J--J-` 32, `--J--H-H-J-` 10.
Families (frame/slot) are not assigned here.

Files:
- `summary.tsv` - one row per set: deals, cycles, deals not cycling (all 0), most deals per cycle, cycle tricks min/max,
  smallest hand min, histogram of smallest hands, top 3 words, cycles in the bank / new.
- `cycles/<courts>_<n>.txt` - the distinct cycle keys of each set; `new_cycles/<courts>_<n>.txt` - the 123 new ones.
- `deal_to_cycle.txt.gz` - every deal: `deal key tricks preperiod smallest_hand`.
