# New cycles at 72 to 76 cards, made by adding blanks (2027-01-01)

Every cycle of 30 or 60 tricks of the full pack at 28 to 34 cards passes through a position where one hand is `J-` and the other hand, which leads, starts with exactly two blanks.
Put 6, 18 or 42 more blanks in front of that hand, and the new position lies on a cycle again. Checked by play for all 1,384,074 such cycles; different cycles give different cycles.

| Cards | Cycles of 30 tricks | of 60 tricks | +6 blanks | +18 blanks | +42 blanks |
|---:|---:|---:|---:|---:|---:|
| 28 | 906 | 5,292 | 34 cards | 46 | 70 |
| 30 | 27,284 | 155,828 | 36 | 48 | 72 |
| 32 | 103,900 | 522,880 | 38 | 50 | 74 |
| 34 | 115,032 | 452,952 | 40 | 52 | 76 |
| Tricks | | | 33 or 66 | 36 or 72 | 39 or 78 |

- Up to 52 cards, and at 70, all the cycles obtained were known.
- **The 1,377,876 cycles at 72, 74 and 76 cards are new.** They are listed here, one key a line (the smallest position of the cycle, hand to move first): `cycles_72.txt.gz` (183,112), `cycles_74.txt.gz` (626,780), `cycles_76.txt.gz` (567,984).
- They are not yet merged into the [cycle bank](../cycle_bank/README.md) or counted in its totals. Whether equal deals reach them has not been examined.
- **This goes on without end, and it is proved.** The added blanks stay together as one block, and the block is met only when the other hand is exactly `J-` and two blanks lie before it.
  From there the play can be followed for 6, 18, 42, 90, ... added blanks at once, that is 6 x (2^i - 1). So every one of these cycles gives a cycle at infinitely many pack sizes. The condition was checked for all 1,384,074 cycles.
- In a sample of 199 cycles at 34 cards no other number of added blanks from 1 to 46 worked.

Programs: [`add_blanks.c`](../../contribute/cycle_map/add_blanks.c) adds blanks and plays; [`blank_block.c`](../../contribute/cycle_map/blank_block.c) checks the condition of the proof.
