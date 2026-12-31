# How much work is an exact map?

Estimated number of positions of the search without cuts ([program](../../../code/linux/census_lazy/balanced/piece_size.c)), counted with `RANKS=0`.
`36.tsv` and `42.tsv`: every piece of the priority lists, the lightest first. Whole classes, from 1,500 random pieces each (error about 10 %, for 52 up to about 20 %):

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
