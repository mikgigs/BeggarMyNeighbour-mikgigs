# Search by the order of the courts

Finds every full-pack cycle that returns after `p` tricks, at all pack sizes in one run, without learned cuts. The idea is
C. D. Long's ([2026](https://hexagonmath.org/abs/2611.00846v1)): list who wins each trick and how many courts it holds,
and keep the ranks and the runs of blanks as unknowns. Each order then gives linear conditions in whole numbers.

- `orders.cpp`: the fast version. It lists the two halves of the period apart and joins them court by court. Two exact
  cuts: courts that must have equal rank form groups of at most 4, and the blank run in front of a court must balance over
  a period.
- `orders_ref.cpp`: a direct search without the join and the balance cut. Slow; used as a reference.

```
g++ -O3 -march=native -fopenmp -o orders orders.cpp
./orders 6 0 62              # 6 tricks, 0 to 62 blanks (16 to 78 cards): one cycle, Long's
MIRROR=1 ./orders 9 0 62     # returns with the players exchanged after 9 tricks: 34 cycles
```

Output: `C size cycle tricks`, then a `TOTAL` line. A run without the `TOTAL` line is not complete.

| Variable | Meaning |
|---|---|
| `MIRROR=1` | the return has the players exchanged |
| `PART=i/n` | only the winner words i, i+n, i+2n, ... (from 0) |
| `FROM=k` | only the words from number k on |
| `NOBALANCE=1`, `NOLP=1` | switch off the balance cut or the linear test |
| `NOHALF=1` | switch off the test of each half of the period (2027-01-01, exact: a half that no choice of ranks and blanks can play is dropped) |

For long runs, `python run_words.py ./orders 11 0 62 out11` runs one winner word at a time, skips finished words when started
again and prints the time left (add `mirror` for the exchanged case). With `first` it begins with the winner words most like those of the known cycles
(6 runs of equal winners, then 7 or 8, no run longer than 4) and takes all others afterwards; the complete result is the same.

In `orders_ref`, `PART` splits the starting points instead, and `ROOTS=file` gives a list of them.

Checks: the numbers of court orders are Long's; the two programs give the same cycles for 4 to 7 tricks; all 770 cycles of
even size with 9 to 12 tricks in our bank are found (for 11 and 12 tricks, only their own starting points were run); every cycle
found is replayed by a separate program.

Results: [`results/court_orders_20261230/`](../../../results/court_orders_20261230/README.md).
