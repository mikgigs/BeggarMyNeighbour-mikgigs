# Cycle bank (export of 2026-11-20)

Every known cycle, reachable or not: 9,510,791 distinct cycles, all packs and sizes (rebuild of 2026-11-23 with the labels of all complete rewinds). They come from
`gpu_bmn/plan/cycle_bank.jsonl` and `cycle_bank_inbox.jsonl`, merged by `code/gpu_bmn/plan/export_cycle_bank.py`.

| File | Contents |
|---|---|
| `bank_00.txt.gz` … `bank_06.txt.gz` | one cycle per line, sorted by size, pack, key; `INDEX.txt` gives the size range of each part |
| `unreachable52_check_missing.txt` | the 317 cycles of `code/linux/skeletons/unreachable_closure_cycles_52.txt` that are NOT in this bank |

Columns: `key pack n tricks reach`.

- `key`: the smallest position on the cycle, with the hand of the player to move first: `P/Q`, top card first, `-` = blank.
  Two positions on the same cycle give the same key.
- `pack`: the courts, sorted (`AAAAJJJJKKKKQQQQ` = full pack, 4 each).
- `n`: the number of cards.
- `tricks`: tricks per period; `-` if the cycle is only known from the inbox.
- `reach`: `yes` = an equal deal leads into it; `no` = rewind complete, no equal deal; `odd` = odd size; `unknown` =
  not yet rewound completely.

Rebuilt 2026-11-23: every complete rewind is now a bank label (full pack at 52: 258 yes, 623,483 no, 340 unknown). Earlier, re-exported 2026-11-20: 12,739 reach labels that were `unknown` in the bank are set from complete rewinds recorded
in other files (gap proofs, closure runs, rewind runs): 12,277 become `no`, 462 become `yes` (all at sizes that already
had deals, none at 52).

16 cycles have more than 52 cards (literature and test entries); they are kept, not searched.

2026-12-08: +282 full-pack cycles (42: 46 no; 44: 6 yes, 51 no; 46: 8 yes, 101 no; 48: 65 no; 50: 5 no), all with complete rewinds; list in `results/census20_20261208/bank_added_20261208.txt`.

## Rebuild 2026-12-10: 9,568,509 cycles (+4,680, 13 relabelled)

Every position string in the repo (`results/`, `code/` and working notes, plain and gzip files, bank excluded: 60.8 M
distinct strings) was played to its cycle and named by the bank key (`code/linux/cyckeys.c`). Cycles not in
the export of 2026-12-08 were added, with reach labels from proof only:
- `yes`: an equal deal found anywhere in the repo leads into it (46.8 M equal deals played), or a complete rewind
  found deals;
- `no`: a complete rewind found none (`rewinds_*.txt`, `closure2_rewind_done.txt`, `v20k_*_not_in_bank_unreachable`,
  `unreachable_closure_cycles_52.txt`, `fill_rewind/reach.txt`), or every equal deal of that pack and size was
  enumerated (`results/reduced_packs/results_subsets.tsv`) and none reaches it;
- `odd`: odd size; `unknown`: otherwise. Old labels were only changed from `unknown`; 0 conflicts.

Added (list: `code/linux/bank_sync/bank_added_2026-12-10.txt`):

| source | yes | no | unknown | odd |
|---|---|---|---|---|
| full pack, smallest hand >= 3 at 36-42 (`census20_20261208/m0ge3_*`, with deals) | 1,782 | | | |
| full pack, KPAT census 44-52 (`v20k_*_not_in_bank_unreachable`, complete rewinds) | | 150 | | |
| recombined periodic segments, smaller packs (`results/segments_recombined_20261210/`) | | 36 | 438 | 571 |
| other repo files (smaller packs; the 69 odd include 48 full-pack cycles at odd sizes) | | 568 | 1,066 | 69 |

Relabelled: 10 `unknown` -> `no`, 3 -> `yes` (`bank_sync/bank_relabelled_2026-12-10.txt`). Full pack 52: 258 yes,
625,428 no, 0 unknown. Even-size `unknown` cycles: 1,841 (`bank_sync/bank_unknown_to_rewind_2026-12-10.txt`).

NOT in this bank: 8,666,922 cycles of near-full packs (one court changed to another rank, `growth/sizes/bridge/`;
one Jack removed, `growth/sizes/jack/`) - they have their own export, `results/cycle_bank_bridge/`.

## Checking cycles against the bank

```
python code/gpu_bmn/plan/check_bank.py POSITIONS.txt OUT_PREFIX
```

`POSITIONS.txt` has one position `P/Q` per line, P to move. Extra columns and `#` lines are ignored.

