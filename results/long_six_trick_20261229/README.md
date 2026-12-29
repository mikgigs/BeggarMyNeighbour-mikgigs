# The six-trick cycle of the standard pack (C. D. Long, 2026)

Long, C. D. (2026). *The unique shortest rank-state cycle in Beggar-My-Neighbour: Six tricks and 38 individual plays*. Hexagon. https://hexagonmath.org/abs/2611.00846v1

This paper proves that the shortest cycle of the standard 52-card pack has **6 tricks and 38
card plays**, and that it is unique up to phase and exchange of the players. This cycle was **not in our cycle bank**.
It is added here, with every equal deal that enters it.

## The cycle

Key in the bank (least position on the cycle): `----J-K-J--AK-----J----J-/QK-A-----Q---Q-A---QK-A----`, 6 tricks, reach `yes`.

The paper's position, `K-A-----Q---Q-A---QK-A-----Q--/-J-K-J--AK-----J----J-` (30 and 22 cards), returns after six
tricks with piles of 4, 6, 4, 15, 5 and 4 cards. The six states are in [`cycle_states.txt`](cycle_states.txt).

## Equal deals

19 deals with 26 cards each enter the cycle, after 1 to 3 tricks ([`deals_26_26.txt`](deals_26_26.txt), also
`results/standard_pack/deals_cycle_E.txt`), for example the paper's deal
`A---QK-A-----Q---Q-A---QK-/-----J----J-K-J--AK-----J-`. None of them was in our list of 8,064 equal deals; the list
now has **8,083 deals in 259 cycles**.

The backward component, computed again here from the rules alone
([`backward_component.py`](backward_component.py), Python, no other package), has **181 states**, at most **4 tricks**
from the cycle, **19 of them 26-26**, as in the paper ([`backward_component.txt`](backward_component.txt)). The 19
deals were replayed by `code/verify_deals.py` and `contribute/check_deals.py`: all infinite.

## Where it sits among the known cycles

- **No free court.** Every court ends a trick somewhere on the cycle, so its skeleton is the cycle itself. Pattern
  `JKJAKJJ/QKAQQAQKA`: all four Jacks in one hand, all four Queens in the other. It is not among the patterns of the
  full pack (census at 24-52 and rings at 54-78).
- **No frame.** The frames of paper 2 split one hand into three blocks that end with a Jack. Here one hand has four
  Jack blocks and the other has no Jack.
- **Both hands stay long.** Its smallest hand has 22 cards. Over all 9,482,988 full-pack cycles of the bank up to 52
  cards, the smallest hand is never longer than 17 ([`smallest_hand_fullpack_bank.tsv`](smallest_hand_fullpack_bank.tsv)):
  2 cards (the short hand `J-`) for 99.1 %, 3-10 cards for the rest except 1,590 cycles at 42 cards with 17.
- **It has no relatives at other sizes.** The paper shows that its order of courts closes only with 36 blanks.
- **It is shorter than every cycle we had.** The shortest full-pack cycles at 52 in the bank had 12 tricks.

## Why the searches missed it

All our searches of the full pack start from a short hand: the census enumerates cycles from their smallest hand,
which it takes a few cards long; the rings and blocks are built against `J-`, and the other class against short hands of 3-10 cards.
A cycle whose hands never drop below 22 cards is outside all of them, and the census of the full pack is therefore not
exhaustive for all cycles. Long's method works the other way: it fixes the order of courts and the winners of a given
number of tricks and solves for the blanks, so it finds cycles of a given length whatever the size of the hands.
