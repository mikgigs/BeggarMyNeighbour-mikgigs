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

## Which pieces reach an equal deal
Each cycle was cut into its pieces (`code/linux/segments/crossing/frames.py`). The 1,260 reached cycles are 218 skeletons, 42 patterns (22 in
the list of paper 2) and 21 frames, all rings of exactly 3 pieces at `-:-J`. The largest piece is called the engine here.

| Engine | Reached skeletons at 54-62 | Unreached at 54-78 | Reached at 24-52 |
|---|---|---|---|
| `K*KKAK*AJ` | 60 | 50 | 25 |
| `K*QKQK*QJ` | 56 | 77 | 7 |
| `QA***QA**A**J` | 38 | 79 | 57 |
| `KQ***KQ**Q**J` | 18 | 40 | 32 |
| `KA***KA**A**J` | 4 | 18 | 26 |
| `QK*QK*K**J` | 16 | 52 | 6 |
| `KQ**KQQ*Q**J` | 12 | 30 | 5 |
| `KQ*KQ*Q**J` | 10 | 48 | 2 |
| `KQ*KQQ*Q**J` | 4 | 60 | 14 |
| `******J` (Jack engine) | 0 | 2,137 | 661 |
| `KK**K**J` | 0 | 1,514 | 0 |

- The nine engines that reach a deal at 54-62 all reach one at 52 cards or less too. Seven smaller engines never do.
- No skeleton has both reached and unreached cycles: 28,952 full-pack skeletons at 54-78, 5,943 at 24-52 (all reached cycles, 1 in 15 of the
  others), and 26,656 reduced-pack skeletons (`../reduced_pieces_20261230/`). This is Observation 15 of paper 2 on new data.
- Observed, not proved. The reducer named some cycles by another position and they were left out: 24,672 of the 800,064 reached cycles at
  24-52 and 3,618 unreached ones at 54-78. All 1,260 reached cycles at 54-62 are in.
- Some cycles at 24-42 are one piece without a short hand (for example `*QJ***J*QJ/**Q*JQ`); the engines describe the rings only.
