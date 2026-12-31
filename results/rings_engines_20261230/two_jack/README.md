# Pieces with two Jacks: 12 new infinite cycles of the 52-card pack (2026-12-30, complete for the known engines)

**12 new full-pack cycles at 52 cards, 56 tricks each, all reached: 768 new equal deals** (26 v 26). None is in the master list (8,095 deals
at 52, compared in both orders) or in a bank, which had no 52-card full-pack cycle of 56 tricks. Example deal:

`-AA-JA-KQ---JKQ-K-QJ------/-----A--J-----------K---Q-`

- **Form.** A ring at `-:-J` of two pieces instead of three: `--------A----AA---J` (one Jack; 0-3 blanks before the Jack) and a piece with
  **two Jacks that does not split**, `--K---Q--------J-A-KQ----KQ-K-QJ`. Court order of the second: `KQ*KQJ*Q**J`, the engine `KQ*KQ*Q**J` with one
  more Jack. 180 fillings and spacings of it up to 24 blanks.
- **How found.** `edit.cpp` changes one card of a known cycle at every phase, with no assumption on the form; around the cycles reached at
  54-62 cards it gave two of them. `bsearch_wordj.c` then finds the pieces (a lap end after the first Jack = a cut, dropped) and `ring2.py` joins them.
- **Rings of these pieces:** 48 cycles at 51-55 cards, all new; the 12 at 52 and 12 at 54 are all reached (768 and 528 deals).
- **The 768 deals** are 64 arrangements of the blanks and fixed courts, each with the 12 orders of A K K Q on the four free courts.
- **Complete for this kind:** 26 engines with a second Jack in every place, up to 22 blanks (24 for the short ones), give no other full-pack ring.
- **Checked:** all 1,296 deals by `dealck.c`; the 768 at 52 also by a third program: full pack, 26 v 26, infinite.

**Why the census missed them:** in all 12 cycles a Jack is answered at once by a court, and the census above 34 cards skips such games (cut J0).
They were the only ones of the 625,747 full-pack cycles then known at 52 cards that do this; two more came on 31 December (`results/court_growth_20261231/`). So the census count, 625,686, is a lower bound.

Files: `new_cycles_52.txt`, `equal_deals_52.txt.gz`, `pieces.txt`, programs.
