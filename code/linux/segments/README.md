# Class cycles = three independent Jack segments (2026-12-09)

Class = full pack, smallest hand 2, no Jack answered at once by a court (the census class).

## Register and tape
At every trick boundary the short hand (register) is one of a small closed set (`regstate.c`): 545 distinct contents at
52, 0 new vs smaller sizes; top 10 = 84%: `J-` 24.7%, `--J-` 24.8%, `-----J-` 8.4%, `-----------J-` 8.0%,
`--Q-J-` / `--K-J-` / `--A-J-` 5.5% each, then `--C-C-C-J-` forms. Pattern: `J-` or (2 mod 3 blanks)(court -)*`J-`.
Main loop (`regmove.c`): `J-` (tape leads) -> `--J-` -> `-----J-` -> `-----------J-` -> the tape plays a Jack, wins
the pile, register back to `J-`; a court from the tape is kept: `--J-` -> `--Q-J-` -> `--Q-Q-A-J-` ...

## Laps and segments (`laps.c`)
A lap starts when the register is exactly `J-` and the tape hand leads; it ends at the next such moment. Every class
cycle at every even size 28-52 has lap starts. At 28-32 and 38-52 every lap reads the tape up to and including its next
Jack and no further (one artefact rule per size = the walk stopping mid-lap), and writes back piles ending `J-`.
So the tape is exactly 3 segments, each ending in a Jack, plus a trailing blank; a lap maps the front segment s to
g(s) = "-" + (written piles without their last "-"), put at the back. g keeps the cards of a segment.
At 52: 20,614 segments, 20,612 on periodic orbits of g (4,812 orbits: length 3: 2,456, 6: 1,812, 1: 162, 2: 147, ...).
34 / 36: a second regime (the register holds courts, a lap runs past a Jack) - most of the 36 outlier family.

## Every combination is a cycle (`segcombine.py`, `segcheck.c`)
All combinations of three orbit points of g whose cards (+ register `J-` + trailing blank) make the 52 pack, in both
cyclic orders: 3,537,034 positions, ALL are cycles (0 game over); 625,014 distinct cycles, ALL in the v20 census list
(win52, 625,686); 0 outside it. Not produced: 672 (`census52_not_from_segments_672.txt`: 622 unreachable bank cycles +
the 50 new v20/KPAT cycles) = the second regime / role swaps. All 258 reachable cycles at 52 are produced.

So in the class: a cycle = a choice of three periodic segments of g (and their order). The segments never interact.
Open: proof of the lap lemma; a segment census that finds periodic segments without the bank (brute force over all
arrangements at 52 = 6.7e12, so it must be lazy, one segment at a time); the second regime.

## Theorem (segment combination) - proof

Definitions. A segment is a word s over {-,Q,K,A} followed by one J. A lap from s: register hand exactly `J-`, the
other (tape) hand leads, its cards start with s. Play tricks until the register is again exactly `J-` with the tape to
lead. s is VALID if this lap reads exactly the cards of s (all of them, nothing after them) and no hand runs out; then
g(s) = "-" + (the piles the tape won during the lap, in order) without their final "-". (`lap.c`; it reproduces all
20,614 bank lap rules at 52.)

Theorem. Let s1, s2, s3 be valid segments on periodic orbits of g that consist of valid segments only. Then the position
"tape = s1 s2 s3 -, register = J-, tape leads" is on a cycle, for any card counts.
Proof. A lap reads only the cards of the front segment, so its course and its output depend on s1 alone. The piles the
tape wins are put behind s2 s3 and the trailing blank, which the lap never reaches. Every won pile ends with a payment
blank, so after the lap the tape is s2 s3 "-" + (piles) = s2 s3 g(s1) "-", the register is `J-` and the tape leads:
the same form with the segments rotated and s1 replaced by g(s1). After 3 laps the tape is g(s1) g(s2) g(s3) -. Each
si returns to itself after its orbit length pi, so the position recurs after 3 * lcm(p1, p2, p3) laps. QED.
Converse (data): every class cycle at 52 except 672 (second regime) is of this form; 3,537,034 combinations at 52 all
cycle, 625,014 distinct cycles = the census list minus those 672.

## Direct segment census: first attempt (`segcensus.c`) - too big as is
Lazy depth-first lap simulation over the tape cards gives ALL valid segments: N=28: 25,173,755 valid segments,
4.45e9 leaves, 167 s; N=30 wrote > 10 GB before it was stopped (growth ~9x per +2). Only periodic segments are needed
(20,612 at 52), so the search must use the structure of g's image (a periodic s is itself an output: "-" + won piles),
not enumerate all valid segments. Do not run segcensus at N >= 30 (output size).

