# Longer hands, and an infinite equal deal for 14 standard packs

## The rule
Take any position `P/Q` on a cycle. In one period the first player plays the cards `w`, the second the cards `v`. Put the next `i` periods of its own cards
behind `P` and the next `j` periods behind `Q`, for any `i, j >= 0`. **The new position is on a cycle too, with the same tricks.**

*Why:* the cards that a player plays, one after the other, form an endless sequence that repeats `w`, and the hand is always the next part of it. A card that is
won goes to the end of the hand. In the longer game it is played `i` periods later, and there the sequence asks for the same card. So every trick is the
same as before, and no hand is smaller than before.

The rule needs no short hand, so it holds for every cycle. The cycle of six tricks found by C. D. Long, for example, gets relatives with 71 and 90 cards.

## 14 packs with equal hands
While the long hand plays a block, the hand `J-` plays fixed cards. Blocks that return to themselves in one pass (`T(B)=B`), a blank, and `J-` with the cards
it plays in that pass: then both hands grow together. Which blocks give whole packs is a system of linear equations in whole numbers (`several_packs.py`).

**`deal_14_packs.txt`: 14 standard packs, 728 cards, 364 in each hand, a loop of 78 tricks.** It is the first known infinite deal with equal hands for more than
one standard pack. With the 256 known blocks of this kind up to 99 cards, and a difference of at most 50 cards between the lengthened hands, the solver finds no
solution for 2 to 13 packs. Other constructions may need fewer packs.

Replayed by three programs: `replay.c`, `docs/explained/play.py`, and the one in `several_packs.py`.

## Full pack with 120 cards
`full_pack_120_and_more.txt`: 44 cycles with four Jacks, Queens, Kings and Aces and 120 to 214 cards, from cycles with fewer courts. Loops of 4 or 6 tricks.
One of those with 120 cards has 60 in each hand, so it is an infinite equal deal of the full pack: `---------Q---A---------Q---A---------Q---A---------Q---A----/---K------J--------K------J--------K------J--------K------J-`.

`lengthen.c`: `lengthen t < KEYS` prints the longer games, `lengthen f < KEYS` only those with four courts of each rank.
