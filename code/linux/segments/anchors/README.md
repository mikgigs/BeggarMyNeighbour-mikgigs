# Anchors: cycles whose smallest hand has 3+ cards (2026-12-10)

See `../PAPER3_NOTES.md`. Tools (C, include `../../cyckeys.c`; build `gcc -O2 -fopenmp -o X X.c`):
- `minhand.c`: stdin cycle keys -> `key n m0 words`: smallest hand over one period and its distinct words (o = the
  non-mover hand, m = the mover).
- `pieces.c`: stdin minhand lines (m0 >= 3) -> the long hand cut into pieces between visits of the anchor (`W n visits | pieces | tail`).
- `iscyc.c`: stdin `W tape` -> C (cycle through this position) / P (reaches a cycle) / F (game ends).
- `eqdeal.c`: stdin cycle keys -> every equal-hands position on the cycle (`deal key`).

Facts (proved from the rules): a hand's bottom is always C + pen(C) blanks, C = the court of its last win; at the
smallest point of a cycle the smaller hand lost the trick before and wins the trick after. So TAILJ ("every smallest
hand of m0 >= 3 ends J-") = "the last win before the minimum was with a Jack".
Data: full pack 36-42 (bank, 1,952,511 cycles): 22,148 with m0 >= 3, every smallest hand is the non-mover and ends J-.
All real 3/4-count packs (6,509,171 even cycles): `tailj_counterexamples.txt` = the m0 >= 3 cycles of packs with Jacks
whose smallest hand does NOT end J- (none in the full pack) - so TAILJ is not a game law; it depends on the pack.
Columns: key pack n reach m0 words.
**Update 2026-12-29:** in the full pack it fails too, from 48 cards on: 66,600 cycles with smallest hand `Q--` (`../crossing/`).
