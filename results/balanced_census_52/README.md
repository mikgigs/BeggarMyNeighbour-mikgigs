# Balanced census of the standard pack (52 cards)

Every cycle of the 52-card pack whose smaller hand never drops below 18 cards, by the exact census cut into 4,194,880
pieces. How to take part: [`contribute/BALANCED_52.md`](../../contribute/BALANCED_52.md).

| File | Contents |
|---|---|
| [`PROGRESS.md`](PROGRESS.md) | pieces done, CPU time, cycles found (updated daily) |
| [`cycles.txt`](cycles.txt) | every cycle found, in its census start form, with the pieces that found it |
| `returned/` | the raw output of every chunk run: `D piece m0 positions cycles seconds` and `C piece cycle` |

The program: [`code/linux/census_lazy/balanced/lcbal.c`](../../code/linux/census_lazy/balanced/lcbal.c). Its first
piece run is `returned/piece_3252868.txt`, the piece that holds the six-trick cycle of C. D. Long.
