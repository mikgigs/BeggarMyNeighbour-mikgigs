# Coverage audit of the smallest-hand searches (2026-11-21)

Question: for which packs and sizes has a smallest-hand rung m been searched COMPLETELY, so that "every cycle has
smallest hand >= m" is proved? Read from the search reports (junction_mh_report.txt, gapq_report.txt),
results/prefix_pruning, code/gpu_bmn (minhand_enum2/5, ladder_run.py, reduced_hunt.py).

**Complete** only: the GPU enumerators minhand_enum2 / minhand_enum5 over all parts (S, T) of a rung, and bmn_shape J-
runs over all layouts from gen_tail. **Not complete** (heuristic): every solve_junction run (word dictionary + hand
limit): fullpack52, redo52_3, hunt52_4, fullpack_sizes, "junctions -J-, XJ-, Q--". Their 0 results prove nothing
(those word lists missed 2,096 known cycles).

## Full pack, 4 each (standard deck)
- **No complete rung at any size, 52 included.** Only Lemma 3 holds: smallest hand >= 2, and 2 means J-.
- 52: fullpack52, redo52_3, hunt52_4 (unfinished at 11-20 14:25), earlier layout lists: all heuristic. SAT region
  map 11-15/16: partial (31-trick cycles of length 219 only).
- 24-36: timing tests and single parts only.
- Cost of a complete rung 2 at 52 (4 parts J-/T, about 1e18 positions each): about 43 GPU-years at 4.5e8 games/s with
  87% pruning. Out of reach by enumeration; needs new proved pruning.

## Full pack, 3 each
- 13-24, 26: every position searched (atlas): every cycle known (none at 13-23, 288 at 24, 856 at 26).
- 30: rung 2 complete (v2 and v5, 15 cycles incl. the 9 known).
- 42: rung 3 complete with 0 hits (24 parts: v5 23 parts 11-09/10 + Q--/Q-- 11-07); J-/J- complete
  (bmn_shape, 472,733,756 layouts). **Rung 2 incomplete**: J-/Q-- (8.78e12 positions), J-/K--- (6.41e12),
  J-/A---- (4.63e12) missing. So "smallest hand >= 4 at 42" is NOT yet proved; m = 4 then
  gives ">= 5" only together with these 3 parts.
- 50: nothing complete (even J-/J- only with the opening `--`).
- 34: m = 5 control partial.

## Reduced packs: rungs 2-4 complete (reduced_hunt.py, v2, 11-08/09; reduced_hunt_report.txt)
- 0 hits, so every cycle has smallest hand >= 5: Q A 4 each 42; J Q A 3 each 30, 32, 34; J Q K 3 each 32, 42;
  Q K A 3 each 44, 46, 48, 50; J K A 3 each 48, 50, 52; Q K A 4 each 12-30; J Q K, J Q A, J K A 4 each 12-22.
- With hits (all cycles with smallest hand 2-4 are among those found): J Q K 3 each 28, 34, 40, 44, 46, 48, 50, 52
  (52: rung 6 also complete, 11-21: the one 35-trick cycle); J Q A 3 each 28, 40-52; J K A 3 each 44, 46;
  Q K A 3 each 42, 52; J Q 4 each 48; J K 4 each 40, 42, 52; J A 4 each 44; Q A 4 each 48, 50, 52; K A 4 each 46-52;
  J Q K / J Q A / J K A / Q K A 4 each at the remaining listed sizes 24-36.

## Complete equal-deal brute forces (all infinite DEALS known; not all cycles)
- Full pack 4 each: 16-22 (0), 24 (700), 26 (4,690); 28 (139,510) and 30 (1,781,500) only within A/K families
  (that reduction is unproved at 28/30).
- Full pack 3 each: 12-28, 30 (473), 34 (7,207). Full pack 2 and 1 each: every even size up to 52.
- Reduced: see GAPS_OPEN.md complete table and brute_report.txt.

## Unclear / contradictions found
1. control36: 2,560 known / 532 found (junction_mh_report.txt:7) vs 2,646 / 550.
2. gapq_report.txt:410 "validation FAILED, 42-card minimal-hand search not run", yet v2/v5 found 15 cycles incl. 9/9
   known and the 42 run went ahead (line 412).
3. PLAN_C3_42.md:13 calls the J-/J- search "complete for that junction": true for big-hand tail J- only.
4. OPEN_PROBLEMS_AND_PLANS.md:14 says small hands "of 2 or 3 cards"; reduced_hunt covers 2-4.
5. J K A 3 each 50: GAPS_OPEN.md "at least 112" vs AUDIT_2026-11.md 130 deals on 3 cycles.
6. An earlier note "all c=3 cycles 24-52 have a 2-card smallest hand": overtaken (balanced 34-card cycle: 5; the 43-card
   cycle: 21 is its closest hand, smallest 2).
7. hunt52_4: status after 11-20 14:25 unknown.