## Shape census (`shapes.c`, with `lapcore.h` = lap.c's lap function) - exact, 2026-12-09
Shape of a segment = Q/K/A written as `C`. A lap played on a shape is deterministic except where a court is paid with
blanks: after k >= 2 blanks the trick ends iff pen(C) = k. The symbolic lap branches there and records the allowed
ranks of that court. Each branch (edge) has a fixed next shape and a fixed card permutation (a shuffle; courts carry
their ranks). g^K(s) = s <=> a closed walk of K edges from shape(s) back to it whose conditions (pulled back through
the permutations) the filling meets, with the filling constant on the cycles of the composed permutation.
- `shapes check FILE`: all 20,614 periodic segments at 52 and segfix's 7,010 at 28 follow exactly ONE edge and the
  symbolic lap = the real lap for every one. (Only half are rank-blind: e.g. `--Q----K-...` needs that Q to be a Q.)
- `shapes census N KMAX` (segments with g^K(s)=s, blanks <= N-18, Q/K/A <= 4 each; OUT=file writes them):

| N | K=1 | K=2 | K=3 | time | memory | shapes tried / with a lap / edges to a valid shape |
|---|---|---|---|---|---|---|
| 28 | 138 | 422 | 6,450 | 0.6 s | 70 MB | 2,496,143 / 10,872 / 821 |
| 30 | 156 | 462 | 6,633 | 5 s | 240 MB | 10,400,599 / 105,814 / 13,008 |
| 32 | 179 | 487 | 6,905 | 35 s | 660 MB | 37,442,159 / 753,113 / 189,172 |

28: identical sets to segfix (K = 1, 2, 3); 30 K=1: identical. Closed walks at 28: 28 / 37 / 175.
The cost is the blind enumeration of shapes (x7 per +2; do not run at N >= 34): the answer grows ~15% per +2.

## Lazy shape census (`lazyshape.c`) - exact, does not scale, 2026-12-10
Phase 1 `lazyshape find N PMAX`: p chained symbolic laps (p = 1..PMAX, rank branches as in shapes.c), the shape revealed
card by card only when lap 1 needs it, lap p's output must equal the shape -> shapes on closed walks of p laps.
Shape periods at 52 (bank): 1 (53 shapes), 2 (40), 3 (240), 4 (48), so PMAX = 4 there.
Phase 2 `lazyshape fill N LMAX < shapes`: every filling (Q/K/A <= 4 each), real laps until the segment returns.

| N | periodic shapes (p <= 4) | K=1 / 2 / 3 | find | fill |
|---|---|---|---|---|
| 28 | 202 | 138 / 422 / 6,450 | 0.2 s | 0.04 s |
| 30 | 368 | 156 / 462 / 6,633 | 3.1 s | 0.6 s |
| 32 | 741 | 179 / 487 / 6,905 | 49 s | 3.4 s |

Identical to shapes.c and segfix; memory 2 MB. But x16 per +2 (blind shapes.c: x7). Why it cannot prune:
- the solutions read almost the whole segment before the last lap's output reaches the compared cards (gap up to
  15 / 23 / 25 at 28 / 30 / 32 = the riffle: the first output cards come from the back of the segment);
- dead-state memo (env MEMO=1, 128-bit state hashes at guessing points): <= 1,095 hits of 12.6 M states - no repeats;
- not elastic: 215 of the 741 periodic shapes at 32 have no periodic parent at 28/30 with 1-3 blanks fewer
  (blank runs are not stretchable).
Next idea (not built): fill a shape along the links of its own shuffle (a periodic shape equals its shuffle), not left
to right; the difficulty is that the shuffle depends on the shape.

## Parallel lazyshape (2026-12-10)
`lazyshape.c` now splits the search: env `NW` (workers), `WID` (0..NW-1), `SPLITD` (split depth, default 10). Every
worker runs the search down to the first guessing point at depth >= SPLITD, numbers those subtrees and keeps only its
own (id % NW == WID); the union of the workers' outputs (sort -u) is the full list. Test at 32: 4 workers, 170 units,
each ~1/4 of the work, union = the single run (741 shapes). Use SPLITD 12-14 for 20 workers. Without NW: as before.

## genpack.c (2026-12-10): streaming generator for packs with more than 4 of a rank
`genpack POOL RLO RHI [NMAX]`: all packs with 2-4 Jacks, Q/K/A <= RHI and max >= RLO; positions built from the pool,
played to their cycles in the same pass (cyckeys.c), deduplicated per pack. Checked against the Python generator: J=2
packs at max 5 (35,164 positions, 4,068 cycles) and AAAAAJJJ / AAAAAJJJKQ (28 / 1,261 cycles): identical. Estimated
positions: max 5 ~2.7e9, max 6 ~8.3e10, max 7-8 ~1.5e12.
