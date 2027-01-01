# 476,450 new cycles of the full pack at odd sizes

All combinations of three known blocks with one Jack (`blocks_known.txt.gz` in `code/linux/segments/blocks/two_jack_search/`), followed by a blank and
played against `J-`, at every size from 28 to 69 cards. By the combination theorem of paper 3 each of them is a cycle. Until now the blocks had been
combined only at even sizes, because only an even pack can be dealt into two equal hands.

| Cards | new cycles | most tricks |
|---|---|---|
| 35 | 4,395 | 78 |
| 37 | 12,263 | 75 |
| 39 | 14,858 | 78 |
| 41 | 26,224 | 78 |
| 43 | 16,307 | 78 |
| 45 | 3,894 | 78 |
| 47 | 1,362 | 90 |
| 49 | 11,462 | 90 |
| 51 | 14,611 | 90 |
| 53 | 278,554 | 90 |
| 55 | 72,100 | 90 |
| 57 | 7,721 | 168 |
| 59 | 191 | 94 |
| 61 | 1,047 | 94 |
| 63 | 2,516 | 208 |
| 65 | 4,448 | 200 |
| 67 | 2,696 | 96 |
| 69 | 1,801 | 180 |

- **29 and 31 cards:** nothing new. **33:** exactly the 18 cycles of `results/census_odd_33/`.
- **Even sizes from 28 to 68:** nothing new. The lists already hold every combination that the known blocks give there.
- An odd pack has no equal deals, so there are no new infinite deals here.
- From 70 cards on, very long blocks give many more combinations. They are not in the lists; the program makes them.

Each cycle was replayed by a second program and returns to its start. The cycles are in `results/cycle_bank/` (twenty-third batch).
Program: `python3 code/linux/segments/blocks/rings/ringgen.py N BLOCKS.gz | cyckeys`.
