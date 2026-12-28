# Rings of three periodic blocks at every size (2026-12-28)
`ringgen.py N | cyckeys`: all rings of three known strict blocks (`blocks_known_23029.txt.gz`) at N cards.
| n | ring cycles | in bank | new | bank (full pack) |
|---|---|---|---|---|
| 28 | 6,294 | 6,294 | 0 | 6,304 |
| 30 | 183,336 | 183,336 | 0 | 183,336 |
| 32 | 627,272 | 627,272 | 0 | 627,272 |
| 34 | 578,165 | 578,165 | 0 | 603,849 |
| 36 | 379,131 | 379,131 | 0 | 417,833 |
| 38 | 696,139 | 696,139 | 0 | 696,912 |
| 40 | 625,137 | 625,137 | 0 | 625,290 |
| 42 | 210,331 | 210,331 | 0 | 212,478 |
| 44 | 32,212 | 32,212 | 0 | 32,894 |
| 46 | 15,906 | 15,906 | 0 | 15,981 |
| 48 | 213,967 | 213,967 | 0 | 214,889 |
| 50 | 676,636 | 676,636 | 0 | 677,587 |
| 52 | 625,686 | 625,686 | 0 | 625,686 |
| 54 | 204,879 | 0 | 204,879 | 0 |
| 56 | 28,558 | 0 | 28,558 | 0 |
| 58 | 1,884 | 0 | 1,884 | 0 |
| 60 | 300 | 0 | 300 | 0 |
0 decks ended at any size. The ring-triple counts by size (28: 103,950 ... 52: 9,962,910, 54: 3.1 M, 60: 4,296) have
the same trough at 42-46 as the census cycles: the trough of the pattern analysis (`code/linux/growth/morph/`) is a
property of the block combinatorics. Bank cycles not built by rings (e.g. 25,684 at 34, 38,702 at 36): the smallest
hand >= 3 class and the `J-` cycles with longer anchors (open problem 2 of paper 3) - next.

### Second run: + 856 blocks from the census cycles the rings missed (23,029 blocks)
The `J-` cycles of the bank not built by rings (21,483 at 34-50) cut at lap ends (`../blocks.c`): 5,188 decompose into
periodic blocks, giving 856 strict one-Jack blocks not in the lists (7-12 courts, 13-21 blanks: the region of the
big-block search). With them: rings = the whole full-pack bank at 44, 46, 48, 50, 52; 36: 379,355, 38: 696,369, 40:
625,145, 42: 210,888 (all in the bank); new at 54-64: 205,840 / 29,314 / 1,932 / 1,186 / 2,626 / 2,540 (243,438).
Left outside at 34-42: the smallest hand >= 3 class (48,616 at 28-42) and `J-` cycles that do not cut at lap ends
(15,706, 15,505 of them at 36: greedy laps, open problem 3) or cut into non-periodic laps (1,589).

## Rings in reduced packs (2026-12-28): `ringpack.py PACK N [count]`
The same construction for any pack with at least 2 Jacks: (Jacks - 1) one-Jack blocks + `-` / `J-`. The 53 packs with
3 or 4 Jacks and the other ranks absent or with 3 or 4 copies, at even sizes 12-64, give 1,689,130 cycles: 138,764 new
(all banks). At even sizes they rebuild 99.73% of the banks' `J-` cycles of those packs, and the 3-each census
cycle for cycle. Details: `results/rings_reduced_20261228/`.

## Packs without Jacks (2026-12-28): the Queen takes the Jack's role
Register `Q--`, tail `--`, one-Queen blocks (`qsearch.c`, `blocks_q_b24_c8.txt.gz`; `wtstrict.c` = strict block map
with any register W and tail T). 99 % of the even-size `Q--` bank cycles are such rings; the rings give 9,965 new cycles
in 13 packs: `results/rings_jackfree_20261228/`. `ringpack.py` switches to this rule when the pack has no Jack.

## Above 64 cards; the pattern table (2026-12-28)
`code/linux/cyckeys.c` handles at most 64 cards: it reports a longer position as finite, so use it with `MAXN 128`
above 64. With the known blocks the full-pack rings end at 78 cards (66-78: 1,983 cycles; reduced packs up to 78,
packs without Jacks up to 68). Blocks are local: a block's free courts are the same alone and inside a ring
(`skelpat2.c`). The table of block-word cycles at every size and its patterns (29 new above 52, the list ends at 78):
`results/rings_66_78_20261228/`.
