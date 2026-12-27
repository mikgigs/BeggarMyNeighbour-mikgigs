# Paper 3 notes: the tape / segment construction (kept for later; 2026-12-10)

Plan of three papers, each more general than the one before:
1. the AMM submission;
2. the grammar generator: patterns and skeletons;
3. the tape construction: segments, anchors (this file).

## Established
- Combination theorem: long hand = j-1 periodic Jack-ended segments + `-`, short hand `J-`, long hand to move
  -> always a cycle, for any pack with j Jacks (standard or not).
- Exact periodic segment lists (lazyshape): <= 14 blanks 24,103; <= 16 blanks 29,498; <= 20 blanks 32,338.
- Full pack at even sizes: everything the J- generator builds is already in the census (cross-check of papers 2 and 3).
- Generator recall below 28 cards: 331 of 561 census cycles (misses: short hand holding courts; missing segments).

## New 2026-12-10: anchors (full pack, 36-42, bank)
- 1,952,511 full-pack cycles at 36-42; 22,148 have smallest hand m0 >= 3 (m0 = 3, 4, 5, 9, 17).
- The smallest hand is ALWAYS the non-mover and ends in `J-`: the anchor. Examples: `AJ-`, `Q-J-` (m0 3/4),
  `J--J-` (5), `A-J--K-J-`, `K-Q-J--J-` (9), `A-Q-J--A-K-K-Q-J-` (17).
- At each anchor visit the long hand = J-ended pieces + `-` (18,377 of 22,148 cut cleanly); the anchor itself has
  the same form (`J--J-` = `J` `--J` `-`). Picture: both hands = J-ended pieces + `-`; `J-` is the simplest anchor.
- Pieces are anchor-specific: 10 of 15,547 are in the J- segment pool. 18,276 of 18,284 pieces are a cycle alone
  with their anchor (periodic w.r.t. the anchor).
- Free combination FAILS in general: random same-anchor pairs of periodic pieces -> 895 of 8,546 cycles (~10%).
  Exceptions: short anchors `AJ-`, `A-J-`, `KJ-`, `K-J-` ~80-100%; long anchors 0-35%.

## Open (to close for the paper)
1. Combination rule for general anchors (which pieces fit together); start with the short anchors.
2. Recall: J- plus anchor forms must give all 561 census cycles below 28 -> "contains paper 2" as a result.
3. Census m0 >= 3 from 44 up = ground truth for 1 and 2 at the sizes that matter.

Tools (scratch, to be moved into the repo when used): minhand.c (smallest hand + words per cycle), pieces.c (cut the
tape at anchor visits), iscyc.c (is `tape / anchor` a cycle).

## Coverage of the combination theorem in small real packs (2026-12-11)
Bank, all real packs (3 or 4 of each court present, with Jacks), even sizes < 28: 36,338 cycles.
| Kind | Cycles | Share | Generator |
|---|---|---|---|
| `J-` kind, every piece a VALID segment | 34,874 | 96.0% | built (theorem) |
| `J-` kind, a lap reads past a Jack boundary (second regime) | 1,228 | 3.4% | not built: pieces are not valid segments |
| anchor kind (m0 >= 3, ends `J-`) | 118 | 0.3% | not built |
| other (smallest hand ends `Q--`, `K---`, ...) | 118 | 0.3% | not built |
(At 52, full pack, J0-free class: 672 of 625,686 not built - second regime / role swaps, per the README; not split further.) The exact segment list is complete: the 829 harvested
pieces not in the pool are not valid segments (430 still cycle alone with `J-`, via laps that read the trailing blank);
`lazyshape find 24 P` with P = 4, 8, 12 gives the same 8,218 segments, so PMAX = 4 is not a hidden cut at 24.
Open problem for paper 3: the second regime (laps crossing a Jack boundary) together with the anchors.
Tool: `anchors/hcyc.c` (per cycle: the segments at the first `J-` boundary).

