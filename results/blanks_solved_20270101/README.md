# The same course of play with other numbers of blanks

`gaps.py` keeps the course of play of a known cycle (the order of the courts, which court is turned up when, who wins each trick) and takes the numbers of
blanks as unknowns. Every trick gives inequalities, the return to the start gives equations. The solutions in whole numbers are all cycles with the same course.

| Cycles used (cycles that differ only in their blanks: up to three of them) | treated | result |
|---|---|---|
| The 33 cycles of 12 and 24 tricks | 31 | the course exists at 45 to 47 and at 55 to 57 cards and at no other size |
| Full pack, 13 to 18 tricks, or both hands always at least 8 cards | 2,045 | solved for 48 to 56 cards: no new cycle |
| Full pack, smallest hand at least 3 cards, up to 200 tricks | 18,110 | solved for 28 to 78 cards: **4,961 new cycles** at 59 to 78 cards |
| Single blocks against `J-` (`gblk.py`) | 3,066 | no new block with one Jack, **2 new blocks with two Jacks** (`new_blocks.txt`) |

- The sizes at which a course exists are exact (smallest and largest from integer programming). At each size only a sample of the solutions was taken, up to four
  for a cycle and 40 for a block, so more cycles of these courses can exist.
- The 2,478 new full-pack cycles of even size were played backwards completely: no equal deal leads to them.
- The 2 blocks have ten courts and 24 and 27 blanks. (Corrected on 2027-01-02: 48 were reported here first, but 46 of them were already in our second list of blocks.)
- With the known blocks, the blocks found in this way give no full pack, and 17 new cycles of packs with fewer courts. The 8 of even
  size are reached by **196 equal deals** (`new_deals.txt`).

`new_cycles.txt.gz`: cards, cycle, tricks. Every cycle was replayed by a second program.
