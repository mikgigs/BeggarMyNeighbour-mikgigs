# Infinite equal deals: the three numbers (2026-11-25 21:45)

Updated 2027-01-01: +690 full-pack deals at 46 and +440 at 56 cards of 15 new cycles of 24 tricks (source `court_orders_12_20270101`, `results/court_orders_20261230/tricks_12/`). 2026-12-31: +348 full-pack deals of 4 new cycles, 204 of them at 52 (source `court_growth_20261231`) and +708 at 54-64 (source `long_blocks_20261230`). 2026-12-30: +1,766 full-pack deals at 52-60 of 80 new cycles, 768 of them at 52 (sources `two_jack_rings_20261230`, `engine_rings_20261230`; `results/rings_engines_20261230/`). Also 2026-12-30: +1,710 deals of the 30 even cycles of bank batch 15, full pack 40, 42 and 64-72 (source `court_orders_20261230`, `code/linux/bank_sync/batch15_2026-12-30/`). Also 2026-12-30: +168,630 deals of the 1,782 census cycles with smallest hand 3 or more at 36-42 (36: 13,650; 38: 35,770; 40: 12,110; 42: 107,100; source `m0ge3_census_20261208`), found on 12-08 and never merged, and +298 Jack-only deals at 34 and 36; rows 34-42 brought up to date. Every equal deal with all four ranks in the data files of the repository is now in the list. Also 2026-12-30: +25,385 full-pack deals at 54-62 of 1,260 ring cycles (source `rings_rewound_20261230`): all 315,203 even full-pack cycles at 54-78 that were `unknown` in the bank were rewound completely (`results/rings_fullpack_rewound_20261230/`). Updated 2026-12-08: full pack 44 = 486 cycles (+6 reachable cycles from census v19 44), 220 layouts (+32), 8,848 deals (+160, source `census_v19_44_20261208`). Full pack 48: +6 deals of the cycle `-----------K---Q-A-J-/KQ-Q-AQ-A-AJ-----KJ--K---J-` found by a reachability run on 2026-11-25 and not counted before (source `reach14_20261125`): 1,464 deals, 140 layouts, 185 cycles. Cycles at 38, 40 and 48 recounted: every equal deal in `results/decks` played to its cycle; all those cycles are `yes` in the bank (38: 2,014, 40: 342, 48: 185; were 1,934, 302, 149). Full pack 46: +52 deals from the GPU census v20 at 46 (8 reachable new cycles, source `census_v20_46_20261208`): 1,338 deals, 150 layouts, 167 cycles. 3 each, 38: +32 deals of the new cycle `-----------Q----KA-J-/Q-K---A-KAQ-J--J-` found by the 3-each census (lazycensus22c3, QALL; source `census_c3_v22_38_20261208`): 1,536 deals, 126 layouts, 74 cycles. Full pack 36 not recounted (bank `yes` 44,134; the table says 44,094).

cycles = reachable cycles in the bank; layouts = Jack-and-blank layouts (Q, K, A as H; a Jack-only class counts once); rank-blind = layouts where every Q/K/A order loops; deals = infinite equal deals by the paper's rule (exact). 'listed' = lines in the master (rank-blind members are partly listed; not a count).

