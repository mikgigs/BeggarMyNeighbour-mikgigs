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
- `levels.py`: a family of blocks given by a formula (2026-12-30). One Jack and any number of Queens; the distances between the courts are 3 times
  differences of powers of two, and the block map raises every power by one, in a circle. All 543 words up to 768 cards agree. **The periods 5, 7 and 8
  occur, so the periods do not divide 12**, as we had thought from the shorter blocks. The proof is in version 3 of paper 3; `levels_proof.py` compares
  every trick of the proof with real play for the 1,021 words up to 1,536 cards. `block_peaks.txt` does not hold the blocks
  above 40 cards; those are in `results/long_blocks_20261230/new_blocks.txt`.
- `levels_other_courts.py`: the same chain with Jacks, Queens, Kings and Aces mixed: beside products and `--Q-KJ`, only Queens or one King give periodic blocks.

* `gap_formula.py`: **infinite games for every choice of two or more courts.** The short hand is `i` blanks, a court and its penalty `p` in blanks. Each
  trick it wins over blanks doubles `i + p`, which gives an exact formula for the gaps between the courts of the long hand. 18,226 random cases with up to
  8 courts and four levels: all return as stated. So any two or more courts, of any ranks, have infinite games in infinitely many pack sizes.
* `gap_formula_smallest.py`: the smallest pack the formula gives for some sets of courts: 12 cards for four Jacks, 27 for four Aces, 31 for one court of
  each rank, 133 for the full pack (cycles of the full pack with fewer cards need courts that answer courts).
* `fig_sizes.py`: the figure of paper 3 with the known cycles by number of cards, from `results/ALL_PACKS.txt`.
