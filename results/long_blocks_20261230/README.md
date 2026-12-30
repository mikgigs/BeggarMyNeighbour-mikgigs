# Blocks with few courts and many blanks: 219,393 new cycles, 1,460,190 new equal deals (2026-12-30)

The search for periodic blocks (paper 3) had stopped at 28 blanks for blocks with few courts. Continued to 120 blanks for up to 2 courts besides the
Jack, and 110 / 80 / 56 / 44 for 3 / 4 / 5 / 6, over all 5,401 orders of the courts with one Jack, it gives **56 blocks we did not know** (`new_blocks.txt`), of 37 to 93 cards.

- **A series.** The blocks that hold only one Jack have 3, 9, 21, 45, 93, 189 and 381 cards: each is twice the one before plus 3. Checked by replay,
  not proved for all lengths. The last two are found by the rule, not by the search.
- The largest short hand on these blocks is 24, 25 or 49 cards; no block known before went above 23. So the hands of their cycles are more even.

## Rings with these blocks, all packs, up to 64 cards
| | Full pack | Packs with fewer courts |
|---|---|---|
| new cycles, even sizes | 2,860 (60, 62, 64 cards) | 127,635 |
| **reached from equal deals** | **94** (84 at 62, 10 at 64) | **50,935** |
| **new infinite equal deals** | **600** (560 at 62, 40 at 64) | **1,459,590** |

- 88,898 more new cycles have an odd size. All even ones were played backwards completely.
- The smallest full-pack ring with such a block has 60 cards, so there is nothing new at 52 for the full pack. The 3,074 full-pack rings at 66 cards are not reached.
- 595 pairs of courts and size have their first known equal deals here, 19 of them at 52 cards or fewer (`reached_by_pack.tsv`).

## Checks
- All 1,460,190 deals are different, and all were replayed by two programs written from the rules: `dealck.c` (`results/rings_engines_20261230/`) and `enter.py`
  (`results/rings_reduced_20261230/`), which also checks that the deal enters the cycle it is listed under. No failure.
- The rings up to 64 cards: 1,666,268 built, none ends.

## Files
`NEW_DEALS_FULL_PACK.txt` (600 deals), `new_deals_all_packs.txt.gz` (all deals, by cycle), `new_cycles.txt.gz`, `reached_by_pack.tsv`, `new_blocks.txt`.
Programs: `code/linux/segments/blocks/long_blocks/`. These cycles are not in `cycle_bank/` yet.