The checker plays each position to its cycle, names the cycle by the bank key and looks it up. It writes
`OUT_PREFIX_missing.txt` (cycles not in the bank) and `OUT_PREFIX_found.txt` (with the bank's reach label).

On the 8,074 unreachable 52-card cycles of the free-court closure, it takes 3 s and finds 7,757 in the bank (all still
`unknown`; their complete rewinds make them `no`) and 317 missing: 234 of 41 tricks and 83 of 82 tricks.

## Second batch 2026-12-10: 9,572,335 cycles (+3,826)
The 1,841 unknown of the rebuild above (9,568,509) were rewound completely (704 yes, 1,137 no,
`results/bank_unknown_rewinds_20261210/`). Added on top, from the segment generator
(`results/segments_recombined_20261210/README.md`): **3,810 reachable cycles of reduced packs** (yes: each has an equal
position on the cycle; that deal played from the start reaches it, 3,810 / 3,810; deals in
`code/linux/bank_sync/bank_added_2026-12-10b.txt`) and 16 full-pack cycles at odd sizes 39/45/51 (odd).
Labels now: yes 816,959; no 4,174,276; odd 4,580,537; unknown 563 (all at odd sizes).
Other banks: near-full packs `results/cycle_bank_bridge/` (8,666,922); generated cycles `results/cycle_bank_generated/`
(4,289,845).

## Third batch 2026-12-10: 9,645,397 cycles (+73,062)
- 72,990 reachable generated cycles: complete rewinds of the 111,116 near-balanced generated candidates
  (`results/generated_rewinds_20261210/`, 2,816,255 deals, plain-sim checked), moved here from the generated bank.
- 72 from longer segments (`results/segments_recombined_20261210/README.md`, third run): 32 reachable (deals in
  `code/linux/bank_sync/bank_added_2026-12-10c.txt`), 40 full-pack cycles at odd sizes.
Labels: yes 889,981; no 4,174,276; odd 4,580,577; unknown 563. Generated bank: 4,218,353 (38,126 set no from the
rewinds); bridge bank: 8,667,231.

## Sixth batch 2026-12-28: 9,805,832 cycles (+123)
The 76 exhaustive reduced-pack deal sets (`results/brute_exact_20261223/`: three court ranks, 3 or 4 copies each, every
equal deal enumerated; cycles in `results/brute_analysis_20261228/`): 258,918 infinite deals, 2,825 distinct cycles
(keys rechecked with `code/linux/cyckeys.c`: identical).
- 2,702 were in the bank, all `yes`; 123 are new, added as `yes` (deals in `code/linux/bank_sync/bank_added_2026-12-28.txt`,
  each replayed into its cycle). Most are at 28 cards, 4 copies each (J K A 31, J Q A 31, J Q K 20).
- The 6,790 bank cycles of those packs and sizes that no deal reaches were already `no`: no label changes, 0 conflicts.
Labels: yes 1,050,368; no 4,174,276; odd 4,580,625; unknown 563.

## Seventh batch 2026-12-28: 9,805,836 cycles (+4)
The 4 full-pack cycles of the second Jack family (pattern 179 in the new frame 32 of paper 2; `results/new_frame_20261225/`,
576 equal deals at 34 and 36 cards) were never exported to the bank. Added as `yes` (one deal each in
`code/linux/bank_sync/bank_added_2026-12-28b.txt`, keys and tricks from `code/linux/cyckeys.c`): 2 cycles at 34, 2 at 36,
84 tricks each.

## Eighth batch 2026-12-28: 10,041,457 cycles (+235,621)
235,621 full-pack cycles at 54-60 cards (54: 204,879; 56: 28,558; 58: 1,884; 60: 300) from rings of three periodic
blocks (block theorem of paper 3; census-free block lists): `results/rings_54_64_20261228/` (README there). Each played
into its cycle and named by `code/linux/cyckeys.c`. Reach `unknown` until the rewinds are done. The same construction at
28-52 gives only bank cycles (0 new; the whole bank at 30, 32 and 52).

## Ninth batch 2026-12-28: 10,049,274 cycles (+7,817)
The ring construction with 856 more strict blocks (cut from census cycles at 34-50 that the first rings missed):
+7,817 full-pack cycles at 54-64 (`results/rings_54_64_20261228/`, 243,438 in all at 54-64), reach `unknown`. With these
blocks the rings give every full-pack bank cycle at 44-52, one for one.

## Tenth batch 2026-12-28: 10,059,239 cycles (+9,965)
9,965 cycles of 13 packs without Jacks at 22-64 cards, from rings of one-Queen periodic blocks against `Q--` (the Queen
takes the Jack's role): `results/rings_jackfree_20261228/` (README there). Each one was played into its cycle and named
by `code/linux/cyckeys.c`. Reach `unknown`.

## Eleventh batch 2026-12-28: 10,061,230 cycles (+1,991)
1,983 full-pack cycles at 66-78 cards and 8 cycles of packs without Jacks at 66-68, from rings of periodic blocks above
64 cards (`results/rings_66_78_20261228/`, README there). The full-pack rings end at 78 cards with the known blocks.
Reach `unknown`.

## Thirteenth batch 2026-12-29: 10,062,981 cycles (+1,750)
1,750 full-pack cycles at odd sizes (33: 14; 35: 682; 37: 828; 39: 202; 41: 24), joined from pieces of known cycles with
equal crossing sequences (`code/linux/segments/crossing/`, README there). Each one was played into its cycle and named by
`code/linux/cyckeys.c`. Reach `odd`. List: `code/linux/bank_sync/bank_added_2026-12-29.txt`.

## Fourteenth batch 2026-12-29: 10,193,395 cycles (+130,414)
130,414 full-pack cycles at 48-78 cards (52: 48) from the direct search of pieces at constant crossing states, smallest hand
`Q--`, `J-` (not rings) or `-J-`: `code/linux/segments/crossing/` (README there). Each one was played into its cycle and named by
`code/linux/cyckeys.c`. Reach `no` for the 2,135 even ones up to 60 cards (complete rewinds), `unknown` above, `odd` at odd sizes.

## Fifteenth batch 2026-12-30: 10,193,451 cycles (+56)
56 full-pack cycles: 12 from the search by order of courts (method of C. D. Long) and the other fillings and spacings of their
skeletons. 44 at 40-43 cards, 12 at 64-72. Reach `yes` for the 30 even ones (1,710 equal deals), `odd` for the others. List, deals
and programs: `code/linux/bank_sync/batch15_2026-12-30/`.

## Sixteenth batch 2026-12-30: 10,442,487 cycles (+249,036)
249,036 reachable cycles of 171 reduced packs at 10-52 cards, from loop pieces at constant states other than `-:-J`; the 462,166 others of
that search are in the generated bank. `results/reduced_pieces_20261230/`.

## Seventeenth batch 2026-12-30: 10,442,567 cycles (+80)
80 reachable full-pack cycles: 12 at 52 cards from a piece with two Jacks, 68 at 54-60 from new pieces. 1,766 equal deals; the 6,506 others of that search
are in the generated bank. `results/rings_engines_20261230/`.

## Eighteenth batch 2026-12-30: 10,448,678 cycles (+6,111)
6,111 reachable cycles of reduced packs at 18-40 cards, 163,556 equal deals. `results/rings_reduced_20261230/`.

## Nineteenth batch 2026-12-30: 10,500,886 cycles (+52,208)
52,208 reachable cycles, 102 of them of the full pack at 54-64 cards. `results/long_blocks_20261230/`, `results/two_jack_reduced_20261230/`.

## Twentieth batch 2026-12-31: 10,644,205 cycles (+143,319)
Full pack, 47-61 cards; 4 reachable (2 at 52, 2 at 54), 74 at 56 cards not reachable, 143,241 of odd size. `results/court_growth_20261231/`.

## 2026-12-31, twenty-first batch: 10,644,547 cycles (+342)
rings of the new two-Jack pieces in 22 or more sets of courts, results/two_jack_pieces_20261231/, and 135 full-pack cycles of odd size.

## 2027-01-01, twenty-second batch: 10,644,598 cycles (+51)
Full pack: 33 cycles of 12 or 24 tricks at 45-47 and 55-57 cards, 15 of them reached (`results/court_orders_20261230/tricks_12/`), and 18 at 33 cards (`results/census_odd_33/`).

## 2027-01-01, twenty-third batch: 11,121,048 cycles (+476,450)
full pack at odd sizes 35-69: combinations of three known blocks against J-, results/rings_odd_20270101/.

## 2027-01-01, twenty-fourth batch: 11,166,998 cycles (+45,950)
Full pack, 35-78 cards, neighbours of the known cycles (`results/neighbours_20270101/`).

## 2027-01-01, twenty-fifth batch: 11,167,656 cycles (+658)
full pack at 57-69 cards, joined from pieces of known cycles with equal state sequences, results/splice_20270101/.

12,484 cycles of the twenty-fourth batch now have the label `no`: they were rewound completely earlier, when they were entered in the generated bank.

## 2027-01-01, twenty-sixth batch: 11,172,625 cycles (+4,969)
4,961 of the full pack at 59-78 cards and 17 of packs with fewer courts, same course of play with other numbers of blanks, results/blanks_solved_20270101/.

## 2027-01-02, twenty-seventh batch: 12,051,499 cycles (+878,874)
878,874 of the full pack at 56-78 cards, found by changing known cycles at every position, for every number of tricks, results/every_trick_20270102/.

2027-01-02: 282 labels changed from `unknown` to `yes`: these cycles contain a position with equal hands, so an equal deal is on the cycle itself.

## 2027-01-02, twenty-eighth batch: 12,054,178 cycles (+2,679)
swap games: four Jacks and up to 8 other courts, the players exchange their hands, results/swap_games_20270102/.
