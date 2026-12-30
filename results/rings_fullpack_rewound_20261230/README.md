# Full-pack cycles at 54-78 cards, rewound (2026-12-30)

All 315,203 even full-pack cycles whose reach was still `unknown` (rings of 28 December and pieces of 29 December) were
played backwards completely. **1,260 are reached from equal deals: 25,385 deals**, the first at 54 to 62 cards.

| Cards | Cycles rewound | With equal deals | Equal deals |
|---|---|---|---|
| 54 | 205,840 | 486 | 13,639 |
| 56 | 29,314 | 508 | 8,900 |
| 58 | 1,932 | 144 | 1,182 |
| 60 | 1,186 | 118 | 1,652 |
| 62 | 9,876 | 4 | 12 |
| 64 | 8,980 | 0 | 0 |
| 66 | 4,595 | 0 | 0 |
| 68 | 2,928 | 0 | 0 |
| 70 | 2,659 | 0 | 0 |
| 72 | 7,043 | 0 | 0 |
| 74 | 8,226 | 0 | 0 |
| 76 | 13,401 | 0 | 0 |
| 78 | 19,223 | 0 | 0 |

- No even full-pack cycle in the bank is `unknown` any more.
- Every deal was replayed by a second program written from the rules (`dealck.c`); all are infinite and they enter exactly the 1,260 cycles.
- Rewinder: `rewind_cycles_cap.cpp`, cap 300,000 states; none was cut.
- Deals: `results/decks/c4_n54.txt.gz` to `c4_n62.txt.gz`. Cycles with deals: `reached_cycles.txt` (`cycle deals`).
