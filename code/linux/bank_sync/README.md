# Cycle bank changes (2026-12-10)

Lists of the cycles added to, or relabelled in, the cycle bank (`results/cycle_bank/`, 9,568,509 cycles after the
rebuild of 2026-12-10), batch by batch. Lines: `key pack n tricks reach`.

- `bank_added_2026-12-10.txt`: 4,680 cycles not in the export of 2026-12-08 (yes 1,782, no 754, unknown 1,504, odd 640).
- `bank_relabelled_2026-12-10.txt`: 13 bank cycles whose label changes from `unknown` (10 no, 3 yes).
- `bank_unknown_to_rewind_2026-12-10.txt`: all 1,841 even-size `unknown` cycles of the rebuilt bank (their complete
  rewinds: `results/bank_unknown_rewinds_20261210/`).

The near-full packs (`growth/sizes/bridge/`, `growth/sizes/jack/`, 8,666,922 cycles) are NOT for the main bank; they
are exported in `results/cycle_bank_bridge/`.

Second batch (2026-12-10):
- `bank_added_2026-12-10b.txt`: 3,826 cycles `key pack n tricks reach deal` (3,810 yes with an equal deal that
  reaches the cycle; 16 full-pack odd-size cycles, deal `-`). The repo export already contains them (9,572,335).
- `generated_candidates_gap1to3_2026-12-10.txt.gz`: 111,116 generated cycles (`results/cycle_bank_generated/`, unknown)
  within 1-3 cards of balance: `key pack n gap` (sizes mostly 20-28); their complete rewinds: `results/generated_rewinds_20261210/`.

Third batch (2026-12-10): `bank_added_2026-12-10c.txt` (72 cycles: 32 yes with deals, 40 full-pack odd) +
`candidates_gap1to3_2026-12-10c.txt` (553 candidates for rewinding). The export also moved the 72,990 reachable generated
cycles (complete rewinds) into the main bank (9,645,397) and set 38,126 no in the generated bank.

Fourth batch (2026-12-10): `bank_added_2026-12-10d.txt` (57 lines: 53 main = 5 yes with deals + 48 full-pack odd;
plus 3 bridge yes with deals, last lines) + `candidates_gap1to3_2026-12-10d.txt` (18 candidates for rewinding). Source: the 110
new segments of the exact list <= 20 blanks combined with the whole pool (1,453 positions, 203 cycles, none in any
bank). The export also moved 160,244 reachable generated cycles into the main bank (9,805,694) and set
1,511,423 no in the generated bank (4,058,225); bridge 8,667,265.

