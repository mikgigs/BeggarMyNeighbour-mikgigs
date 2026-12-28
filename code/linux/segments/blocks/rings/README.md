# Rings of three periodic blocks at every size (2026-12-28)
`ringgen.py N | cyckeys`: all rings of three known strict blocks (`blocks_known_22173.txt.gz`) at N cards.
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
