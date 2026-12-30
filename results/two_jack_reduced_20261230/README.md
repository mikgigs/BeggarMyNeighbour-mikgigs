# The two-Jack piece in packs with fewer courts: 1,074 new cycles, 22,770 new equal deals (2026-12-30)

The piece with two Jacks that cannot be split (`KQ*KQJ*Q**J`, see `results/rings_engines_20261230/two_jack/`) gave 768 new deals of the standard pack.
Here all its known fillings and spacings, up to 24 blanks, are played alone or joined with one piece with one Jack, for packs with fewer courts.

- **1,074 cycles that no bank had**, 35 to 59 cards, 30 sets of courts.
- 554 of them have an even size, and **every one is reached from equal deals: 22,770 deals**. The other 520 have an odd size.

| Cards | Cycles reached | Equal deals |
|---|---:|---:|
| 36 | 19 | 2,380 |
| 38 | 22 | 536 |
| 40 | 17 | 280 |
| 42 | 136 | 6,048 |
| 44 | 234 | 6,748 |
| 46 | 56 | 1,602 |
| 54 | 11 | 1,638 |
| 56 | 41 | 2,988 |
| 58 | 18 | 550 |

`new_cycles_full_pack_odd.txt`: 91 further new cycles of the full pack at odd sizes, 37 to 61 cards, found by changing one or two cards of known cycles.

## Checks
- All even cycles were rewound completely.
- Every deal replayed by two programs written from the rules, and found to enter the cycle it is listed under. All cycles replayed.

```
python3 results/rings_reduced_20261230/enter.py results/two_jack_reduced_20261230/NEW_DEALS_TWO_JACK.txt
```

These cycles are not yet in the bank files; they will be merged with the next batch.
