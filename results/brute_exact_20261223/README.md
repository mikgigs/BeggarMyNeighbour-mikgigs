# Exact counts from complete GPU brute-force searches (2026-11-20 to 2026-12-22)

Every equal deal of the pack at that size was played to the end or to an exact repeat
(`gpu_bmn/plan/brute_weeks.py`: subset_enum2 for the reduced packs, bmn_crunch for the full pack;
every infinite deal replayed by a plain-rules simulator). So `infinite_exact` is the exact number
of infinite equal deals of that pack and size.

- `exact_counts.tsv` - one row per complete search logged by the driver (79 searches: 76 reduced packs, 3 full pack
  3 each at 24, 26, 32). Columns: pack name, court string, size, equal deals, exact infinite count, longest finite
  game (cards), GPU hours (from 2026-12-20 the GPU was shared with the census 34 worker), deals new against the
  deals file before the search, finish time.
- `deals/DEALS_<courts>_<size>.txt` - the infinite deals of the 76 reduced-pack searches, one per line
  (`hand1/hand2`, `-` = blank). Each file has exactly `infinite_exact` lines (checked 2026-12-23).
  The full-pack deals are in the master file, not here.

Largest counts: 4 each at 28 - J K A 64,855; J Q A 64,817; J Q K 64,750. Not done yet: cycle / family /
smallest-hand analysis of these deals and the cycle-bank update.