Fifth batch (2026-12-11): labels only, from complete rewinds (`results/bridge_rewinds_20261210/`):
bridge AAAAJJJKKKKQQQQ 759,111 unknown -> yes, 3,579 -> no; the 18 candidates all yes (3 bridge, 15 moved from the
generated bank to the main bank). Main 9,805,709, bridge 8,667,265, generated 4,058,210.
2026-12-28: sixth batch, +123 reachable cycles of the exhaustive reduced-pack deal sets (bank_added_2026-12-28.txt). Main 9,805,832.
2026-12-28: seventh batch, +4 reachable full-pack cycles of pattern 179 (bank_added_2026-12-28b.txt). Main 9,805,836.
2026-12-28: eighth batch, +235,621 full-pack cycles at 54-60 from block rings (results/rings_54_60_20261228/), unknown. Main 10,041,457.
2026-12-28: ninth batch, +7,817 full-pack cycles at 54-64 from rings with 856 more blocks. Main 10,049,274.
2026-12-28: rings in 53 reduced packs, +138,764 cycles at 20-64 (generated bank +138,754 -> 4,196,964; bridge +10 -> 8,667,275), reach unknown (results/rings_reduced_20261228/). All banks 22,913,513.
2026-12-28: tenth batch, +9,965 cycles of 13 packs without Jacks at 22-64 from one-Queen block rings (results/rings_jackfree_20261228/), unknown. Main 10,059,239; all banks 22,923,478.
2026-12-28: eleventh batch, +1,991 cycles at 66-78 (1,983 full pack, 8 packs without Jacks) and generated bank +5,388 (14 reduced packs, 66-78), from rings above 64 (results/rings_66_78_20261228/), unknown. Main 10,061,230; generated 4,202,352; all banks 22,930,857.
2026-12-29: thirteenth batch, +1,750 full-pack cycles at odd sizes 33-41 from pieces with equal crossing sequences (code/linux/segments/crossing/), odd. Main 10,062,981.
2026-12-29: fourteenth batch, +130,414 full-pack cycles at 48-78 from the direct search of pieces (code/linux/segments/crossing/): 2,135 no, 69,782 unknown, 58,497 odd. Main 10,193,395; all banks 23,063,022.
2026-12-30: fifteenth batch, +56 full-pack cycles at 40-43 and 64-72 from the search by order of courts, with their fillings and spacings (batch15_2026-12-30/): 30 yes, 26 odd. Main 10,193,451; all banks 23,063,078.
2026-12-30: 1,260 full-pack ring cycles at 54-62 relabelled yes, 313,943 no (rings_fullpack_rewound_20261230). Sixteenth batch, +249,036 reachable cycles of reduced packs; generated bank +462,166 (reduced_pieces_20261230). Main 10,442,487; generated 4,664,518; all banks 23,774,280.
2026-12-30: seventeenth batch, +80 reachable full-pack cycles at 52-60; generated bank +6,506 (rings_engines_20261230). Main 10,442,567; generated 4,671,024; all banks 23,780,866.
2026-12-30: eighteenth batch, +6,111 reachable cycles of reduced packs; generated bank +201,325 (rings_reduced_20261230). Main 10,448,678; generated 4,872,349; all banks 23,988,302.
2026-12-30: nineteenth batch, +52,208 reachable cycles; generated bank +834,913. Main 10,500,886; generated 5,707,262; all banks 24,875,423.
2026-12-31: twentieth batch, +143,319 full-pack cycles at 47-61 (court_growth_20261231): 4 yes, 74 no, 143,241 odd. Main 10,644,205; all banks 25,018,742.
2026-12-31: twenty-first batch, +342 in the main bank, +225 in the generated bank (rings of the new two-Jack pieces in 22 or more sets of courts, results/two_jack_pieces_20261231/, and 135 full-pack cycles of odd size). Main 10,644,547; generated 5,707,487; all banks 25,019,309.
2027-01-01: twenty-second batch, +51 full-pack cycles (bank_added_2027-01-01.txt): 33 of 12 or 24 tricks at 45-47 and 55-57 cards (results/court_orders_20261230/tricks_12/) and 18 at 33 cards (results/census_odd_33/): 15 yes, 36 odd. Main 10,644,598; all banks 25,019,360.
2027-01-01: twenty-third batch, +476,450 in the main bank, +0 in the generated bank (full pack at odd sizes 35-69: combinations of three known blocks against J-, results/rings_odd_20270101/). Main 11,121,048; generated 5,707,487; all banks 25,495,810.
2027-01-01: twenty-fourth batch, +45,950 full-pack cycles at 35-78 cards (results/neighbours_20270101/): even sizes unknown, the others odd. Main 11,166,998; all banks 25,541,760.
2027-01-01: 19,487 full-pack cycles at 35-70 cards that were in the main bank too are removed from the generated bank; generated 5,688,000.
2027-01-01: twenty-fifth batch, +658 in the main bank, +0 in the generated bank (full pack at 57-69 cards, joined from pieces of known cycles with equal state sequences, results/splice_20270101/). Main 11,167,656; generated 5,688,000; all banks 25,522,931.
2027-01-01: twenty-sixth batch, +4,969 in the main bank, +9 in the generated bank (4,961 of the full pack at 59-78 cards and 17 of packs with fewer courts, same course of play with other numbers of blanks, results/blanks_solved_20270101/). Main 11,172,625; generated 5,688,009; all banks 25,527,909.
2027-01-02: twenty-seventh batch, +878,874 in the main bank, +0 in the generated bank (878,874 of the full pack at 56-78 cards, found by changing known cycles at every position, for every number of tricks, results/every_trick_20270102/). Main 12,051,499; generated 5,688,009; all banks 26,406,783.
2027-01-02: twenty-eighth batch, +2,679 in the main bank, +1,518 in the generated bank (swap games: four Jacks and up to 8 other courts, the players exchange their hands, results/swap_games_20270102/). Main 12,054,178; generated 5,689,527; all banks 26,410,980.
