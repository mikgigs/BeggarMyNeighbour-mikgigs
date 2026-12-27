# Growth by inserting blanks (full pack, 2026-11-21)

* `filt.py`: the cycle filter (pile-tail lemma on both hands) passes every bank cycle position at 34/36/52 cards;
  random positions pass 1 in 75/70/59.
* `grow.c`: for every bank cycle of N cards, does deleting 2 blanks from a position give a position of an (N-2)-card
  bank cycle? 34->36: 97.0% of cycles (orphans mostly reachable and long: 9,726 of 11,075 reachable, median 1,320
  tricks; `orphans_full36.txt`). 36->38: 99.99% (bank at 38 is mostly closure-built).
* `insert.c` / `insert2.c`: the reverse, generative step: insert 2 blanks into one position of every N-card bank
  cycle (insert2: parents from a file, all positions), keep results that lie on a cycle, compare with the (N+2) bank.

| step | known found | NEW |
|---|---|---|
| 34->36 | 363,409 | 0 |
| 36->38 | 660,236 | 0 |
| 38->40 | 584,988 | 0 |
| 40->42 | 181,520 | 0 |
| 42->44 | 23,987 | 0 |
| 44->46 | 1,641 | 0 |
| 46->48 | 185,148 | 2 |
| 48->50 | 646,805 | 30 |
| 50->52 | 593,428 | 0 |
| new 50 -> 52 | 0 | 7 |

New cycles (verified with process_skeleton.loop_of, not in the bank by key, rewind complete, no deal: all
unreachable): `new_full48.txt` (2, 164 tricks), `new_full50.txt` (30, 31/62 tricks), `new_full52.txt` (7, 31/62
tricks).

## More moves (`insert3.c`: MODE 0 move one blank, 1 insert one blank, 2 insert two blanks)

| move | known found | NEW |
|---|---|---|
| +1 blank 51->52 | 593,436 of 593,468 | 0 |
| move a blank 52->52 | 593,383 | 0 |
| +1 blank 49->50 | 646,996 | 0 |
| +1 blank 47->48 | 185,585 | 0 |
| moves within the new 52s / 50s / 48s (all positions) | - | 0 / the same 30 / 0 |

The bank is closed under all four moves; the 39 new cycles form one closed family (2 at 48 -> 30 at 50 -> 7 at 52).

## Court moves at 52 (`insert4.c`: MODE 3 move a court, MODE 4 swap a court with a blank)

| move | known found | NEW lines |
|---|---|---|
| move a court 52->52 | 592,424 | 6,578 |
| swap court/blank 52->52 | 572,875 | 5,085 |

Verified (`verify_court.py`: loop_of, bank by key, complete rewind): **6,586 distinct new full-deck cycles**, none in
the bank, all unreachable (rewind complete, no deal); 41 tricks (4,911), 82 (1,592), others 42-156.
File `new_court52.txt` (key, pack, n, tricks, reach).

## Shrinking (`shrink.c`)

* 52 cards: 593,436 of 593,468 bank cycles have a 51-card parent (1 blank deleted). The **32 without one have no
  parent at 50, 49 or 48 either** (2, 3, 4 blanks), and **all 32 are reachable from deals** (bank label yes; 31-156
  tricks). 23 of the 32 are reached from other bank cycles by a court move or a court/blank swap.
  File `s52k2_orphans.txt`.
* 36 cards: the 11,075 orphans (no 34-card parent) have no 33- or 32-card parent either (3/4 blanks, 40 positions each).

Of the 258 full-deck bank cycles reachable from deals, 32 are blank orphans and 226 have a 51-card parent; but every
blank orphan is reachable, against 258 of 593,468 (0.04%) overall. Being a blank orphan is a strong marker of
deal-reachable cycles; court moves connect most orphans to the rest. (Correction to the commit message of c5ae680:
the 32 orphans are all reachable, not all reachable cycles are orphans.)

## Exploitation (`exploit.py`)

* Moves (court move, court/blank swap, blank move; all positions) around the 258 deal-reachable full-deck cycles:
  **0 new**: their neighbourhood is already in the bank.
* Closure of the new cycles under the same moves: round 1 from 6,591 -> 1,249 new; round 2 -> 77; round 3 -> 0 (closed).
  All unreachable (rewinds complete).
* `ALL_NEW_52.txt`: all 7917 distinct new full-deck cycles of today (blank growth, court moves, closure).

## Court/court swaps, two moves, closure under all four moves (`insert5.c`, `two.py`, `close4.py`)

| run | tried | new |
|---|---|---|
| court/court swap (different ranks) from every bank cycle | 57M | 2,570 |
| court/court swap from the 7,917 new ones (all positions) | 39M | 5,465 |
| **two moves** (any two of the four) around the 258 deal-reachable cycles | 722M | **0** |
| closure under all four moves, rounds 1-6 | - | 1,008 / 211 / 175 / 152 / 32 / 0 |

All verified and unreachable (rewinds complete). `ALL_NEW_52.txt` now holds **17530** distinct new full-deck cycles.
The deal-reachable cycles are isolated: nothing outside the bank within two moves of any of them.
