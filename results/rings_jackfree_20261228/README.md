# Rings in packs without Jacks: the Queen takes the Jack's role (2026-12-28)

**Observation.** In the bank's packs without Jacks, 9,198 of the 9,748 even-size cycles have the short hand `Q--`: a Queen
followed by its two-card penalty, as `J-` is a Jack followed by one blank. Cut at their census start into one-Queen
blocks (each ending in Q) plus the tail `--`, 9,102 of them (99 %) are rings of blocks that are strictly periodic under
the block map with register `Q--` and tail `--` (`code/linux/segments/blocks/rings/wtstrict.c`: register W, tail T).
So the block construction of paper 3 carries over with Q in place of J, `Q--` in place of `J-` and `--` in place of
the trailing blank. This is an observation; it has not been proved here.

**Blocks.** `qsearch.c BMAX CMAX` tests every block of blanks and K/A courts followed by one Q. `qsearch 24 8` (at most
24 blanks, 8 K/A courts, 3.6e9 blocks, 7.5 min) gives 4,313 strict blocks
(`code/linux/segments/blocks/rings/blocks_q_b24_c8.txt.gz`). They include 1,342 of the 1,344 strict blocks cut from bank
cycles; the 2 others have 28 blanks.

**Rings.** `ringpack.py PACK N count|x blocks_q_b24_c8` builds, for a pack without Jacks, (Queens - 1) one-Queen
blocks + `--` / `Q--`. The 18 packs without Jacks (A and K absent or with 3 or 4 copies, 3 or 4 Queens) at even sizes
12-64 give 269,148 positions (`ring_positions.txt`). All of them cycle (0 finite), giving 19,061 distinct cycles
(`code/linux/cyckeys.c`).
- 9,096 are bank cycles. That is every even-size `Q--` bank cycle with strict blocks except 6, whose blocks have more
  than 24 blanks.
- **9,965 are new** (in none of the banks), in 13 packs. Each key replays into its own cycle.
- They went to the main bank, the bank of these packs (tenth batch), with reach `unknown`. None lies in a pack and
  size whose deals were searched exhaustively.

| n | 22-28 | 30 | 32 | 34 | 36 | 38 | 40 | 42-46 | 48 | 50 | 52 | 54-64 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| new | 112 | 549 | 1,065 | 1,049 | 840 | 1,030 | 861 | 804 | 2,118 | 1,113 | 344 | 80 |

By pack: `AAAAKKKQQQQ` 2,258, `AAAKKKKQQQQ` 2,162, `AAAAKKKKQQQ` 2,002, `AAAAKKKKQQQQ` 1,524, `AAAKKKQQQQ` 886,
`AAAAKKKQQQ` 553, `AAAKKKKQQQ` 521, and 59 in 6 packs with two ranks.

`new_cycles.txt.gz`: `key pack n tricks reach`.
