# The map of infinite games: full pack, 24 to 52 cards

Every infinite cycle has exactly one start position, and every start position lies in exactly one numbered **piece**. The maps show
which pieces are searched. Anyone can take a piece: [how to take part](../../contribute/cycle_map/README.md).

**Promising pieces solved: 588 of 2,028.** Promising subpieces of the heavy pieces solved: 0 of 2,930 ([list](subpieces.tsv)).

## Which decks are solved?

Full pack: four Jacks, Queens, Kings and Aces, the rest blanks. *Solved* means that the search without any cut has finished, so every infinite cycle of the deck is known.

| Cards | State | Solved so far | Infinite cycles | |
|---|---|---|---:|---|
| 18, 20, 22 | **solved** | <img src="../../docs/readme/bars/full_24.svg" width="90" height="12" alt="100%">&nbsp;100% | 0 | |
| 24 | **solved** | <img src="../../docs/readme/bars/full_24.svg" width="90" height="12" alt="100%">&nbsp;100% | 10 | |
| 26 | **solved** | <img src="../../docs/readme/bars/full_24.svg" width="90" height="12" alt="100%">&nbsp;100% | 20 | |
| 28 | **solved** | <img src="../../docs/readme/bars/full_24.svg" width="90" height="12" alt="100%">&nbsp;100% | 6,304 | |
| 30 | **solved** | <img src="../../docs/readme/bars/full_24.svg" width="90" height="12" alt="100%">&nbsp;100% | 183,336 | |
| 32 | **solved** | <img src="../../docs/readme/bars/full_24.svg" width="90" height="12" alt="100%">&nbsp;100% | 627,272 | [smallest hand 2](../census_nj0_20261211/), [3 or more](../census_nj0m3_20261215/README.md) |
| 34 | **solved** | <img src="../../docs/readme/bars/full_24.svg" width="90" height="12" alt="100%">&nbsp;100% | 603,849 | [smallest hand 2](../census_nj0_20261211/), [3 or more](../census_nj0m3_34_20261227/README.md) |
| 36 | unsolved | <img src="../../docs/readme/bars/proved_36.svg" width="90" height="12" alt="30%">&nbsp;30.3% | 417,833 known | promising pieces solved: 233 of 277 |
| 38 | unsolved | <img src="../../docs/readme/bars/proved_38.svg" width="90" height="12" alt="27%">&nbsp;26.8% | 696,912 known | promising pieces solved: 133 of 270 |
| 40 | unsolved | <img src="../../docs/readme/bars/proved_40.svg" width="90" height="12" alt="25%">&nbsp;24.6% | 625,296 known | promising pieces solved: 72 of 246 |
| 42 | unsolved | <img src="../../docs/readme/bars/proved_42.svg" width="90" height="12" alt="23%">&nbsp;23.1% | 212,494 known | promising pieces solved: 51 of 229 |
| 44 | unsolved | <img src="../../docs/readme/bars/proved_44.svg" width="90" height="12" alt="22%">&nbsp;22.0% | 32,894 known | promising pieces solved: 32 of 213 |
| 46 | unsolved | <img src="../../docs/readme/bars/proved_46.svg" width="90" height="12" alt="21%">&nbsp;21.0% | 15,991 known | promising pieces solved: 24 of 206 |
| 48 | unsolved | <img src="../../docs/readme/bars/proved_48.svg" width="90" height="12" alt="20%">&nbsp;20.2% | 214,895 known | promising pieces solved: 18 of 200 |
| 50 | unsolved | <img src="../../docs/readme/bars/proved_50.svg" width="90" height="12" alt="19%">&nbsp;19.5% | 677,623 known | promising pieces solved: 14 of 194 |
| 52 | unsolved | <img src="../../docs/readme/bars/proved_52.svg" width="90" height="12" alt="19%">&nbsp;18.8% | 625,749 known | promising pieces solved: 11 of 193 |

*Solved so far* is the share of the pieces of a deck that were searched to the end without any cut. The light pieces come first, so the share of the work is much smaller.

Odd decks cannot be dealt equally; they have [maps of their own](odd/README.md).

