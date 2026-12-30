# Checks for the theory of blocks (paper 3)

- `blocks.py`: the block map T, and the checks on all 32,890 known irreducible periodic blocks: periods, T(BC) = T(B)T(C), the period of a
  product, the growth rate. `python3 blocks.py`
- `count.py`: the formula for the number of combinations against direct enumeration. `python3 count.py 7 1,2,3`
- `block_peaks.txt`: every known block with its peak, the largest size of the short hand between tricks: at most 13, or 17 to 23.
- `gap.c`: the least imbalance of every even-size cycle of the banks, against its reach. Input lines: `cycle reach`.
  `gcc -O2 -o gap gap.c; zcat results/cycle_bank/bank_00.txt.gz | awk '$1!="#"&&$3%2==0{print $1,$5}' | ./gap`
- `least_imbalance_all_packs.txt`: the result for all three banks. No cycle with a least imbalance above 10 is reached from an equal deal.
- `backward_tree.cpp`: plays cycles backwards until no earlier position is left. Input: one position on a cycle per line. Output: position, cards,
  largest smaller hand on the cycle, the same in the whole backward tree, positions before the cycle, tricks before the cycle, complete (1/0), equal deals.
  `g++ -O2 -fopenmp -o backward_tree backward_tree.cpp; ./backward_tree 300000 < two_pack_cycles_300.txt`
  Control: on the 52-card cycles with least imbalance up to 8 it finds the 271 reached cycles and their 8,851 equal deals.
- `two_pack_cycles_300.txt`: 300 cycles of two standard packs (104 cards). None is reached from an equal deal; the smaller hand gets to 32 cards at most.
