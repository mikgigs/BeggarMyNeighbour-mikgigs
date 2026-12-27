# Recombined periodic segments (2026-12-10)

Segment combination theorem (`code/linux/segments/README.md`): any j-1 periodic segments + trailing blank as the
long hand, `J-` as the short hand, form a cycle, for any pack with j Jacks.

- `periodic_segments_26393.txt`: `period segment`, all periodic single-Jack segments read from the full-pack cycle laps
  at 28-52 (verified periodic with real laps).
- `recomb.py`: recombines them into every pack with 2-4 Jacks and >= 40 bank cycles (19 packs), sizes <= 52, 3 segments
  in both cyclic orders: 227,421 positions, ALL cycles (0 game over).
- `new_cycles_1045.txt`: the 1,045 cycles not in the bank export of 2026-12-08 (`key pack n tricks`).

Result: 3 each (AAAJJJKKKQQQ): 16 at 48 were already in the 3-each census lists, the other 67 are at odd sizes - no gap
in the 3-each census. Other packs: new to the bank (their bank lists came from deal searches, not censuses). Reach:
JJJJKKKK and JJJJQQQQ up to 36 are proved unreachable (every deal enumerated); of the 474 even-size ones only 2 are
within 3 cards of balance, both unreachable. All went into the bank rebuild of 2026-12-10 (36 no, 438 unknown, 571 odd).

## Second run (2026-12-10): exact segment list + all 333 packs with Jacks
- `periodic_segments_new_2210.txt`: exact census of periodic segments with <= 14 blanks (`segments/lazyshape.c find 32 4`
  + `fill`): 24,103 segments; all 21,893 pool segments of that size are among them; **2,210 are new** (periods 12: 1,908,
  4: 252, 6: 36, 3: 12, 1: 2).
- Full pack with >= 1 new segment: 14,336 positions, all at ODD sizes (the new segments do not fit an even full pack);
  1,050 cycles, 1,034 already in the bank, **16 new** at 39/45/51 (`new_fullpack_odd_16.txt`; into the main bank, odd).
- `recomb_all_packs.py`: pool + new segments into all 333 packs with 2-4 Jacks (not the full pack), sizes <= 52:
  27,136,066 positions, all cycles, 5,103,339 distinct cycles; 809,684 already in the banks, **4,293,655 new**.
- Balance (`segments/gapc.c`: gap = n/2 - largest smaller hand on the cycle) of the 1,785,957 new even-size cycles:
  gap 0: **3,810 = REACHABLE** (the equal position on the cycle is an equal deal; each deal played from the start
  reaches its cycle: 3,810 / 3,810) -> main bank, yes, with deals (`code/linux/bank_sync/bank_added_2026-12-10b.txt`);
  gap 1-3: 111,116 candidates (+2 in fully enumerated pack/sizes = no) -> rewind list
  (`bank_sync/generated_candidates_gap1to3_2026-12-10.txt.gz`); gap >= 4: 1,671,029.
- The other 4,289,845 new cycles: separate bank `results/cycle_bank_generated/` (odd 2,507,698, unknown 1,782,126, no 21).

## Third run (2026-12-10): longer segments
- Harvest (`code/linux/segments/harvest.c`): every cycle of the main + bridge banks (18.2 M) played one period; at
  each boundary with short hand `J-` and long hand = Jack segments + `-`, the segments: 515,080 distinct, 39,147 new and
  periodic: **3,966** with <= 4 of each rank (`periodic_segments_harvested_long_3966.txt`, 15-44 blanks) and 35,181 with
  5+ of a rank (`periodic_segments_harvested_5plus_rank_35181.txt.gz`, not used yet). None of the new ones is within the
  exact list's limits (<= 14 blanks, <= 4 each): the exact list holds.
- Exact list up to 16 blanks (`lazyshape find 34 4` 686 s, `fill` 12 s): 29,498 segments, contains all 29,463 known
  ones within the limits; **35 new** (`periodic_segments_new_exact16_35.txt`).
- `recomb_new_segments.py` (combinations with >= 1 new segment, all packs with 2-4 Jacks incl. the full pack, <= 52):
  B 40,314 positions -> 1,697 new cycles; A 714 positions -> 182 new cycles. Full pack: even sizes nothing new (census
  holds); odd sizes 40 new. Reachable (equal position on the cycle, deal verified): 35 (38-48 cards; 32 main bank, 3 in
  the one-Jack-less pack -> bridge bank). 553 within 1-3 of balance -> rewind list
  `code/linux/bank_sync/candidates_gap1to3_2026-12-10c.txt`.