## Solved by length

All infinite cycles of up to **12 tricks** are known, for the full pack at every size from 16 to 78 cards at once. This search goes by the order of the courts, not by pieces, and uses no learned rule ([details](../court_orders_20261230/README.md)).

## Where the cycles are

![Where the infinite cycles start, all decks](cycles/all_decks.png)

Every cycle is counted once, at its start: the position with the smallest hand. Each row is one kind of start: the first five cards of the longer hand
(`-` = blank, `C` = court) and the number of cards in the smallest hand.

- **Every known cycle starts with a blank in the longer hand.** In the solved decks this holds for all cycles that exist.
- **Most cycles come down to a hand of two cards.** The other kinds appear in a few decks each, and their smallest hand can be as large as 22 cards.
- **The kinds change with the pack.** From 28 to 36 cards the most common starts have their first court as the third card. From 38 cards on, a run of at least five blanks leads.
- In the open decks the picture shows what is known, and the searches so far went mostly to the places where cycles were expected. An empty field there is not proved empty.

One map for each deck, with the number of cycles in every field:

| Solved | Open |
|---|---|
| [24](cycles/map_24.png) · [26](cycles/map_26.png) · [28](cycles/map_28.png) · [30](cycles/map_30.png) · [32](cycles/map_32.png) · [34](cycles/map_34.png) | [36](cycles/map_36.png) · [38](cycles/map_38.png) · [40](cycles/map_40.png) · [42](cycles/map_42.png) · [44](cycles/map_44.png) · [46](cycles/map_46.png) · [48](cycles/map_48.png) · [50](cycles/map_50.png) · [52](cycles/map_52.png) |

Drawn by [`cycles.py`](../../contribute/cycle_map/cycles.py).

## How long the cycles are

![How long the infinite cycles are, all decks](cycles/lengths.png)

The same known cycles, sorted by the number of tricks until the same position returns.

- **Six lengths hold 93 % of all known cycles:** 60, 66 and 72 tricks, and half of each, 30, 33 and 36.
- **The large groups come back in larger packs.** Put six more blanks in front of the long hand, and a cycle of 60 tricks becomes one of 66. Twelve more make it 72.
  This was checked for every cycle of 60 tricks at 30, 32 and 34 cards: each one gives a different cycle at 36, 38 and 40 cards, and again at 48, 50 and 52. The next step gives [1,377,876 new cycles at 72, 74 and 76 cards](../added_blanks_20270101/README.md).
- **The very long cycles are at 36 cards**, with up to 8,658 tricks.

The numbers are in [`lengths.tsv`](cycles/lengths.tsv); [`add_blanks.c`](../../contribute/cycle_map/add_blanks.c) repeats the check.

## The quick search: every deck up to 42 cards

The quick search goes through **all** pieces of a deck, but skips positions by rules learned from known cycles. It is finished for every deck from 24 to 42 cards. It found every known
cycle and **no new one**. In the decks that are also solved, both searches give the same cycles. It proves nothing by itself: a cycle of an unknown kind could be missed.

| Cards | Positions | Cycles found | Known before | New | Checked by the full search |
|---:|---:|---:|---:|---:|:---:|
| 24 | 11,758 | 10 | 10 | 0 | ✅ |
| 26 | 211,551 | 20 | 20 | 0 | ✅ |
| 28 | 2,553,414 | 6,304 | 6,304 | 0 | ✅ |
| 30 | 19,827,320 | 183,336 | 183,336 | 0 | ✅ |
| 32 | 128,617,847 | 627,272 | 627,272 | 0 | ✅ |
| 34 | 801,456,439 | 603,849 | 603,849 | 0 | ✅ |
| 36 | 4,639,662,040 | 417,833 | 417,833 | 0 |  |
| 38 | 24,176,353,321 | 696,912 | 696,912 | 0 |  |
| 40 | 649 thousand million * | 625,296 | 625,296 | 0 |  |
| 42 | 271,455,980,170 | 212,494 | 212,494 | 0 |  |

\* Run with an earlier version of the rules, which visits more positions.