## The second regime is not "multi-Jack segments" (2026-12-11)
Tested on the 1,228 small-pack `J-` cycles with a non-valid piece (`anchors/lapcut.c`: cut the long hand at the real
ends of laps, register `J-`; on ordinary cycles it gives back valid one-Jack segments, 1,006 of 1,006 pieces).
List: `anchors/second_regime_small_1228.txt` (`key | pieces | rest | V/X + Jacks per piece`).
- 1,206 of 1,228 are ONE single lap that reads the whole long hand (both Jacks and the final blank); 13 have two pieces
  whose second lap reads to the end; 9 others.
- These laps are GREEDY: with one more blank after the long hand, the lap reads it too (all 1,206). A piece like
  `--A-J` never stops at its Jack (`--A-J-` reads 6 cards, `--A-J--` 7).
So the guess "allow several Jacks per segment and the theorem still holds" is wrong for them: they close a cycle only
because the long hand ends exactly where the lap stops; they cannot sit in the middle of a combination.
Picture for the paper: combinable segments (theorem, 96% of small real-pack cycles) + indivisible cycles (one whole
greedy lap, or the anchor kinds). The indivisible ones must be found directly, e.g. by searching long hands whose single
lap against `J-` reads exactly the whole hand (much smaller than a census; not built yet).

## The 672 class cycles at 52 not built by the generator: pieces SPLIT and MERGE (2026-12-11)
`anchors/lapcut.c` on `census52_not_from_segments_672.txt` (list: `anchors/census52_672_lapcut.txt`): all 672 are the
`J-` kind (m0 = 2), and every one cuts into VALID lap pieces (no greedy lap, no anchor). They are not built because a
piece is not periodic on its own: a lap's output is read as two pieces, and two pieces later merge back. Example:
the lap of `--A-----J` outputs `-----A--J`, which the next laps read as `-----A` (a valid piece WITHOUT a Jack: its
lap with `J-` reads exactly 6 cards) + `--J`. Piece counts along the cycle change 3 <-> 4 (patterns V1V1V1,
V1V0V1V1, V1V1V0V1, V0V1V1V1). 420 cycles contain `-----A`, 214 contain `--A-----J` (the one one-Jack piece not in the
pool), 38 have all pieces in the pool but split along the way.
Generalised theorem (to state and test): the proof only uses "a lap reads exactly the front piece". Call a word B a
BLOCK if its laps (register `J-`) read exactly B (several pieces, any Jack counts, Jackless allowed) and B returns to
itself under "lap-read B, output the won piles". Then any concatenation of periodic blocks + `-` is a cycle (same
proof). Old segments = one-piece blocks. Expected: at 52 the blocks build all 625,686 class cycles.

## Block theorem reproduces the census class at 52 exactly (2026-12-11) - see `blocks/README.md`
Every one of the 625,686 class cycles at 52 = 3 periodic blocks; all 3,320,970 full-pack triples of the closed pool
(20,635 blocks) are cycles; distinct cycles = the census list, 0 missing, 0 extra.

## Burnside form of the 52 class count (2026-12-11) - see `blocks/README.md`
Step x.y.z -> y.z.T(x); 625,686 = (1/36) sum_{m<12} [weight] F_gcd(m,12)^3. Block periods all divide 12 (observed).
Restatement only (pool from the census): not evidence of completeness. Blocks are not finite-state (register up to 23
cards), so no automaton / transfer-matrix generator.

## Block-theorem coverage of the small set (2026-12-15)
The 36,338-cycle set above is t2/p34keys (banks: cycle_bank + bridge + generated; every court rank 0, 3 or 4 cards,
at least two ranks present, even sizes < 28) - it includes 115 cycles of packs WITHOUT Jacks (earlier "with Jacks" was
wrong). `blocks/blocks.c` (cut the long hand at lap ends, register `J-`):
| result | cycles |
|---|---|
| tape = periodic blocks (built by the block theorem) | 34,877 (96.0%) |
| cut, but a part is not periodic | 2 |
| no lap end inside the tape (NOCUT) | 1,223 |
| no visit of `J-` | 236 (= 118 anchors + 118 other) |
34,877 = the 34,874 segment-built + 3 second-regime cycles with a two-lap block (e.g. `-----A--J--A-AJ-/J-` =
`-----A--J` `--A-AJ` `-`). The 1,225 misses with a `J-` visit are exactly the other 1,225 second-regime cycles.