| courts | size | cycles | layouts | rank-blind layouts | deals | listed in master |
|---|---|---|---|---|---|---|
| 1 | 18 | 1 | 14 | 0 | 14 | 14 |
| 1 | 30 | 6 | 72 | 0 | 72 | 72 |
| 1 | 32 | 2 | 4 | 0 | 4 | 4 |
| 1 | 34 | 1 | 41 | 0 | 41 | 41 |
| 1 | 36 | 3 | 77 | 0 | 77 | 77 |
| 1 | 38 | 1 | 69 | 0 | 69 | 69 |
| 1 | 40 | 1 | 35 | 0 | 35 | 35 |
| 1 | 42 | 4 | 284 | 0 | 284 | 284 |
| 1 | 44 | 6 | 120 | 0 | 120 | 120 |
| 1 | 46 | 2 | 136 | 0 | 136 | 136 |
| 1 | 48 | 1 | 75 | 0 | 75 | 75 |
| 1 | 50 | 7 | 191 | 0 | 191 | 191 |
| 1 | 52 | 5 | 240 | 0 | 240 | 240 |
| 2 | 14 | 18 | 14 | 14 | 1,260 | 1,260 |
| 2 | 16 | 168 | 188 | 126 | 11,928 | 11,928 |
| 2 | 18 | 82 | 242 | 25 | 4,308 | 4,308 |
| 2 | 24 | 1 | 36 | 0 | 36 | 36 |
| 2 | 28 | 1 | 46 | 0 | 46 | 46 |
| 2 | 38 | 1 | 59 | 0 | 59 | 59 |
| 2 | 44 | 1 | 52 | 0 | 52 | 52 |
| 2 | 46 | 1 | 27 | 0 | 27 | 27 |
| 2 | 48 | 2 | 160 | 0 | 160 | 160 |
| 2 | 50 | 2 | 95 | 0 | 95 | 95 |
| 3 | 24 | 288 | 32 | 32 | 53,760 | 53,760 |
| 3 | 26 | 856 | 119 | 78 | 131,860 | 131,860 |
| 3 | 28 | 4 | 37 | 0 | 740 | 740 |
| 3 | 30 | 9 | 96 | 0 | 473 | 473 |
| 3 | 32 | 86 | 313 | 0 | 4,396 | 4,396 |
| 3 | 34 | 205 | 481 | 0 | 7,207 | 7,207 |
| 3 | 36 | 201 | 406 | 0 | 5,676 | 5,676 |
| 3 | 38 | 74 | 126 | 0 | 1,536 | 1,536 |
| 3 | 40 | 1 | 4 | 0 | 16 | 16 |
| 3 | 44 | 6 | 124 | 0 | 238 | 238 |
| 3 | 46 | 5 | 85 | 0 | 144 | 144 |
| 3 | 48 | 2 | 18 | 0 | 18 | 18 |
| 3 | 52 | 26 | 109 | 0 | 2,180 | 2,180 |
| 4 | 24 | 10 | 10 | 0 | 700 | 700 |
| 4 | 26 | 20 | 67 | 0 | 4,690 | 4,690 |
| 4 | 28 | 6,304 | 17 | 4 | 139,510 | 139,510 |
| 4 | 30 | 173,770 | 60 | 50 | 1,781,500 | 1,781,500 |
| 4 | 32 | 393,322 | 372 | 60 | 3,049,970 | 3,049,970 |
| 4 | 34 | 176,659 | 1,635 | 218 | 8,769,184 | 3,082,032 |
| 4 | 36 | 44,180 | 4,976 | 3,430 | 118,969,092 | 37,950,041 |
| 4 | 38 | 2,118 | 1,204 | 0 | 74,123 | 74,123 |
| 4 | 40 | 392 | 485 | 0 | 26,695 | 26,695 |
| 4 | 42 | 2,054 | 268 | 0 | 120,955 | 120,955 |
| 4 | 44 | 486 | 220 | 0 | 8,848 | 8,848 |
| 4 | 46 | 177 | 219 | 0 | 2,028 | 2,028 |
| 4 | 48 | 185 | 140 | 0 | 1,464 | 1,464 |
| 4 | 50 | 138 | 33 | 0 | 2,385 | 2,385 |
| 4 | 52 | 273 | 465 | 0 | 9,055 | 9,055 |
| 4 | 54 | 506 | 534 | 0 | 14,425 | 14,425 |
| 4 | 56 | 521 | 450 | 0 | 9,436 | 9,436 |
| 4 | 58 | 156 | 356 | 0 | 1,310 | 1,310 |
| 4 | 60 | 156 | 519 | 0 | 1,892 | 1,892 |
| 4 | 62 | 88 | 20 | 0 | 572 | 572 |
| 4 | 64 | 11 | 55 | 0 | 55 | 55 |
| 4 | 66 | 2 | 100 | 0 | 100 | 100 |
| 4 | 68 | 2 | 31 | 0 | 31 | 31 |
| 4 | 70 | 2 | 88 | 0 | 88 | 88 |
| 4 | 72 | 1 | 16 | 0 | 16 | 16 |
