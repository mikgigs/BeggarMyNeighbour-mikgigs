# New cycles without assuming a form

| Program | What it does |
|---|---|
| `grow_courts.cpp` | starts from cycles of packs with fewer courts and adds one court at a time up to four of each rank |
| `walk.cpp` | changes cycles of the full pack by one to three moves at any trick; new cycles become starting points |
| `all_small_packs.cpp` | every cycle of a pack with two or three courts, by size, with the largest smaller hand |
| `pick.awk` | picks the starting cycles (46-62 cards, 8 or more courts) from the lines of the cycle banks |

Build: `g++ -O3 -march=native -pthread`. Results: `results/court_growth_20261231/`.
