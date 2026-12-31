# Block exchange and patterns along a cycle

Two small programs used in Paper 2 (Section 6, "Slot exchange").

- `swap.c`: takes a sample of full-pack cycles, exchanges every pair of neighbouring Jack-ended blocks of the leading hand at every
  position of the cycle, and counts how often the new position lies on a cycle again. `./swap BANK.gz EVERY` (every EVERY-th cycle).
- `phases.c`: plays every full-pack cycle through one period and prints the known patterns seen at its positions.
  `./phases PATTERNS.txt BANK.gz`, with one pattern per line in `PATTERNS.txt`.

`BANK.gz` is a file of [`results/cycle_bank/`](../../../../results/cycle_bank/README.md). Build: `gcc -O2 -o swap swap.c`, `gcc -O2 -o phases phases.c`.
