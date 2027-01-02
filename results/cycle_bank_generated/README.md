# Bank of generated cycles (2026-12-10)

4,289,845 cycles made by the segment generator (segment combination theorem, `code/linux/segments/README.md`):
periodic segments recombined into the 333 packs with 2-4 Jacks (each court rank <= 4, not the full pack), sizes <= 52,
that are in neither the main bank (`results/cycle_bank/`) nor the near-full-pack bank (`results/cycle_bank_bridge/`).
Details: `results/segments_recombined_20261210/README.md`. Kept apart so the main bank keeps its packs; the 3,810
generated cycles proved reachable went into the main bank instead.

Same format as the main bank: `key pack n tricks reach`, sorted by size, pack, key; `INDEX.txt` gives the parts.
Labels: odd 2,507,698; no 21 (every equal deal of that pack and size enumerated, `results/reduced_packs/`);
unknown 1,782,126. Of the unknown, 111,116 are within 1-3 cards of balance (likely reachable; rewind list
`code/linux/bank_sync/generated_candidates_gap1to3_2026-12-10.txt.gz`). Regenerate: `recomb_all_packs.py` there
(about 1 min to generate + 1 min to play on 4 threads).

## 2026-12-28: 4,196,964 cycles (+138,754)
+138,754 cycles of 41 reduced packs (3 or 4 Jacks; each other rank absent or with 3 or 4 copies) at 20-64 cards, from
rings of strict periodic blocks (block theorem of paper 3): `results/rings_reduced_20261228/` (README there). Each one
was played into its cycle and named by `code/linux/cyckeys.c`. Reach `unknown`. This bank now has sizes up to 64.

## 2026-12-28: 4,202,352 cycles (+5,388)
+5,388 cycles of 14 reduced packs at 66-78 cards from rings of periodic blocks (`results/rings_66_78_20261228/`).
Reach `unknown`. This bank now has sizes up to 78.

## 2026-12-30: 4,664,518 cycles (+462,166)
+462,166 cycles of reduced packs at 9-52 cards from loop pieces (`results/reduced_pieces_20261230/`): 355,916 `odd`, 106,250 `no`.

## 2026-12-30: 4,671,024 cycles (+6,506)
+6,506 full-pack cycles from new loop pieces (`results/rings_engines_20261230/`): 6,442 `odd`, 64 `no`.

## 2026-12-30: 4,872,349 cycles (+201,325)
+201,325 cycles of reduced packs at 18-40 cards (`results/rings_reduced_20261230/`): 110,290 `odd`, 91,035 `no`.

## 2026-12-30: 5,707,262 cycles (+834,913)
+834,913 cycles, 170,946 `odd`, 663,967 `no` (`results/long_blocks_20261230/`, `results/pooled_pieces_20261230/`, `results/two_jack_reduced_20261230/`).

## 2026-12-31, twenty-first batch: 5,707,487 cycles (+225)
rings of the new two-Jack pieces in 22 or more sets of courts, results/two_jack_pieces_20261231/, and 135 full-pack cycles of odd size.

## 2027-01-01, correction: 5,688,000 cycles
2027-01-01: 19,487 full-pack cycles at 35-70 cards that were in the main bank too are removed from the generated bank; generated 5,688,000.

## 2027-01-01, twenty-sixth batch: 5,688,009 cycles (+9)
4,961 of the full pack at 59-78 cards and 17 of packs with fewer courts, same course of play with other numbers of blanks, results/blanks_solved_20270101/.

## 2027-01-02, twenty-eighth batch: 5,689,527 cycles (+1,518)
swap games: four Jacks and up to 8 other courts, the players exchange their hands, results/swap_games_20270102/.
