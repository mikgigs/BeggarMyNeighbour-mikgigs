# The map of infinite games: full pack, 24 to 52 cards

Every infinite cycle has exactly one start position, and every start position lies in exactly one numbered **piece**. The maps show
which pieces are searched. Anyone can take a piece: [how to take part](../../contribute/cycle_map/README.md).

**Promising pieces solved: @PROMISING@.** Promising subpieces of the heavy pieces solved: @SUBPIECES@ ([list](subpieces.tsv)).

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
@UNSOLVED@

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
| @SOLVEDLINKS@ | @OPENLINKS@ |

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
@TABLE@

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

@MAPS@
