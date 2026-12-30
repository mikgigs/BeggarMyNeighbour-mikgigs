# Programs for blocks with many blanks and their rings

| File | What it does |
|---|---|
| `w126.c` | `./w126 WORD BMAX`: all periodic blocks (at most 126 cards) with this order of courts, `*` = free court, up to BMAX blanks |
| `queue`, `run.sh`, `one.sh` | the 5,401 orders with their limits; `./run.sh THREADS queue`, can be stopped and continued |
| `gen.py` | `python3 gen.py LO HI`: rings of one to three blocks with at least one from the file `new`; the other blocks from the file `known` |
| `backd.cpp` | `./backd CAP`: plays cycles backwards completely and prints every equal deal |

Results: `results/long_blocks_20261230/`.
