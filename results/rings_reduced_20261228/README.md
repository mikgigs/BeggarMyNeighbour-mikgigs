# Rings of periodic blocks in reduced packs (2026-12-28)

**Construction.** This is the block theorem of paper 3, applied to any pack with at least 2 Jacks. Take m = (Jacks - 1)
strict one-Jack periodic blocks whose A, K and Q counts add up to the pack's and whose lengths add up to n - 3. The
position `b1 ... bm - / J-` (long hand to move) is then a cycle.
- Generator: `code/linux/segments/blocks/rings/ringpack.py PACK N [count]`, using the same 23,029 strict blocks as the
  full-pack rings (`blocks_known_23029.txt.gz`).
- Each ring was played into its cycle and named by `code/linux/cyckeys.c`.

**Packs and sizes.**
- The 53 packs with 3 or 4 Jacks, each other rank absent or with 3 or 4 copies (not the full pack).
- Even sizes 12-64.
- 21,839,535 ring positions (`ring_positions.txt`), giving 1,689,130 distinct cycles. None ended.

**Result: 138,764 new cycles** (in none of the three banks). The keys were replayed with `cyckeys`: each one cycles and
names itself.

| n | 20-28 | 30 | 32 | 34-38 | 40 | 42 | 44 | 46-52 | 54 | 56 | 58-64 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| new | 991 | 2,468 | 5,247 | 3,594 | 3,591 | 6,480 | 5,723 | 4,783 | 60,878 | 29,937 | 15,072 |

- They are in 42 of the 53 packs; most are in the 4-Jack packs with one court missing: `AAAAJJJJKKKQQQQ` 27,182, `AAAAJJJJKKKKQQQ` 25,072,
  `AAAJJJJKKKKQQQQ` 24,033.
- 138,754 went to the generated bank (`results/cycle_bank_generated/`, whose sizes now go to 64). The 10 in
  `AAAAJJJKKKKQQQQ` (all at 54) went to the near-full bank (`results/cycle_bank_bridge/`).
- Reach is `unknown`. None of them lies in a pack and size whose deals were enumerated exhaustively
  (`results/brute_analysis_20261228/`).
- `new_cycles.txt.gz`: `key pack n tricks reach`.

**Check against the banks** (`compare_by_pack_size.tsv`, per pack and size: rings, in bank, new, bank `J-` class, bank
`J-` cycles not built).
- `J-` class = the census start (see `code/linux/census_lazy/skel_stop/`) has the short hand `J-`.
- At even sizes the rings rebuild 1,550,366 of the 1,554,562 bank `J-` cycles of these packs (99.73%).
- The 4,196 not built are, as in the full pack, cycles whose laps are greedy or whose blocks are not in the lists. They
  include 194 of the 1,620 `J-` cycles of the exhaustive deal sets.
- The 3-each pack `AAAJJJKKKQQQ` is a clean check. Its census (with learned cuts) and the rings agree cycle for cycle at
  30, 32, 34, 38, 40, 44 and 46. The rings add 5 new cycles at 56 and 58.
- Odd sizes were not built.
