# Spread of patterns: frames, packs, swaps (2026-11-23)

Scripts: `pattern_frames.py` (repo); census analyses `frame_stats.py PACK`, `swap_stats.py` (not in the repo), on the
skeleton census of the 14 packs (9,456 skeletons, 350 patterns).

## Frames
78 of 88 full-pack patterns are `head | slot1 | slot2 + tail / second hand` (all blocks end with the cheapest court):
19 frames, 20 slot blocks. Under relabelling Q, K, A the 19 frames fall into 15 classes.

## Frames are shared between packs
| frame | packs |
|---|---|
| `******J|_|_/J` | full, AJK, AJQ, JKQ; AKQ as `******Q|_|_/Q` |
| `**J|_|_K/K*J` | full, AJK, JKQ; AKQ as `**Q|_|_K/K*Q` |
| `**K**J|_|_K/KJ` | full, AJK, JKQ |
| `**J|_|_Q/Q*J` | full, AJQ, JKQ |
| `*AJ|_|_KKAK/K*J` | full, AJK |
| `*QJ|_|_QKQK/K*J` | full, JKQ |

Without Jacks the cheapest court takes the Jack's role. Packs with three courts of each rank have no 3-block frames.

## What the frame decides (full pack)
- Equal deals: `*AJ..KKAK/K*J` 7/7 patterns, `*QJ..QKQK/K*J` 5/5, `**J|_|_KQ*KQ/Q*J` 2/2, `**J|_|_KQQ*KQ/Q*J` 2/2,
  `******J|_|_/J` 10/13 (the 3 without: two busy slots, e.g. `QQJ` with `AAAAJ`), `**J|_|_K/K*J` 2/8,
  `**K**J|_|_K/KJ` 0/6 (0 in every pack), `**J|_|_Q/Q*J` 0/3.
- Skeleton periods: few values per frame (`*AJ..KKAK`: 29, 31; `**K**J..K/KJ`: 14..90).

## Slot exchange is a map from cycles to cycles (corrected)
58 swapped pairs in the 14 packs: same equal-deal sizes 58/58, same periods 56/58, same skeleton count at every size
47/58. A first count said the swap is the same cycle at another moment; that was wrong (the count was dominated by one
Jack-engine pair). Joining patterns met by one cycle (`mechanisms.py`, `mechanisms.txt`) merges only 4 groups in the full
pack: 69 census patterns = 64 mechanisms. Instead: exchanging two slot blocks (each with the blanks before it) of a cycle
at its canonical position leads into a cycle in 8,929 of 8,939 cases (all packs); full pack 5,605/5,731 into the partner
pattern. 41 of these cycles have new skeletons (`swap_new_skeletons.txt`: 40 full pack at 48-52, 1 JJJJQQQQ), not yet
filled or rewound.

## Test of the frame-slot candidates
The 12 lightest of the 34 candidates not in the grammar run (6-8 working courts), every spacing at 34 and 36 cards
(`frame34.txt`, `frame36.txt`): 106 cycles, **0 new skeletons**. The cycles do not have the candidate pattern: some
courts written as working are free, and the cycle falls into known patterns of other frames, e.g. the filled word of
`******JKJK*K**J/J` gives cycles of `**JKJ******JK/K*J`. A filled word does not fix its frame; the game picks one.
