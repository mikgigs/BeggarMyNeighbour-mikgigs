# News

What has been added to this repository since the three papers. Newest first.

## 2026-12-28 - cycles of the exhaustive reduced-pack searches

- The 76 complete brute-force searches of reduced packs (three court ranks, 3 or 4 copies each;
  [`results/brute_exact_20261223/`](results/brute_exact_20261223/)) were taken one level further: every infinite deal
  (258,918) was played into its cycle. They enter **2,825 distinct cycles**; the longest has 1,692 tricks
  (J K A, 4 each, 28 cards). Results per pack and size:
  [`results/brute_analysis_20261228/`](results/brute_analysis_20261228/README.md).
- **123 of these cycles were new** and are now in the cycle bank (sixth batch, labelled reachable, one deal each in
  [`code/linux/bank_sync/bank_added_2026-12-28.txt`](code/linux/bank_sync/bank_added_2026-12-28.txt)). The main bank has
  9,805,832 cycles; all banks together 22,531,307.
- Since every deal of those packs and sizes was played, the bank's labels there are now proved: the 2,702 cycles already
  in the bank are reachable, the 6,790 others of those packs and sizes are unreachable. No label had to change.
