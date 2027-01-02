# Cycles by number of tricks, at every pack size at once

A search of the full pack for all cycles with a given number of tricks. It goes through the orders of the courts and
solves the blanks as whole numbers, so one run covers every pack size up to 78 cards. The method is that of C. D. Long,
["The unique shortest rank-state cycle in Beggar-My-Neighbour"](https://hexagonmath.org/abs/2611.00846v1) (2026).
No learned cut is used. Program: [`code/linux/court_orders/`](../../code/linux/court_orders/README.md).

| Tricks | Same players | Players exchanged |
|---|---|---|
| 1 to 5 | none | none |
| 6 | 1 (Long's cycle, 52 cards) | none |
| 7, 8 | none | none |
| 9 | none | 34: 30 known at 42 cards, **4 new** at 64, 68, 68 and 72 |
| 10 | 480 at 28 to 43 cards, **8 new** at 40 to 43 | none |
| 11 | 472 at 34 to 47 cards, all known | none |
| 12 | 686 at 35 to 59 cards, **6 of them new** at 45, 47, 55 and 57; 33 new with their relatives ([details](tricks_12/README.md)) | none |

Complete for 1 to 12 tricks. 13 tricks is next.

"Players exchanged": after these tricks each player holds the hand the other had, so the full period is twice as long.

## The 12 new cycles

- 9 tricks, 64 to 72 cards: both hands stay long, the smallest is 22 to 25 cards.
- 10 tricks, 40 to 43 cards: the smallest hand is 12 or 13 cards. The cycles at 42 pass through a 21-21 split.

The learned cuts of our censuses lose the cycles at 40 and 42: `J0CUT` loses them, and `J0LEAD JSEQ` does too.

Other blank gaps and rank fillings of the same skeletons give 56 cycles in all (44 at 40-43 cards, 12 at 64-72), entered by 1,710
equal deals: [`batch15_2026-12-30`](../../code/linux/bank_sync/batch15_2026-12-30/README.md).

## Files

- `new_cycles.txt`: the 12 new cycles (`size cycle`).
- `cycles_9_tricks_exchanged.txt`, `cycles_10_tricks.txt`, `cycles_11_tricks.txt`, `cycles_12_tricks.txt`: complete lists (`size cycle tricks`).

A cycle is written `P/Q` from its smallest position; `P` moves first.
