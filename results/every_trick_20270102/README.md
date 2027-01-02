# Every number of tricks: 878,874 new cycles of the full pack

Known cycles were changed at many positions of the cycle (up to 24, evenly spaced), one number of tricks after the other:
two courts exchanged, one blank moved to another place, one run of blanks made longer or shorter by 1 to 3 cards, or the other player leading. Every changed game
was played until it ended or repeated. A game that falls into a different cycle counts too.

| Starting cycles | Changed games | New cycles |
|---|---:|---:|
| up to 500 for each of 126 numbers of tricks (36,057) | 310 million | 21,049 |
| up to 5,000 for each number of tricks up to 100, and the new ones (124,951) | | 129,562 |
| the new ones, two more rounds (103,167 and 217,145) | | 275,542 and 452,721 |
| **52 cards:** one cycle for every known order of courts and gaps, up to 100 tricks (549,281) | 5,198 million | **0** |

- All new cycles have **56 to 78 cards**. 78 was the upper limit of the search, and the last round still found more new cycles than it started from, so many more exist at the large sizes.
- **Nothing new at 52 cards.** This is no proof that nothing is missing there: a family with no known relative cannot be found in this way.
- **Two changes at once at 52 cards:** the same 549,281 cycles, up to 12 positions each and up to 800 random pairs of changes at every position (`sweep_double.cpp`), 5,236 million games, **nothing new**, no game left open.
- **All other sizes from 33 to 60 cards** (34 is complete already), and the 52-card cycles with more than 100 tricks: one cycle for every known order of courts and gaps, 7,144,068 in all, mostly at up to 6 positions, 18,341 million games, **nothing new**. 4,957,502 of these games were still running after 3,000 tricks. All of them have 36 cards, and followed further (`sweep_long.cpp`) every one falls into a known cycle of 1,134 to 8,658 tricks. No game was left open.
- Missing courts added: 135,976 cycles with 15 courts and 48 to 56 cards and 24,071 with 14 courts and 52 cards (`sweepd.cpp`, mode D), 736 million games, **nothing new**.
- Nothing new with up to 12 tricks, in agreement with the complete search by [order of courts](../court_orders_20261230/README.md).
- All 445,922 cycles of even size were played backwards completely: **no equal deal leads to any of them.**
- In the first round, 3.9 million games were still running after 3,000 tricks and were left open.

| Tricks | New cycles | Cards |
|---:|---:|---|
| 13 | 228 | 71 to 78 |
| 16 | 2 | 71 to 71 |
| 17 | 288 | 63 to 69 |
| 18 | 494 | 56 to 78 |
| 19 | 465 | 59 to 76 |
| 20 | 864 | 69 to 77 |
| 21 | 918 | 68 to 77 |
| 22 | 160 | 76 to 78 |
| 26 | 4,069 | 71 to 78 |
| 28 | 60,620 | 76 to 78 |
| 34 | 522 | 63 to 69 |
| 35 | 3 | 71 to 71 |
| 36 | 733 | 56 to 78 |
| 37 | 6 | 72 to 74 |
| 38 | 776 | 67 to 78 |
| 39 | 121,241 | 69 to 78 |
| 41 | 450 | 63 to 70 |
| 42 | 1,378 | 68 to 78 |
| 43 | 228 | 75 to 78 |
| 44 | 280 | 76 to 78 |
| 46 | 9 | 78 to 78 |
| 47 | 3,365 | 74 to 78 |
| 51 | 18,110 | 63 to 70 |
| 54 | 20,768 | 56 to 78 |
| 56 | 4 | 73 to 75 |
| 57 | 9,243 | 67 to 76 |
| 59 | 84 | 71 to 74 |
| 63 | 18,709 | 68 to 77 |
| 66 | 3,094 | 76 to 78 |
| 70 | 28 | 71 to 75 |
| 78 | 504,936 | 71 to 78 |
| 99 | 23 | 71 to 74 |
| 102 | 29,860 | 63 to 70 |
| 108 | 33,531 | 56 to 78 |
| 109 | 2 | 71 to 71 |
| 111 | 1 | 71 to 71 |
| 114 | 15,881 | 67 to 78 |
| 126 | 21,536 | 68 to 77 |
| 132 | 4,904 | 76 to 78 |
| 138 | 237 | 78 to 78 |
| 177 | 798 | 71 to 76 |
| 195 | 14 | 71 to 73 |
| 218 | 12 | 71 to 75 |

`new_cycles.txt.gz`: cards, cycle, tricks. `sweep.cpp`: the search; `pick.py`: the choice of the starting cycles; `rp.cpp`: a second program, written apart, that replayed every cycle (878,874 correct, 0 wrong).
None of them was in the bank before.
