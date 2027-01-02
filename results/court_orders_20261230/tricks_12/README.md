# 12 tricks: 33 new cycles, 1,130 new infinite deals

The search by order of courts for cycles of 12 tricks is complete: 686 cycles at 35 to 59 cards ([list](../cycles_12_tricks.txt)). One order of courts gave 6 new ones, at 45, 47, 55 and 57 cards; all others were known.
Exchanging courts and moving blanks, repeated until nothing new appeared, gives **33 cycles in all**. Every one has four Jacks, Queens, Kings and Aces.

| Cards | Cycles | Tricks | Smallest hand | Infinite equal deals |
|---:|---:|---|---:|---:|
| 45 | 6 | 12, 24 | 14 | (odd size) |
| 46 | 10 | 24 | 14 | **690** |
| 47 | 6 | 12, 24 | 15 | (odd size) |
| 55 | 3 | 12, 24 | 18 | (odd size) |
| 56 | 5 | 24 | 19 | **440** |
| 57 | 3 | 12, 24 | 20 | (odd size) |

- Two patterns, both new: `**Q*QQK*J/J*JJ*QK` at 45 to 47 cards and `**Q*QQA*J/J*JJ*QA` at 55 to 57. They are close to the pattern `**Q*QQ*KJ/J*JJ*QK` of the ten-trick cycles at 40 to 43 cards.
- Both hands stay long. In one hand lie three Jacks.
- The learned rules of the fast search (`start_12.txt`) miss all of them. The second list, [`start_12_v2.txt`](../../../code/linux/census_lazy/balanced/patterns/), contains their shapes.
- The deals come from complete backward play, and each was replayed with a second program. They fall into their cycle after at most 4 tricks.

Files: `cycles.txt` (`cards cycle tricks`), `equal_deals.txt` (`deal cycle`), `relatives.c`. A cycle is written from its smallest position; the hand before `/` leads.
