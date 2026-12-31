# The map of infinite games: full pack, 36 to 52 cards

Every infinite cycle has exactly one start position, and every start position lies in exactly one numbered **piece**. The maps show
which pieces are searched. Anyone can take a piece: [how to take part](../../contribute/cycle_map/README.md).

| Cards | Pieces | Proved | Finished with or without cuts | Marked heavy | Promising pieces proved | Known cycles |
|---|---:|---:|---:|---:|---:|---:|
| [36](#36-cards) | 7,340,992 | 0.00% | 0.13% | 70 | 0 of 240 | 417,833 |
| [38](#38-cards) | 7,865,344 | 0.0000% | 0.0000% | 139 | 1 of 231 | 696,912 |
| [40](#40-cards) | 8,389,696 | 0.00% | 0.00% | 106 | 0 of 175 | 625,296 |
| [42](#42-cards) | 8,914,048 | 0.00% | 0.00% | 87 | 0 of 136 | 212,494 |
| [44](#44-cards) | 9,438,400 | 0.00% | 0.00% | 63 | 0 of 93 | 32,894 |
| [46](#46-cards) | 9,962,752 | 0.00% | 0.00% | 53 | 0 of 76 | 15,981 |
| [48](#48-cards) | 10,487,104 | 0.00% | 0.00% | 50 | 0 of 68 | 214,895 |
| [50](#50-cards) | 11,011,456 | 0.00% | 0.00% | 46 | 0 of 59 | 677,623 |
| [52](#52-cards) | 11,535,808 | 0.0003% | 11.12% | 44 | 1 of 55 | 625,747 |

- **Proved**: the piece was searched to the end without any cut. All its cycles are known, and it never has to be run again.
- **Finished with cuts**: the search skipped positions by rules learned from known cycles. A cycle can still be hidden there.
- **Marked heavy**: the search without cuts did not finish after a million positions or more, or the piece is estimated above 5,000 million ([sizes](sizes/README.md)). We come back to these with faster
  searches first, and without cuts only where a cycle is likely.
- **Promising**: the piece holds known cycles, or it lies next to such a piece on this map or on the map of a deck one or two cards away.
- The percentages count pieces, not work: the light pieces finish first and the heavy ones take most of the time.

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

