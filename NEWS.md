# News

What has been added to this repository since the three papers. Newest first.

## 2026-12-29 - safe cuts for the census, and a queue at 36

- `J0LEAD` in `lcbal` (the J0 cut only at the lead of a trick): with `JSEQ` and no other learned cut it keeps all 25,456
  cycles of the exact census at 34 with a smallest hand of 3-17 cards, the second J0 family `*JQJKKJ/*QAQ*A*QJ` included.
  `J0CUT`, `JRUN`, `JCC` and `CC2=3` each lose that family.
- A new queue with these safe cuts: the mid-hand census at 36 cards (`--mid36`, chunks `Q0000`-`Q7104`), budget per
  piece and reruns; [`contribute/BALANCED_52.md`](contribute/BALANCED_52.md#the-mid-hand-census-at-36).

## 2026-12-29 - the 100,000 longest finite games: 2.25e13 more random deals

- A further GPU search of **2.25e13 random deals** of the standard pack (225 rounds of 1e11) put **18,095 new games** into
  the list of the 100,000 longest finite games we know
  ([`results/longest_games/top100k_turns_tricks_deck.txt`](results/longest_games/top100k_turns_tricks_deck.txt)). The
  lowest entry rose from 3,308 to **3,354 cards**; the record of R. Nessler, 8,344 cards and 1,164 tricks, stands.
- The whole list was rescored with one rule ([`code/linux/rescore_longest.c`](code/linux/rescore_longest.c), the rule of
  the GPU program's replay: a trick starts only if both hands have cards). 7,028 older entries had been counted with one
  card and one trick fewer; they are corrected. The new entries were checked by an independent replay (3,000 of 3,000).

## 2026-12-29 - the six-trick cycle of C. D. Long: a cycle our searches missed

- Long, C. D. (2026). *The unique shortest rank-state cycle in Beggar-My-Neighbour: Six tricks and 38 individual plays*. Hexagon. https://hexagonmath.org/abs/2611.00846v1 - proves that the shortest cycle of the standard pack has 6 tricks and 38 card
  plays, and that it is unique. **It was not in our cycle bank.** It is now in the main bank (twelfth batch, reach
  `yes`): key `----J-K-J--AK-----J----J-/QK-A-----Q---Q-A---QK-A----`; main bank 10,061,231, all banks 22,930,858
  ([`results/long_six_trick_20261229/`](results/long_six_trick_20261229/README.md)).
- **19 equal deals** (26 cards each) enter it, as the paper says; we computed its backward component again from the
  rules (181 states, at most 4 tricks from the cycle) and replayed the deals with both checkers. The standard pack now has
  **8,083 infinite equal deals in 259 cycles** (`results/standard_pack/deals_cycle_E.txt`).
- In our terms: a new pattern of the full pack, `JKJAKJJ/QKAQQAQKA`, with no free court and no frame (all four Jacks in
  one hand). Its smallest hand has 22 cards; in every full-pack cycle of the bank up to 52 cards the smallest hand has at
  most 17 cards, and in 99.1 % it is `J-`.
- Why we missed it: all our searches of the full pack start from a short hand (the census, the rings against `J-`, the
  searches against short hands of 3-10 cards). A cycle whose two hands both stay long is outside all of them, so the
  census of the full pack at 24-52 is **not exhaustive** for all cycles; the README now says so. Long's method (fix the
  order of courts and the winners for a number of tricks, then solve for the blanks) reaches this class. Extending it
  to longer cycles is our next search.

## 2026-12-28 - rings up to 78 cards; the pattern list of the `J-` class at every size

- The ring construction does not stop at 64: with the known blocks the full pack has rings up to **78 cards**, and
  every one is a cycle. **7,379 new cycles** at 66-78 (1,983 of the full pack, 5,388 in reduced packs, 8 in packs
  without Jacks), now in the cycle bank; all banks 22,930,857
  ([`results/rings_66_78_20261228/`](results/rings_66_78_20261228/README.md)).
- Blocks are local: a block's free courts are the same alone and inside a ring. So a ring's structure follows from its
  blocks by arithmetic, and the table of all ring structures of the full pack at every size follows from the blocks:
  234 block-word cycles from 28 to 78 cards.
- Read as patterns, it gives one more new pattern at 66-78 (`*AJQQJQQJKKAK/K*J`), 29 above 52 in all, and nothing
  beyond: with the known blocks, the pattern list of the `J-` class is finite and ends at 78 cards. Blocks with 7 or more
  courts are not all known yet, so the list may still grow.

## 2026-12-28 - 28 new patterns of the full pack, at 54-64 cards

- The 243,438 full-pack cycles at 54-64 cards (rings of periodic blocks) fall into 129 patterns: 101 of the 179 known
  ones and **28 new patterns** (1,124 cycles), in 14 mirror pairs
  ([`results/patterns_54_64_20261228/`](results/patterns_54_64_20261228/README.md)).
- No new frame: each new pattern is a known frame with a slot pair that frame never had up to 52 cards (for example
  `**K**J|_|_K/KJ` with the slots `QQJ` and `AAAJ`). Some slot pairs need more cards than the standard pack has.

## 2026-12-28 - packs without Jacks: the Queen takes the Jack's role; 9,965 new cycles

- In packs without Jacks, almost every cycle has the short hand `Q--` (a Queen and its two-card penalty), and 99 % of
  them are rings of periodic one-Queen blocks followed by `--` against `Q--`: the block construction of paper 3 with Q in
  place of J (observed, not proved).
- A direct search for such blocks ([`qsearch.c`](code/linux/segments/blocks/rings/qsearch.c), 4,313 blocks) and the
  rings built from them give **9,965 new cycles** in 13 packs without Jacks, at 22-64 cards
  ([`results/rings_jackfree_20261228/`](results/rings_jackfree_20261228/README.md)). They are in the main cycle bank
  (tenth batch, reach not yet known); main bank 10,059,239, all banks 22,923,478.

## 2026-12-28 - 138,764 new cycles in reduced packs, from the block theorem

- The same rings, built for packs with fewer courts: (Jacks - 1) periodic one-Jack blocks + a blank against `J-`
  ([`ringpack.py`](code/linux/segments/blocks/rings/ringpack.py)). Built for 53 packs with 3 or 4 Jacks (other ranks
  absent or with 3 or 4 copies), at even sizes 12-64.
- **138,764 cycles are new**, in 42 packs, at 20-64 cards; most are in the 4-Jack packs with one court missing
  ([`results/rings_reduced_20261228/`](results/rings_reduced_20261228/README.md)). They are in the generated bank
  (138,754) and the near-full bank (10), reach not yet known; all banks 22,913,513.
- The rings rebuild 99.73% of the bank's `J-` cycles of those packs at even sizes, and the census of the 3-each pack
  (3 J, 3 Q, 3 K, 3 A) cycle for cycle at 30-46.

## 2026-12-28 - 243,438 new full-pack cycles at 54-64 cards, from the block theorem

- Paper 3 proves that any concatenation of periodic blocks, followed by a blank, against the short hand `J-` is a
  cycle. Building every ring of three known blocks with the cards of the full pack
  ([`code/linux/segments/blocks/rings/`](code/linux/segments/blocks/rings/README.md)) gives, at 28-52 cards, only cycles
  that are already in the bank, and at 44-52 cards (and at 30, 32) the WHOLE bank of the full pack, cycle for cycle:
  a check of the census with no learned cut, and no cycle missing.
- Beyond 52 cards there was no census. The rings give **243,438 new cycles** of the full pack with extra blanks:
  205,840 at 54, 29,314 at 56, 1,932 at 58, 1,186 at 60, 2,626 at 62 and 2,540 at 64
  ([`results/rings_54_64_20261228/`](results/rings_54_64_20261228/README.md)), lower bounds. They are in the cycle bank
  (eighth and ninth batches, reach not yet known); main bank 10,049,274, all banks 22,774,749.
- The block search behind it now uses a strict test (every lap of a block reads only that block, in order). With it, the
  block counts quoted in paper 3's direct-search paragraph become 73 / 3,677 / 14,798 at 10 / 12 / 14 cards and 127,511
  at 8 blanks (the paper quotes 73 / 3,679 / 15,121 and 128,920); the paper's other statements stand.

## 2026-12-28 - how patterns and frames change with the pack size

- Every full-pack cycle of the census (4,940,341, 24 to 52 cards) with its skeleton and pattern:
  [`results/skelpat_fullpack_20261228.txt.gz`](results/skelpat_fullpack_20261228.txt.gz).
- Analysis in [`code/linux/growth/morph/`](code/linux/growth/morph/README.md). Patterns come in two layers: a bulk in
  which every court other than the Jacks is free (never ends a trick) holds about 90 % of the cycles, and a fringe of
  rigid patterns holds the rest. Most new patterns are born in two waves, at 34-36 and 46-48 cards, and the newborns get
  more rigid as the pack grows (8-12 free courts at 34-36, 2 at 52). Between 42 and 46 cards the cycles thin out while
  the patterns multiply. The 15 patterns already alive at 40 cards carry 98.9 % of the cycles at 52.
- The same trend holds in the reduced packs with complete deal sets; in the packs with 3 copies of each rank the bulk
  dies out from about 40-44 cards and only rigid patterns remain.

## 2026-12-28 - cycles of the exhaustive reduced-pack searches

- The 76 complete brute-force searches of reduced packs (three court ranks, 3 or 4 copies each;
  [`results/brute_exact_20261223/`](results/brute_exact_20261223/)) were taken one level further: every infinite deal
  (258,918) was played into its cycle. They enter **2,825 distinct cycles**; the longest has 1,692 tricks
  (J K A, 4 each, 28 cards). Results per pack and size:
  [`results/brute_analysis_20261228/`](results/brute_analysis_20261228/README.md).
- **123 of these cycles were new** and are now in the cycle bank (sixth batch, labelled reachable, one deal each in
  [`code/linux/bank_sync/bank_added_2026-12-28.txt`](code/linux/bank_sync/bank_added_2026-12-28.txt)). The main bank has
  9,805,832 cycles; all banks together 22,531,307.
- The 4 cycles of the second Jack family (pattern 179, the new frame of paper 2) were missing from the bank export; added
  as the seventh batch (one deal each in
  [`code/linux/bank_sync/bank_added_2026-12-28b.txt`](code/linux/bank_sync/bank_added_2026-12-28b.txt)). The bank now
  holds all 4,940,341 full-pack cycles of the census (24 to 52 cards), as in paper 2. Main bank 9,805,836; all banks
  22,531,311.
- Since every deal of those packs and sizes was played, the bank's labels there are now proved: the 2,702 cycles already
  in the bank are reachable, the 6,790 others of those packs and sizes are unreachable. No label had to change.
