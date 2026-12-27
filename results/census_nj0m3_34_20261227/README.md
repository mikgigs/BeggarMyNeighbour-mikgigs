# Census 34, smallest hand >= 3, no learned cut (class nj0m3) - COMPLETE, 2026-12-27 09:59

Same set-up as `results/census_nj0m3_20261215/` (30, 32) and the partial report `results/census_nj0m3_34_partial_20261225/`:
flags `M0MIN=3 M0MAX=40 SPLITK=14 NOWEIGHT=1`, no J0CUT and no other learned cut; lazycensus22fw.exe (CPU) + g35.exe
(GPU), splitgen pieces of at most 500 units. 6,685,560 units, all done (started 12-15 04:26, paused 12-16 to 12-22).

**Result: 25,456 cycles** (25,456 distinct, all returning, **all 25,456 already in the cycle bank, 0 new**).
No cycle was found after 12-23: the final count equals the partial report.

| | |
|---|---|
| positions | 120,066,651,197,674 |
| smaller | 90,862,562,299,830 |
| end | 29,204,088,872,388 |
| cap | 0 |
| pieces | 14,097 |
| piece time | GPU 718,060 s (199 h) + CPU 1,022,495 s (284 h) |

Files:
- `nj0m3_34_split.txt` - merged output: per tail class `U <xy> positions cycles smaller end cap`, the 25,456 `C` lines,
  TOTAL line. All cycles are in class JJ.
- `split34_summary.log` - starts, merge and bank-compare lines of the split log.

Paper 2 table (census with learned cuts) gives 25,454 at 34; this uncut census gives 25,456. The 2 new-frame cycles
at 34 (smallest hand QJ-, lost by J0CUT, `results/new_frame_20261225/`) come from this census (piece 427243); whether
they are exactly the 2 extra is not checked here.
