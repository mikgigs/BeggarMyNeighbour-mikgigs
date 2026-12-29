# Crossing states: cutting a cycle anywhere, and a direct search for the pieces (2026-12-29)

Paper 3, version 2, Sections 8 and 9.

**Cut.** Take one hand as the tape. A boundary is a place between two of its cards; it is crossed when the card behind it is
about to be played. Its image one lap later is phi(i) = i + (cards in the tape now). The crossing sequence = the states
(other hand, pile) at the boundary, its image, and so on.

**Splicing theorem.** What happens between two boundaries depends only on the cards between them and the left sequence. So
pieces with matching sequences can be joined in any way, and the result is a cycle. If the state is constant, any
concatenation of periodic pieces is a cycle. The rings (`../blocks/`) are the constant state other hand `-`, pile `-J`,
written `-:-J`.

**Free courts.** A court that never wins a trick is written `*`. In a combination it needs a penalty above the most blanks
paid to it before the reply, over every card that ever takes its place.

## Results
| Smallest hand | new full-pack cycles | skeletons | patterns | cards |
|---|---|---|---|---|
| `Q--` | 66,600 | 3,951 | 128 | 48-78 |
| `J-` (not rings) | 62,642 | 44,950 | 8,590 | 53-78 |
| `-J-` | 1,172 | 1,172 | 61 | 57-78 |
| all | **130,414** | 50,073 | 8,779 | |

- **48 at 52 cards** (48: 6, 49: 18, 50: 36, 51: 48), all of one frame, 45 tricks, smallest hand `Q--`. So "every smallest
  hand of the full pack ends `J-`" (TAILJ, `../anchors/`) is false from 48 cards on.
- The same search gives 3,180 cycles at 33-42 cards; all were known.
- **No new equal deal:** complete rewinds of all 2,135 even ones at 48-60 cards (`rewind_new_even_48_60.txt.gz`). Control:
  Long's cycle gives its 181 states and 19 deals. Above 60 not rewound.
- Also 1,750 new cycles at odd sizes 33-41, joined from pieces of known cycles.
- All are in `results/cycle_bank/` (batches 13 and 14).

## Frames, new definition
**Frame = short hand + set of pieces** (`frames.py`). Short hand: the constant state that cuts the tape into the most pieces,
written `other hand:pile`. Piece: its courts without blanks, free courts `*`, least over all its laps. The order of the
pieces is not part of the frame. Finer than the frames of paper 2, so the two counts are not comparable.
- Rings: 19,659 skeletons, all of exactly 3 pieces, **88 frames**.
- 48 other known skeletons: 3 pieces, 6 frames. 86 known skeletons are not cut by a constant state.
- New cycles: all of exactly 4 pieces, **2,877 frames**, none known before (`frames_new.tsv`): `--:-Q` 1, `-J-:-` 62,
  `Q--:--` 26, `-:---J` 2,788. All cycles at 48-52 are `--:-Q **J + J + KKKJ + QQ*Q**J`.
- None of the 8,779 patterns is among the 208 known ones.

## Checks
- Joining pieces of different known skeletons at equal sequences: 3,000 of 3,000 cycle; the same tape started at another
  card: 68 of 3,000 (`t1.py`).
- Minimum-rank rule on 76 odd skeletons: 145,890 predicted cycles all cycle, 4,050 predicted ends all end (`pred.py`).
- `psearch.c` at the ring state against the strict blocks: none missing (710 at <= 4 blanks; 9,717 at <= 6 blanks and 13 courts;
  32,831 at <= 8 blanks and 8 courts); 20,000 filled samples per run are all strict (`ctl2.py`).
- 10,933 of the new cycles, all up to 60 cards included, replayed by a second program written from the rules (`indep.py`).

## What was searched
- States: all 355,769 with 1-6 cards outside the tape. 1-5 cards: 10 blanks and 5 courts; 6 cards: 8 and 4. 66 states and
  the ring state have pieces (`live_states_66.txt`); with 1-3 cards only the ring state.
- Pieces of the 66 (`pieces_66_states.txt.gz`): complete to 20 blanks / 6 courts and to 16 / 8; 48 states to 12 / 11.
- Rings of two or more pieces, full pack, at most 78 cards (`comb2.py`).
- Known cycles: the 66,450 even ones at 28-42 that are not rings are 105 skeletons; 80 share a sequence with another. Rings and
  the others share none (`loose.py`). Joining all known pieces gives no new even cycle up to 52 cards (`wide3.py`, complete).

## Limits
- Constant states only, at most 6 cards outside the tape, pieces up to the sizes above. A ring with one larger piece is missed.
- One hand is the tape. Cycles with two long hands (Long's) need a cut through both hands: not done.

## Programs
`psearch.c` (`B C [NODECAP]`, states on stdin; build `gcc -O3 -march=native -fopenmp`), `sig.py` (states), `comb2.py` (rings),
`toskel.py`, `fill.py` (rank fillings), `../../cyckeys.c` with MAXN 128, `frames.py`, `frsum.py`, `classify.py`, `rew.py`
(rewind), `indep.py`, `xseq.c`, `graph.py`, `mix.py`, `loose.py`, `wide3.py`, `full.py`, `bound.py`, `pred.py`, `ctl2.py`. The Python scripts read their
lists from the working directory.

## 2026-12-30: long hands, and states with 7 cards (in progress)
- **Cycles with two long hands are one piece.** Long's cycle and the 18 long-hand skeletons of bank batch 15, cut at every boundary of
  either hand: no state or sequence comes back within a cycle, and no two of the 19 share one (`share.py`,
  `skeletons_long_hands_check.txt`; its other 3 skeletons are the control, `Q--` at 52, 4 pieces each). Splicing cannot extend them.
- **6 cards outside the tape**, all 304,297 states again with pieces to 10 blanks / 5 courts: 6 more live states
  (`live_states_6cards_new_6.txt`). They are not in the 66 above.
- **7 cards**, all 2,041,897 states with pieces to 8 blanks / 4 courts: 43 live states (`live_states_7cards_43.txt`).
- Pieces to 14 blanks / 6 courts at these 49 states: no full-pack ring of two or more pieces up to 78 cards.
- Running: 7 cards to 10 / 5; larger pieces (16 / 8, 20 / 6, 12 / 11) at the new states.
