# Census 34, smallest hand >= 3, no learned cut (class nj0m3) - PARTIAL, 2026-12-25 18:00

Same set-up as `results/census_nj0m3_20261215/` (30, 32): flags `M0MIN=3 M0MAX=40 SPLITK=14 NOWEIGHT=1`, no J0CUT and no
other learned cut; lazycensus22fw.exe (CPU, 20 threads, works down the unit list) + g35.exe (GPU, works up).
6,685,560 units. Still running.

Status 2026-12-25 18:07: **6,219,723 / 6,685,560 units done (93.0%)**. Left: units ~2.023M..2.489M (the 30-37% band,
the heaviest at 32; about 2 days at ~9,600 units/h).

**Cycles so far: 25,456 distinct `C` lines, in 16 pieces, all GPU pieces** (CPU pieces: 0). Paper 2 Table (census)
gives 25,454 cycles with m0 >= 3 at 34 from the census with learned cuts: 2 more here, or a
different counting (these are the raw `C` lines, not cycle keys).

| Found | Units | Cycles |
|---|---|---|
| 12-15 18:46 - 23:16 | 239,920 - 283,920 | 24,766 (6 pieces) |
| 12-18 10:10 | 289,231 - 289,662 | 482 |
| 12-22 07:44 - 12-23 18:14 | 399,961 - 449,263 | 208 (9 pieces) |

Files:
- `cycles_34_m0ge3.tsv` - every cycle (`hand1/hand2`, `-` = blank) and the piece file it came from.
- `pieces_with_cycles/p<a>_<b>.gpu.out` - the 16 raw piece files (UNITS line, `U <class> positions cycles smaller end cap`,
  `C` lines, TOTAL line).

Correction: progress reports from 12-15 to 12-23 said "0 cycles" for census 34; they quoted only the last piece's count.
