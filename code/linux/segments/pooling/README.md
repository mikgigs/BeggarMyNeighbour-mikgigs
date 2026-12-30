# One pool of pieces for all packs

Results: `results/pooled_pieces_20261230/`. All programs read cycles `leader/other`, one per line, on standard input.

| Program | What it does |
|---|---|
| `cut2.c` | cuts a cycle at every recurring boundary of each hand: pieces per lap, different sequences, longest period, repeats, constant ones, ring state. `sum.py` counts the kinds |
| `sk.c` | writes a cycle as a skeleton: courts that never win become `*` |
| `cut3.c`, `cut3s.c` | with any argument: list of the pieces (state sequence before, after, one lap later, period, cards); `s` = skeletons |
| `swap.c`, `swaps.c` | `./swaps PIECES 2 300`: puts every other fitting piece into every cycle (`swaps.c`: build with `-DMX=78`, the largest pack) |
| `cyckeys_128.c`, `cyckeys_star.c` | the bank key of a cycle, up to 128 cards; the second reads `*` |
| `fill.c` | `./fill CAP`: all fillings of the `*` with 4 J, 4 Q, 4 K, 4 A |
| `indep.py` | replays cycles to an exact repeat, written from the rules |

PIECES is the sorted output of `cut3s e`, only the lines whose first two fields occur more than once.
