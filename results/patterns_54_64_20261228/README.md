# Patterns of the full-pack cycles at 54-64 cards: 28 new patterns, no new frame (2026-12-28)

Input: the 243,438 full-pack cycles at 54-64 built by rings of periodic blocks (`results/rings_54_64_20261228/`).
Skeleton and pattern of each cycle by `code/linux/growth/skelpat.c` (paper 2 definitions): `skelpat_54_64.txt.gz`
(`n key tricks reach skeleton pattern`).

- 129 patterns: 101 known (of the 179 of the census at 24-52) and **28 new**, with 1,124 cycles
  (`new_patterns.tsv`: pattern, frame, slot pair, cycles by size, skeletons, one cycle). All patterns with their counts:
  `all_patterns_54_64.tsv`.
- **No new frame.** Every new pattern is a known frame (head | slot | slot + tail / second hand) with two known slot
  blocks. The pair is new: at least one slot has been seen only in other frames up to 52 cards. Examples:
  - `**K**J|_|_K/KJ` with `QQJ` + `AAAJ` (444 cycles at 60-64);
  - `**J|_|_KQ*KQ/Q*J` and `**J|_|_QK*QK/K*J` with `AAAJ` + `J`;
  - `*QJ|_|_QKQK/K*J` with `AAAAJ` + `J`, `AAAJ` + `KJ`, `AAAJ` + `QJ`, `AAAJ` + `AJ`;
  - `*AJ|_|_KKAK/K*J` with `QQJ` + `**J`, `QJ` + `QQQJ`, `AJ` + `QQQJ`;
  - `*QKQQQJ|_|_K/KJ` with `AAAJ` + `KJ`, `AAAJ` + `AJ`.
  They come in mirror pairs (slot1 and slot2 exchanged): 14 pairs.
- Reading: the big frames realize few of their possible slot pairs up to 52 cards, and some of the missing pairs
  appear only with more cards. The slot pair a frame can take depends on the size, not only on the frame.
- Only the `J-` class is built above 52 (rings); the patterns of the other class above 52 are not known.
