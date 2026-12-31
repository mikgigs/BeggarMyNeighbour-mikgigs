# New pieces with two and three Jacks, and 7,438 equal deals of packs with fewer courts (2026-12-31)

The two 81-trick cycles of the standard pack (`results/court_growth_20261231/`) contain a piece with two Jacks that cannot be split. A search by order of
courts around it, up to 28 blanks, gave a whole family (`pieces.txt`, 74 pieces with their images), for example

| Piece | Courts | Blanks |
|---|---|---|
| `--------Q----------A----Q---JAQ-A-A-J` | 9 | 28 |
| `--K---Q----------A----Q---JAQ-A-AJ` | 10 | 24 |
| three Jacks, order of courts `QJAQJAQAAJ` | 10 | 26 |

Every ring of these pieces, alone or with one known block, was built for every pack with at most four cards of a rank, up to 66 cards.

- **432 new cycles** in packs with 10 to 14 courts. **All 207 of even size are reached**, by **7,438 equal deals** at 38 to 60 cards in 22 sets of courts
  (`NEW_DEALS_REDUCED.txt`, by cycle). Most deals: 540, for 4 Aces, 2 Kings, 4 Queens, 4 Jacks at 46 cards.
- **135 new cycles of the full pack** at 57 to 61 cards, all of odd size, from the walks of `code/linux/growth/courts/`.
- In the full pack these pieces give only the four cycles already known: a piece with 10 courts would need a block with exactly the five missing courts, and
  no known block has them.

`new_cycles.txt`: all 567 cycles with their number of tricks; they are in the cycle banks.

**Checked:** all 567 cycles return, and all 7,438 deals are different, have equal hands and the right cards, and enter their cycle, by a second program
written from the rules (`verify.py`).

Programs: `code/linux/segments/blocks/two_jack_search/`; the search of one order of courts is
`results/rings_engines_20261230/two_jack/bsearch_wordj.c`.
