# New pieces for the full pack: 6,586 cycles, 1,766 equal deals (2026-12-30)

| Cards | New cycles reached | New equal deals |
|---|---:|---:|
| **52** (`two_jack/`) | **12** | **768** |
| 54 | 16 | 606 |
| 56 | 4 | 48 |
| 58 | 10 | 104 |
| 60 | 38 | 240 |
| all | 80 | 1,766 |

All new cycles: 6,586, of which 144 have an even size (80 reached, 64 not; all rewound completely) and 6,442 an odd size (no equal deal possible).
All deals by cycle: `NEW_DEALS.txt`.

## Method
- `bsearch_word.c` fixes the court order of a loop piece (`*` = a court that never wins) and tries every spacing of the blanks, in seconds to
  about a minute per order. Control: up to 20 blanks it finds every known piece of the nine engines.
- `two_jack/edit.cpp` changes one card of a known cycle at every trick, with no assumption on the form of the result.
- The pieces are joined into rings, named by `cyckeys`, compared with the banks, rewound completely, and every deal is replayed by `dealck.c`.

## Finds
- **A piece with two Jacks that cannot be split**, `KQ*KQJ*Q**J`: 12 new cycles of the 52-card pack, all reached. See `two_jack/README.md`.
- **Two new engines, without free courts:** `--------K---------A----K---AKAAJ` (`KAKAKAAJ`) and `--------K---------Q----K---Q-KQQJ` (`KQKQKQQJ`),
  with 0-3 and 0-1 blanks before the Jack. Their rings are reached at 54-60 cards.
- The other pieces known before have 24 court orders, 16 of them with 7 courts or more.

## Coverage
Done: all orders one court away from the known ones (22-26 blanks), and the known big orders with a second Jack in every place (22-24 blanks).
Part done: all orders with 7 courts (26 blanks) and 8 courts (24 blanks), and short orders with two or three Jacks.

Files: `new_cycles_all.txt` (`cycle tricks`), `even_rewound.txt` (`cycle deals`), `NEW_DEALS.txt`, `blocks_known_32417.txt`, `new_blocks_1.txt`, programs.

## Check the deals

From the top folder of the repository (plain Python, no packages needed):

```
python3 code/verify_deals.py results/rings_engines_20261230/NEW_DEALS.txt
python3 code/verify_deals.py results/standard_pack/deals_52_all.txt
```

It plays every deal until a position repeats, and stops with an error at any deal that does not repeat.
