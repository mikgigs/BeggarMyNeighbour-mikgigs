# Results

All deals are written `P/Q`: hand of the player who moves first, then the other hand, top card first. `-` is a blank (a
non-court card); `J`, `Q`, `K`, `A` are courts with penalties 1, 2, 3, 4.

| Path | Contents |
|---|---|
| `decks/cN_nZZ.txt.gz` | infinite decks with N copies of each court and ZZ cards. Columns: `courts size score deck source_file` |
| `ALL_PACKS.txt` | every pack and size with a known cycle: number of cycles, how many are reached from equal deals, one example |
| `rings_reduced_20261230/` | `NEW_DEALS_REDUCED.txt`: 163,556 infinite equal deals of packs with other courts, by pack |
| `two_jack_reduced_20261230/` | `NEW_DEALS_TWO_JACK.txt`: 22,770 infinite equal deals of packs with fewer courts, from the two-Jack piece |
| `long_blocks_20261230/` | `NEW_DEALS_FULL_PACK.txt`: 600 infinite equal deals of the full pack at 62 and 64 cards; `new_deals_all_packs.txt.gz`: 1,460,190 deals of 205 sets of courts |
| `court_orders_20261230/tricks_12/` | 33 new cycles of the full pack at 45 to 47 and 55 to 57 cards, and 1,130 infinite equal deals at 46 and 56 cards |
| `census_odd_27/`, `census_odd_29/`, `census_odd_31/`, `census_odd_33/` | the full pack with 27 cards (complete, 10 cycles), 29 cards (complete, 49,968 cycles), 31 cards (complete, 410,696 cycles) and 33 cards (18 new cycles) |
| `every_trick_20270102/` | 878,874 new cycles of the full pack at 56 to 78 cards, from changes of known cycles for every number of tricks; nothing new at 52 cards |
| `blanks_solved_20270101/` | 4,961 new cycles of the full pack at 59 to 78 cards, 17 of packs with fewer courts with 196 equal deals, 48 new blocks with two Jacks |
| `splice_20270101/` | 658 new cycles of the full pack at 57 to 69 cards, joined from known cycles |
| `neighbours_20270101/` | 26,463 new cycles of the full pack at 35 to 78 cards, neighbours of the known ones |
| `court_growth_20261231/` | `NEW_DEALS_FULL_PACK_52_54.txt`: 348 infinite equal deals of the full pack at 52 and 54 cards; 143,319 new cycles at 47 to 61 cards |
| `two_jack_pieces_20261231/` | `NEW_DEALS_REDUCED.txt`: 7,438 infinite equal deals of 22 packs with fewer courts; `pieces.txt`: new pieces with two and three Jacks |
| `pooled_pieces_20261230/` | 165,771 cycles of the full pack at 53 to 78 cards, no equal deals known |
| `rings_engines_20261230/` | `NEW_DEALS.txt`: 1,766 infinite equal deals of the full pack at 52 to 60 cards, by cycle |
| `standard_pack/` | `deals_52_all.txt`, the 9,055 infinite equal deals; `deals_cycle_A.txt` to `deals_cycle_G.txt` (G: the two 81-trick cycles of 31 December 2026, `court_growth_20261231/`; F: the twelve 56-trick cycles of December 2026; E: the six-trick cycle of C. D. Long, 2026, in `long_six_trick_20261229/`); `deals_cycle_F.txt`, the 768 deals of the 12 two-Jack cycles (`rings_engines_20261230/`) |
| `cycles/` | cycles mined from the known decks |
| `words/` | block words of known cycles (`code/gpu_bmn/plan/mol8.txt` and `mol10.txt` are the solver dictionaries) |
| `reduced_packs/` | infinite deals for packs with fewer court ranks |
| `longest_games/` | the 100,000 longest finite games found: `turns tricks deck` |
| `ak_families/` | tests of whether swapping Kings and Aces preserves infiniteness |
| `reachability/`, `prefix_pruning/` | backward-play data and pruning measurements |

The decks are split and compressed to stay under GitHub's file size limit. To rebuild the single master list that the
programs read:

```
bash results/rebuild_master.sh
```

The list holds 17,496,657 decks (2026-11-23: +52,451 full-pack deals, source `bank_linux_20261123`); 17,444,206 on 2026-11-20 and 4,696,724 on 2026-11-11. The independent
replay (`code/gpu_bmn/plan/indep_replay.py`) covers the 2026-11-11 list; decks added since then have been checked by the
project's own replay at merge, not yet by the independent program. Some sizes list only part of a family, so a file's line count is not the
total known for that size; `docs/known_counts.md` has the counts.
