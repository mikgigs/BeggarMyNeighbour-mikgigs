# The odd decks: full pack, 25 to 51 cards

Four Jacks, Queens, Kings and Aces, the rest blanks. An odd deck cannot be dealt into two equal hands, but it has infinite cycles all the same. The maps are made and read
like those of the [even decks](../README.md).

- **Solved**, all cycles that exist: [25](map_25.png) · [27](map_27.png) · [29](map_29.png) · [31](map_31.png). At 19, 21 and 23 cards there is no cycle.
- **Open**, the known cycles: [33](map_33.png) · [35](map_35.png) · [37](map_37.png) · [39](map_39.png) · [41](map_41.png) · [43](map_43.png) · [45](map_45.png) · [47](map_47.png) · [49](map_49.png) · [51](map_51.png)

## The quick search

The quick search skips positions by rules learned from known cycles, so it does not solve a deck. It is finished for every odd deck from 25 to 41 cards, found every known cycle and **no new one**.

| Cards | Positions | Cycles found | Known before | New | Checked by the full search |
|---:|---:|---:|---:|---:|:---:|
| 25 | 50,239 | 10 | 10 | 0 | ✅ |
| 27 | 787,630 | 10 | 10 | 0 | ✅ |
| 29 | 7,412,412 | 49,968 | 49,968 | 0 | ✅ |
| 31 | 50,721,506 | 410,696 | 410,696 | 0 | ✅ |
| 33 | 322,291,284 | 699,443 | 699,443 | 0 |  |
| 35 | 1,950,964,860 | 451,977 | 451,977 | 0 |  |
| 37 | 10,730,943,529 | 515,764 | 515,764 | 0 |  |
| 39 | not recorded ** | 751,335 | 751,335 | 0 |  |
| 41 | 238,899,889,287 | 406,390 | 406,390 | 0 |  |

\*\* Finished in two parts with two versions of the rules.

## Where the cycles start

![Where the infinite cycles start, odd decks](all_decks.png)

Each cycle is counted once, at the position with the smallest hand. Each row is one kind of start: the first five cards of the longer hand (`-` = blank, `C` = court) and the number of
cards in the smallest hand.

## How long the cycles are

![How long the infinite cycles are, odd decks](lengths.png)

The numbers are in `<deck>.tsv` and [`lengths.tsv`](lengths.tsv). Drawn by [`odd.py`](../../../contribute/cycle_map/odd.py).
