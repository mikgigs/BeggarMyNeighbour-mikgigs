# Loop pieces in reduced packs (2026-12-30): 711,202 new cycles

The direct search of loop pieces (paper 3, version 2; `code/linux/segments/crossing/`) had only been joined for the full pack. The
pieces at the constant states other than the ring state `-:-J` were now joined for every other pack of the bank, up to 52 cards.

- **711,202 cycles that no bank had**, 9 to 52 cards. The same pieces also gave 33,893 cycles of the main bank.
- 355,286 have an even size, all rewound: **249,036 are reached from equal deals** and 106,250 are not.
- **18,594,488 equal deals** in 171 packs, by pack and size in `equal_deals_by_pack.tsv`. This is a lower bound: the backward search of
  2,010 cycles was cut at 60,000 states (`cut_cycles.txt`); all of them have deals.
- Reached cycles are in the main bank (reach `yes`), the others in the generated bank (`no`, `odd`).

## Checks
- **Exhaustive counts:** 79 packs and sizes were enumerated completely on the GPU (`results/brute_exact_20261223/`). No new reached
  cycle lies in any of them, as it must be.
- 3,000 random new cycles replayed by a second program (`indep.py`): all cycle.
- Every deal found (22,975,340 lines, cycles rewound twice counted twice) replayed by `dealck.c`, written from the rules: all infinite.
- Banks compared before and after: nothing removed.

## Files
`new_cycles.txt.gz` (`cycle tricks`), `pieces.txt.gz` (pieces used), `equal_deals_by_pack.tsv`, `cut_cycles.txt`, `reach.txt.gz` (`cycle
complete deals`), `red.py`, `gen.py`, `ringlib.py`, `fillall.c` (join, start position, rank fillings). The deals themselves are not stored
(18.6 million); `rewind_cycles_cap.cpp` gives them from the cycles.
