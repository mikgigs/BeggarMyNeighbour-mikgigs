# J0 family skeleton census (2026-12-11/12)

The only full-pack J0 cycles known (Jack answered at once by a court) are one family at 24-28
(`../j0_cycles_fullpack.txt`); all its canonical keys have the court skeleton `AJQ**Q*JQ/***J*QJ` ('*' = K or A,
last court of each side = the tail court). `lazycensus_skel.c` = lazycensus22f + SKEL: the exact census with NO learned
cuts (no J0CUT), all smallest-hand classes, restricted to canonical starts that follow the skeleton (sound pruning: a
token's place in the court order is used only when every earlier token of its hand is revealed).
Build: `gcc -O3 -march=native -fopenmp -o lcskel lazycensus_skel.c -lm`
Run: `env SKEL='AJQ**Q*JQ/***J*QJ' SPLITK=14 NOWEIGHT=1 OMP_NUM_THREADS=20 ./lcskel N`; chain 52 -> 42: `run_chain.sh`.

| size | cycles | time |
|---|---|---|
| 24 | 10 = the family's 10 | 0.1 s (4 threads) |
| 26 | 20 = the family's 20 | 0.1 s |
| 28 | 10 = the family's 10 | 0.1 s |
| 30 | 0 | 0.2 s |
| 32 | 0 | 0.6 s |
| 34 | 0 | 2.9 s |
| 36 | 0 | 13.8 s |
| 38 | 0 | 62.7 s |
| 40 | 0 | 68.7 s (20 threads, 1,374 thread-s) |
| 42 | 0 | 323.8 s (20 threads, nice 10) |
| 44 | 0 | 1,083.6 s |
| 46 | 0 | 3,361.1 s |
| 48 | 0 | 10,037.7 s |
| 50 | 0 | 24,178.5 s |
| 52 | 0 | 58,233.0 s (16.2 h) |

Result: the family exists only at 24 / 26 / 28; its skeleton has no cycle at any even size 30-52.