The odd decks have the same table on [their page](odd/README.md#the-quick-search). Decks of 43 to 52 cards follow.

## The unsolved decks

| Cards | Pieces | Proved | Finished with or without cuts | Marked heavy | Promising pieces proved | Known cycles |
|---|---:|---:|---:|---:|---:|---:|
| [36](#36-cards) | 7,340,992 | 30.33% | 100.00% | 15 | 233 of 277 | 417,833 |
| [38](#38-cards) | 7,865,344 | 26.83% | 100.00% | 107 | 133 of 270 | 696,912 |
| [40](#40-cards) | 8,389,696 | 24.63% | 100.00% | 155 | 72 of 246 | 625,296 |
| [42](#42-cards) | 8,914,048 | 23.12% | 100.00% | 171 | 51 of 229 | 212,494 |
| [44](#44-cards) | 9,438,400 | 21.95% | 21.95% | 178 | 32 of 213 | 32,894 |
| [46](#46-cards) | 9,962,752 | 20.99% | 20.99% | 178 | 24 of 206 | 15,991 |
| [48](#48-cards) | 10,487,104 | 20.17% | 20.17% | 180 | 18 of 200 | 214,895 |
| [50](#50-cards) | 11,011,456 | 19.45% | 19.45% | 180 | 14 of 194 | 677,623 |
| [52](#52-cards) | 11,535,808 | 18.83% | 46.98% | 181 | 11 of 193 | 625,749 |

- **Proved**: the piece was searched to the end without any cut. All its cycles are known, and it never has to be run again.
- **Finished with cuts**: the search skipped positions by rules learned from known cycles. A cycle can still be hidden there.
- **Marked heavy**: the search without cuts did not finish after a million positions or more, or the piece is estimated above 5,000 million ([sizes](sizes/README.md)). We come back to these with faster
  searches first, and without cuts only where a cycle is likely.
- **Promising**: the piece holds known cycles, or it lies next to such a piece on this map or on the map of a deck one or two cards away, or the same place holds cycles in any other deck.
- The percentages count pieces, not work: the light pieces finish first and the heavy ones take most of the time.

**What is proved so far.** Every piece of the nine unsolved decks was tried without cuts up to 10,000 positions. Between 19 and 30 % of the pieces of each deck ended within this limit,
19.1 million pieces in all, and none of them holds an infinite cycle. They hold only a small part of the work. The next pass estimates the size of every piece that did not end, and searches those that should fit up to 1 million positions.

**Why some pieces are called promising.** Infinite cycles do not spread evenly over the map. They crowd in a few pieces, and the same places hold cycles in deck after deck: at 52 cards all 625,749 known
cycles start in 22 of the 11.5 million pieces. So three kinds of pieces are searched first: those that hold known cycles, because there may be more in them; their neighbours on the map; and the places
that hold cycles in any other deck. This is an order of work, not a proof: a deck is solved only when all its other pieces are finished too.

## How heavy is each field?

![Heat map of the weight, all decks](weights/all_decks.png)

The colour is the median number of positions of up to 12 random pieces of each field, estimated without cuts; a pale field can still hold a few heavy pieces. One picture per deck and
the numbers: [`weights/`](weights/), drawn by [`weights.py`](../../contribute/cycle_map/weights.py).

## What is searched

On the maps the columns are the smallest hand of the cycle, and the rows are the first five cards of the longer hand (`-` = blank,
`C` = court). The two rows at the bottom ("short") are the starts where the shorter hand moves first, or both hands are equal.
A red dot or an orange square marks a field with at least one such piece.

## 36 cards

![Map of the 36-card pack](map_36.png)

## 38 cards

![Map of the 38-card pack](map_38.png)

## 40 cards

![Map of the 40-card pack](map_40.png)

## 42 cards

![Map of the 42-card pack](map_42.png)

## 44 cards

![Map of the 44-card pack](map_44.png)

## 46 cards

![Map of the 46-card pack](map_46.png)

## 48 cards

![Map of the 48-card pack](map_48.png)

## 50 cards

![Map of the 50-card pack](map_50.png)

## 52 cards

![Map of the 52-card pack](map_52.png)

