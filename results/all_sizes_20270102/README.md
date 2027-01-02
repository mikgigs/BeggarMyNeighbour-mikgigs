# The full pack has an infinite game at every size from 24 cards on

Full pack of n cards: four Jacks, four Queens, four Kings, four Aces and n-16 blanks. The two hands may have any sizes.

**Theorem.** The full pack of n cards has an infinite game if and only if n >= 24.

This answers the open problem "All large sizes" of paper 2. It says nothing about equal hands: for which n an *equal* deal is infinite stays open beyond the known sizes.

## n >= 459: proof by the gap formula

Use the gap formula of paper 3 with one court c of penalty p on the short hand and the other 15 courts, penalties q_1, ..., q_15, on the long hand. Put w_t = 2^(l_t - 1), and let the weight w_t belong to the court q_(t-1), from which it takes r_(t-1) = 2(s - q_(t-1) + p) + 1. Write W for the sum of the weights and A for the sum of the products q_(t-1) w_t. Adding the gaps, the courts and the remaining blanks gives

    n = (4W - 29) s - 4A + p(4W - 30) + 2W + 41.

Take W = 20. With all weights 1 the sum is 15; the extra 5 comes either from weights 2 on five courts, or from a weight 4 on one court and weights 2 on two others. All other weights are 1. All penalties together are 40, so A = 40 - p + B, where B is the sum of the extra weights times their penalties. Then

    n = 51 s + 54 p - 4B - 79.

1. *B takes every value from 5 to 20, for every p.* Five different courts with weight 2 give every sum from 7 to 18. One weight 4 on a Jack and weights 2 on two courts give 5 (three Jacks) and 6 (two Jacks and a Queen). One weight 4 on an Ace and weights 2 on two courts give 19 (an Ace and a King) and 20 (two Aces). At least three courts of each rank are on the long hand, so these choices exist for every p.
2. *The condition of the formula holds for s >= 8.* It is r w >= p + s + 1. With w >= 1 it follows from 2(s - q + p) + 1 >= p + s + 1, that is s >= 2q - p, and 2q - p <= 7.
3. *All remainders modulo 51 occur.* n = 3p - 4B - 79 modulo 51. The numbers 4B - 3p for p = 1, 2, 3, 4 have the remainders 1, 2, 3, 0 modulo 4, and run from 17 to 77, 14 to 74, 11 to 71 and 8 to 68. So they contain every integer from 14 to 71, which is 58 numbers in a row.
4. For each remainder s can grow by 1 without end, which adds 51 cards. The smallest sizes reached at s = 8 give every n >= 459. QED

## 24 <= n <= 458: one game for each size

`games_24_1500.txt.gz` has one position on a cycle for every n from 24 to 1,500 (`n hand/hand`, the first hand leads). Up to 78 cards they come from the cycle bank; from 133 cards on mostly from the gap formula; the others from adding blanks to known cycles (`fill.cpp`, `hit.cpp`).

## n <= 23: none

- n = 16: without blanks no penalty is ever paid, so the first trick never ends before a hand is empty.
- n = 17: the only blank is the last card of every trick, so after a trick it is the last card of the winner's hand. The next trick ends only when this blank is paid. Its holder has then no card left and loses.
- n = 18 to 23: complete search (paper 2).

## Checks

- `table.py` builds 320 games of the proof (all p, all B, five values of s): the numbers of cards agree with the formula.
- `play.cpp` plays all of them and the table of 1,477 games card by card until the position returns: no exception.
- `play2.py`, written separately, plays the table again: 1,477 of 1,477.
- `check/` (`gen.py`, `pl.cpp`), a third check written separately from the statement of the gap formula: number of cards and condition for all p, all B and s = 8 to 59; one game per size from 459 to 2,900, 2,442 of 2,442 return; the table again, 1,477 of 1,477. Not repeated there: the complete searches for 18 to 23 cards.
