# How much work is an exact map?

Estimated number of positions of the search without cuts ([program](../../../code/linux/census_lazy/balanced/piece_size.c)), counted with `RANKS=0`.
`36.tsv` to `52.tsv`: every piece of the priority lists, the lightest first. Whole classes, from 1,500 random pieces each (error about 10 %, for 52 up to about 20 %):

| cards | smallest hand | positions | pieces below 10^8 positions | their share of the work |
|---|---|---|---|---|
| 36 | 2 | 6.2 x 10^13 | 74 % | 0.1 % |
| 36 | 3-17 | 8.4 x 10^14 | 82 % | 7 % |
| 42 | 2 | 5.5 x 10^15 | 71 % | less than 0.1 % |
| 42 | 3-17 | 7.7 x 10^16 | 41 % | less than 0.1 % |
| 52 | 2 | 7.8 x 10^17 | 70 % | less than 0.1 % |
| 52 | 3-17 | 1.5 x 10^19 | 25 % | less than 0.1 % |
| 52 | 18-26 | 3.5 x 10^17 | 60 % | less than 0.1 % |

So most pieces are light and nearly all the work is in the heavy ones. The whole deck of 36 cards is within reach; the whole deck of 52 without cuts is not.

## Weight classes

Share of all pieces of the deck that lie below a limit, and the positions it takes to finish all of them (estimated from 1,500 random pieces a class):

| pieces below | 36 cards | 42 cards | 52 cards |
|---|---|---|---|
| 10^7 positions | 63 % (5.4 x 10^12) | 39 % (3.1 x 10^12) | 31 % (3.3 x 10^12) |
| 10^8 | 82 % (5.9 x 10^13) | 52 % (5.1 x 10^13) | 38 % (4.2 x 10^13) |
| 10^9 | 97 % (4.5 x 10^14) | 68 % (6.7 x 10^14) | 48 % (5.2 x 10^14) |
| 5 x 10^9 | 99.9 % (8.4 x 10^14) | 81 % (3.4 x 10^15) | 56 % (3.0 x 10^15) |
| 10^12 | 100 % (8.9 x 10^14) | 100 % (9.0 x 10^16) | 88 % (6.6 x 10^17) |

With `SECS=0.002` the program weighs 300 to 500 pieces a second on one core. It prints `W piece positions error%`.
