# Adding courts one at a time: 204 new equal deals of the standard pack (2026-12-31)

**Two new infinite cycles at 52 cards and two at 54, all reached: 204 + 144 equal deals.** They repeat every 81 tricks, a length not seen before
in the standard pack.

- One of the 52-card cycles: `-----------------Q-A-J-/---Q---JAQ-A-A-J--K---K-KKQJ-`
- One of its 102 deals: `-------------JQ-A-J-----KK/Q----AQ-A-A-J--KKQJ-------`
- The deals: `NEW_DEALS_FULL_PACK_52_54.txt`, by cycle; those at 52 cards also in `results/standard_pack/deals_cycle_G.txt`.

## How they were found
Cycles of packs with 2 to 15 courts, not far from balance, were given one more court at a time, with up to two random moves of cards at any trick of
the cycle (`grow_courts.cpp`); known cycles of the full pack were changed by one to three such moves (`walk.cpp`). No form of the cycle is assumed.
The two programs found the same four cycles independently. An intensive walk around the four gave no more reached cycles.

## What they are
A ring at `J-` of two pieces: the known block `--K---K-KKQJ` and a new piece with **two Jacks that cannot be split**,
`--------Q----------A----Q---JAQ-A-A-J` (9 courts, 28 blanks; 2 spacings, each in 2 states). The smaller hand reaches 23 of 52 cards. In the
new piece a Jack is answered at once by an ace; the census above 34 cards skips such games. The earlier search of two-Jack pieces ended at 22-24 blanks.
Joining the piece with all known blocks gives exactly these four cycles of the full pack up to 64 cards.

## All new cycles of the full pack
| Cards | New cycles | |
|---|---|---|
| 47 | 3,358 | |
| 49 | 2,244 | |
| 51 | 772 | |
| 52 | **2** | both reached |
| 53 | 124,767 | 124,484 are rings of three blocks, a size not listed before |
| 54 | **2** | both reached |
| 55 | 12,093 | |
| 56 | 74 | played backwards completely, none reached |
| 59, 61 | 7 | |
| **Total** | **143,319** | |

`new_cycles_full_pack_47_61.txt.gz`: cycle, cards, tricks, reached (`odd`: hands cannot be equal). All are in the cycle bank.

## Checks
- All 143,319 cycles were replayed to an exact repeat by a second program (`code/linux/segments/pooling/indep.py`), each with four of every court; none was in the banks.
- All 348 deals: full pack, equal hands, different from each other, and each enters its cycle, checked by two programs. None was in the list of 8,851.

Programs: `code/linux/growth/courts/`.
