# Court-count correlation, step 1 (2026-12-06 19:50)

Cycles used: 1 each 59, 2 each 558, 3 each 3867, 4 each 1500 (4 each: 500 sampled per reach class)

## A. Piles shared across court counts

Share of the c-cycle piles (distinct per cycle, only those possible at c') found on c'-cycles, against a random-play vocabulary of the same size. Ratio > 1: cycles at c and c' share more piles than ordinary play explains.

| from c | to c' | piles | in c'-cycles | in random play | ratio | cycles with every pile in c'-cycles |
|---|---|---|---|---|---|---|
| 2 | 1 | 2,302 | 22.2% | 22.5% | 0.98 | 0/558 |
| 3 | 1 | 38,887 | 19.1% | 19.0% | 1.01 | 0/3867 |
| 3 | 2 | 100,096 | 84.5% | 37.5% | 2.25 | 0/3867 |
| 4 | 1 | 10,655 | 32.1% | 32.2% | 1.00 | 0/1500 |
| 4 | 2 | 24,473 | 95.2% | 39.6% | 2.40 | 199/1500 |
| 4 | 3 | 39,637 | 69.9% | 26.4% | 2.65 | 10/1500 |

Most common piles of 4-each cycles that never occur on 3-each cycles (possible at 3):

- `-------------------J-` on 278 cycles
- `----Q-A-J-` on 29 cycles
- `--------J-` on 17 cycles
- `-------------Q--` on 17 cycles
- `----------------Q-J-` on 17 cycles
- `----------------KJ-` on 13 cycles
- `-------------K---` on 13 cycles
- `----Q-J-` on 9 cycles
- `-K-Q-Q-AA-KJ-` on 7 cycles
- `-A-Q-Q-KA-KJ-` on 7 cycles
- `-K-QA-A-K-QJ-` on 7 cycles
- `-A-QA-K-K-QJ-` on 7 cycles

## B. Removing one court of each rank

Positions = distinct results over all c^4 choices; inf = infinite; in bank = on a known (c-1)-cycle; baseline = the same cards shuffled. 'cycles any' = source cycles with at least one infinite result.

| c -> c-1 | reach | variant | positions | infinite | in (c-1)-bank | baseline infinite | ratio | cycles any / baseline |
|---|---|---|---|---|---|---|---|---|
| 4 -> 3 | no | court only | 100,812 | 0.00% | 0.00% | 0.00% | 0.0 | 0/500 vs 0/500 |
| 4 -> 3 | no | court + paying blanks | 81,407 | 0.26% | 0.08% | 0.00% | 211.0 | 44/500 vs 0/500 |
| 4 -> 3 | odd | court only | 101,920 | 0.00% | 0.00% | 0.00% | 0.0 | 0/500 vs 0/500 |
| 4 -> 3 | odd | court + paying blanks | 81,242 | 0.39% | 0.11% | 0.00% | 314.0 | 74/500 vs 0/500 |
| 4 -> 3 | yes | court only | 100,856 | 0.00% | 0.00% | 0.00% | 0.0 | 0/500 vs 0/500 |
| 4 -> 3 | yes | court + paying blanks | 80,688 | 0.46% | 0.19% | 0.00% | 375.0 | 142/500 vs 0/500 |
| 3 -> 2 | no | court only | 12,060 | 0.00% | 0.00% | 0.00% | 0.0 | 0/174 vs 0/174 |
| 3 -> 2 | no | court + paying blanks | 10,071 | 0.00% | 0.00% | 0.00% | 0.0 | 0/174 vs 0/174 |
| 3 -> 2 | odd | court only | 136,245 | 0.00% | 0.00% | 0.00% | 0.0 | 0/1891 vs 0/1891 |
| 3 -> 2 | odd | court + paying blanks | 74,370 | 10.21% | 10.21% | 0.00% | 3798.0 | 961/1891 vs 2/1891 |
| 3 -> 2 | unknown | court only | 2,493 | 0.00% | 0.00% | 0.00% | 0.0 | 0/40 vs 0/40 |
| 3 -> 2 | unknown | court + paying blanks | 2,148 | 0.00% | 0.00% | 0.00% | 0.0 | 0/40 vs 0/40 |
| 3 -> 2 | yes | court only | 126,615 | 0.00% | 0.00% | 0.00% | 0.0 | 0/1762 vs 0/1762 |
| 3 -> 2 | yes | court + paying blanks | 67,329 | 10.93% | 10.93% | 0.00% | 3681.0 | 1087/1762 vs 2/1762 |
| 2 -> 1 | no | court only | 128 | 0.00% | 0.00% | 0.00% | 0.0 | 0/8 vs 0/8 |
| 2 -> 1 | no | court + paying blanks | 112 | 0.00% | 0.00% | 0.00% | 0.0 | 0/8 vs 0/8 |
| 2 -> 1 | odd | court only | 3,916 | 0.00% | 0.00% | 0.00% | 0.0 | 0/273 vs 0/273 |
| 2 -> 1 | odd | court + paying blanks | 2,950 | 0.00% | 0.00% | 0.00% | 0.0 | 0/273 vs 0/273 |
| 2 -> 1 | yes | court only | 4,008 | 0.00% | 0.00% | 0.00% | 0.0 | 0/277 vs 0/277 |
| 2 -> 1 | yes | court + paying blanks | 2,918 | 0.00% | 0.00% | 0.00% | 0.0 | 0/277 vs 0/277 |

Coverage of the lower bank by removal (known (c-1)-cycles hit / all):

- 1 each: 0/59 bank cycles hit; NEW cycles (not in the bank) 0
- 2 each: 273/558 bank cycles hit; NEW cycles (not in the bank) 0
- 3 each: 256/3867 bank cycles hit; NEW cycles (not in the bank) 241

All 772 cycles met sent to the bank inbox (source court_lift). Run time 9 s.
