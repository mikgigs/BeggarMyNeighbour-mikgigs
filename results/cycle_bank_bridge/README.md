# Bank of near-full packs (2026-12-10)

8,666,922 cycles of packs that are the full pack with one court changed. Kept apart from the main bank
(`results/cycle_bank/`) so that the main bank keeps its packs.

| pack | change | source |
|---|---|---|
| AAAAAJJJJKKKKQQQ, AAAAAJJJJKKKQQQQ, AAAAJJJJKKKKKQQQ, AAAAJJJJKKKQQQQQ, AAAJJJJKKKKKQQQQ, AAAJJJJKKKKQQQQQ | one court changed to another rank | `code/linux/growth/sizes/bridge/` |
| AAAAJJJKKKKQQQQ | one Jack removed | `code/linux/growth/sizes/jack/` |

Same format and labels as the main bank: `key pack n tricks reach`, one cycle per line, sorted by size, pack, key;
`INDEX.txt` gives the parts. Labels: yes 13,162 (an equal deal in the repo leads into it), no 762 (complete rewinds),
unknown 8,652,998. Built by the same scan as the main bank rebuild of 2026-12-10 (see `results/cycle_bank/README.md`).

## 2026-12-28: 8,667,275 cycles (+10)
+10 cycles of `AAAAJJJKKKKQQQQ` at 54 cards from rings of strict periodic blocks (`results/rings_reduced_20261228/`).
Reach `unknown`.

2027-01-02: 136,810 labels changed from `unknown` to `yes`: these cycles contain a position with equal hands, so an equal deal is on the cycle itself.
