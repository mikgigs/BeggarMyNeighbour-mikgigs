# Balanced hunt (learned cuts, budget per piece; not exhaustive) of the full pack at 52 cards: progress

Pieces done: **1,186,368 of 4,194,880** (28.2813 %); complete chunks: 1,159 of 4,097.
CPU time of the pieces done: 14.6 hours (one thread). Positions: 1.648e+13. Of the pieces returned, 968,270 are finished and 218,098 have work left (0 open work items; pieces stopped by a budget without SPLIT count here until a rerun with a larger budget finishes them).

Cycles found: 0 (listed in [`cycles.txt`](cycles.txt), with the pieces that found them).

Estimated total: 52 CPU-hours (one thread), from the mean of 1,186,368 pieces.

![Cost map](costmap.png)

![Chunk map](map.png)

| chunks | count |
|---|---:|
| free | 1,940 |
| claimed | 998 |
| done, under 10 min | 1,159 |
| done, 10-60 min | 0 |
| done, 1-10 h | 0 |
| done, over 10 h | 0 |

