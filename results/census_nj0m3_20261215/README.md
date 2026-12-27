# Census without learned cuts, smallest hand >= 3, 2026-12-12..14

Flags `M0MIN=3 M0MAX=40 SPLITK=14 NOWEIGHT=1` (no J0CUT and no other learned cut), lazycensus22fw.exe (CPU, 20 threads)
+ g35.exe (GPU) on the same unit list (splitgen tag nj0m3).

| Size | Units | Positions | Cycles | Time |
|---|---|---|---|---|
| 32 | 5,997,368 | 12,528,587,554,935 | **0** | 12-12 11:31 - 12-14 20:15; CPU worker 204,259 s; GPU joined 12-14 16:18, 14,004 s |
| 30 | 5,194,488 | 893,153,639,597 | **0** | 12-14 20:15 - 22:32; CPU 8,187 s + GPU 8,434 s |

30 = the v11 exact result (0). So the learned cuts lose no cycle in the m0 >= 3 class at 30 and 32.
34 was run later in resumable pieces: `results/census_nj0m3_34_20261227/`.
