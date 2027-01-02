# The odd decks: full pack, 25 to 51 cards

Four Jacks, Queens, Kings and Aces, the rest blanks. An odd deck cannot be dealt into two equal hands, but it has infinite cycles all the same. The maps are made and read
like those of the [even decks](../README.md).

- **Solved**, all cycles that exist: [25](map_25.png) · [27](map_27.png) · [29](map_29.png) · [31](map_31.png). At 19, 21 and 23 cards there is no cycle.
- **Open**, the known cycles: [33](map_33.png) · [35](map_35.png) · [37](map_37.png) · [39](map_39.png) · [41](map_41.png) · [43](map_43.png) · [45](map_45.png) · [47](map_47.png) · [49](map_49.png) · [51](map_51.png)

## Where the cycles start

![Where the infinite cycles start, odd decks](all_decks.png)

Each cycle is counted once, at the position with the smallest hand. Each row is one kind of start: the first five cards of the longer hand (`-` = blank, `C` = court) and the number of
cards in the smallest hand.

## How long the cycles are

![How long the infinite cycles are, odd decks](lengths.png)

The numbers are in `<deck>.tsv` and [`lengths.tsv`](lengths.tsv). Drawn by [`odd.py`](../../../contribute/cycle_map/odd.py).
