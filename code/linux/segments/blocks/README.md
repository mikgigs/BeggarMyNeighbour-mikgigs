# Block generator: the census class at 52 exactly (2026-12-11)

Generalised combination theorem. A BLOCK is a word B whose laps (register `J-`, the tape leads) read exactly the cards
of B (one or more lap pieces; a piece may have no Jack, e.g. `-----A`); the block map sends B to B' where the tape
after those laps is B' + `-`. A block is periodic if the map returns to B. Same proof as the segment theorem (a lap
reads only its own block's cards; the won piles go behind the trailing blank): any concatenation of periodic blocks
+ `-` against `J-`, the tape leading, is a cycle. Old segments = one-piece blocks.

Test at 52, full pack (census class, `results/census20_20261208/v20_52_cycles.txt.gz`, 625,686 cycles):
1. `blocks.c` (stdin positions): cut the tape at real lap ends, then into the smallest consecutive periodic blocks:
   all 625,686 decompose, every one into exactly 3 blocks; 18,147 distinct blocks (`blocks52_seen_18147.txt`), 521 of
   them with 2 pieces.
2. `orbit.c`: close the pool under the block map (all forms of each orbit; the phase of a block matters in a
   combination): 20,635 blocks (`blocks52_closed_20635.txt`).
3. `comb.py`: all triples of blocks with 3 J, 4 Q, 4 K, 4 A, 49 cards, both cyclic orders: 3,320,970 positions.
4. `cyckeys` / `keyof.c`: 0 finite, 625,686 distinct cycles = the census list exactly (0 missing, 0 extra).
So within the census class (J0-free) at 52, cycle = combination of three periodic blocks, both ways. The 672
cycles the segment generator missed are blocks with a Jackless piece or at another orbit form.
Limit: the blocks were harvested from the census cycles; an independent block search (as lazyshape for segments)
would make the generator a check of the census instead of an explanation of it.
Build: `gcc -O2 -o blocks blocks.c` (includes nothing else), `gcc -O2 -o orbit orbit.c`, `gcc -O2 -fopenmp -o keyof keyof.c`.

## Independent block search (2026-12-11): verified, but not scalable to 52
`bsearch_simple.c` / `bsearch_lazy.c` (`LMAX BMAX JMAX`): lazy depth-first lap simulation over the tape cards
(register `J-`); every lap end is a candidate block, kept if periodic under the block map. No learned cuts.
The lazy version keeps Q/K/A rank-blind (open court, penalty lower bound, rank fixed only when a payment reaches
the bound) and fills the open courts at each lap end.
- Check: identical block sets simple vs lazy at 10 / 12 / 14 cards (73 / 3,679 / 15,121); up to 14 cards it finds
  every real segment of the exact lists (12,768) and every block of the 52 pool; plus 2,353 blocks that are not
  segments (mostly 2 Jacks).
- Timings, one thread, courts free, by blanks: 4: 0.02 s (710 blocks), 6: 3.2 s (9,717), 8: 137 s (128,920;
  `periodic_blocks_b8_128920.txt.gz`, `period block`). x43 per +2 blanks: 10 ~1.5 h, 12 ~3 days, 16 ~years.
  The cost is the fillings (446 M at 8 blanks), not the game play; the fix would be a symbolic (rank-blind)
  periodicity check before filling, as lazyshape does for segments - not built.
- Value: blocks with <= B blanks cover the full pack's block-type cycles only up to 18 + B cards (16 blanks -> 34),
  and greedy single laps / anchor kinds are not blocks. So this route cannot check the 52 count; the census
  without J0CUT is the route that covers everything. Search stopped here.

## Burnside count of the 52 class (2026-12-11): a restatement, not a new check
Step rule (from the block theorem: a lap reads only its own block, won cards go behind the trailing blank): one round
on tape x.y.z + `-` against `J-` gives y.z.T(x) + `-`. So class cycles at 52 = orbits of this step on rings of 3
periodic blocks. `per.c` (stdin blocks -> `block period T(block)`; `blocks52_closed_period_T.txt.gz`): T permutes the
20,635-block pool; periods only 1 (168), 2 (296), 3 (7,383), 4 (452), 6 (10,872), 12 (1,464) - all divide 12 (observed,
not explained). With F_d = generating function (by J, Q, K, A, cards) of blocks whose period divides d, Burnside over
the step group (order 36; steps not divisible by 3 fix nothing, since 4 Q cannot split in 3 equal blocks):
  cycles = (1/36) * sum_{m=0..11} [J^3 Q^4 K^4 A^4 x^49] F_gcd(m,12)^3
Fixed triples by d: 1: 204, 2: 4,860, 3: 1,290,804, 4: 10,224, 6: 9,949,194, 12: 9,962,910 -> 625,686 (`gf.py`, 2 s).
CAVEAT: the pool was harvested from the census, and comb.py already rebuilt the same cycles, so the match is close to
automatic. It confirms the step rule and the bookkeeping (no double counting), NOT completeness of the census. It is a
compact statement of the 52 class result for paper 3, not a proof that nothing is missing.
`meas.c`: register and pile sizes during laps (register up to 23 cards, pile up to 26): a lap needs an unbounded queue,
so blocks are not a regular (finite-automaton) language; the transfer-matrix route was dropped.
Build: `gcc -O2 -o per per.c`, `gcc -O2 -o meas meas.c`; `python3 gf.py <(zcat blocks52_closed_period_T.txt.gz)`.
