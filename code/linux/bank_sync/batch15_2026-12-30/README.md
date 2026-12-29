# Batch 15 (2026-12-30): 56 full-pack cycles

The search by order of courts (method of C. D. Long) found 12 cycles: 8 of 10 tricks at 40-43 cards and 4 of 18 tricks
(9 with the players exchanged) at 64-72. Changing their blank gaps and filling their free courts in every way gives 56:

| Cards | Pattern | Skeletons | Cycles | Tricks | Equal deals |
|---|---|---|---|---|---|
| 40, 41, 42, 43 | `**Q*QQ*KJ/J*JJ*QK` | 1, 2, 2, 1 | 6, 16, 16, 6 | 10, 20 | 40: 370, 42: 1,090 |
| 64-72 | `*QAQQKJJA/JA*AQKJ` | 12 | 12 | 18, 36 | 64: 15, 66: 100, 68: 31, 70: 88, 72: 16 |

Long's six-trick cycle at 52 has no such neighbours.

- `grow.py FILE SECONDS`: all skeletons reached by small gap changes (up to three gaps by 1, one gap by 2 to 4), repeated until nothing new.
- `fill.py`: every rank filling that lies on a cycle (run it in this folder; it writes `b15.raw`).
- `g10.grown`, `g18.grown`: the skeletons. `cycles.txt`: `key tricks`. `equal_deals.txt`: `deal key`, 1,710 deals from complete
  backward play, each replayed with a second program.
