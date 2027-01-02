# Swap games: 4,197 new infinite cycles, 853,957 new equal deals (2027-01-02)

A kind of infinite game that we had not searched for before. One player holds only `J--J-` (or another very short hand), the other player all other cards.
In one pass the short hand wins the whole long hand, and now the other player holds the short hand. Then it goes the other way.
The games built from periodic blocks (paper 3) are different: there the same player keeps coming back to the short hand.

All finds are in **reduced packs: four Jacks and up to 8 other courts**, 9 to 52 cards. **There is nothing new for the full pack so far.** The full pack has
swap games from 35 to 41 cards, which were known: all its known cycles with the short hand `J--J-` at 38 (104) and 40 cards (44) are of this kind.

| Queens, Kings and Aces | New cycles | Reached from equal deals | New equal deals |
|---:|---:|---:|---:|
| 0 | 19 | 0 | 0 |
| 1 | 45 | 29 | 1,922 |
| 2 | 39 | 19 | 1,261 |
| 3 | 64 | 47 | 2,669 |
| 4 | 224 | 132 | 6,535 |
| 5 | 406 | 268 | 15,320 |
| 6 | 384 | 384 | 115,920 |
| 7 | 1,442 | 1,140 | 659,510 |
| 8 | 1,574 | 660 | 50,820 |
| all | **4,197** | **2,679** | **853,957** |

- **Every cycle with an even number of cards is reached from equal deals** (2,679 of 2,679). The other 1,518 have an odd number of cards, so equal hands are not possible.
- The largest has 52 cards: four Jacks, a King, an Ace and 46 blanks. One of its 535 equal deals is `---------------JJ-K-A---J-/-J------------------------`.
- `J--J-` is by far the richest short hand.

## What was searched
Packs with four Jacks. The search builds the long hand card by card, follows the play, and keeps a hand when one pass leads to the exchanged position; then the whole game is played.
- All 1,421 short hands of up to 6 cards with at most two Queens, Kings or Aces: up to 3 such courts in the long hand with 18 blanks, and 4 with 16 blanks.
- All 8,030 short hands of 7 and 8 cards of this kind: up to 3 such courts in the long hand with 18 blanks.
- The 15 short hands that gave a game with up to 2 courts: up to 3 courts and every number of blanks up to 52 cards.
- 18 selected short hands (`J--J-`, `QJ-`, `Q-J-`, `J--Q-J-`, `KJ--Q-J-` and others like them) with 5 courts and 16 blanks, and with 6 courts and 14 blanks. `J--J-` also with 4 courts up to 26 blanks and with 5 up to 33.
- With 7 and 8 courts only parts are done, so more cycles can be expected there.
- **The full pack, up to 52 cards:** the long hands of its known swap games with `J--J-` have 210 different orders of the courts. `swapo` was run for each of them with every distribution of up to 33 blanks. It gives
  420 cycles of 35 to 41 cards, all known before, and **none with 42 to 52 cards**. Other orders of the courts are not searched yet.

## Checks
All cycles were replayed by a second program (`check_cycles.py`). The deals come from complete backward play, and a second program (`check_deals.py`) replayed each: equal hands, the right
cards, and the game enters its cycle after at most 5 tricks. The first 2,237 cycles and 127,814 deals were also confirmed by a third program. None of the cycles was in the bank before.

## Files
`new_cycles.txt.gz` (cards, cycle, tricks), `new_deals.txt.gz` (deals by cycle), `swap.cpp` and `swapg.cpp` (the search; `swapg` also allows other high courts in the short hand after the
exchange), `swapo.cpp` (the same for a fixed order of the courts).
