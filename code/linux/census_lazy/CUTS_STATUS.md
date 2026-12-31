# What the full-pack census at 52 rests on (status 2026-12-11)

The cycle list of the full pack (4 J, 4 Q, 4 K, 4 A, blanks) at even sizes up to 52 comes from the lazy census with
**cuts**: rules that skip parts of the search. A cut is either **proved** (from the rules of the game) or **learned**
(seen on every bank cycle, then checked: the census with and without it gives the same cycle list, line for line).
A learned cut is only as good as its checks. Sources: the totals files in this folder.

## Baseline

- **No cuts at all (exact):** full pack closed at **34** (2026-12-27): 183,336 cycles at 30, 627,272 at 32 and 603,849 at 34, each equal to the bank.
  32 and 34 were run in two parts: smallest hand 2 (`results/census_nj0_20261211/`) and 3 or more (`results/census_nj0m3_20261215/`, `results/census_nj0m3_34_20261227/`).

## Proved

| Fact | Why |
|---|---|
| m0 >= 2 (no cycle has a hand of 1 card at a trick end) | A hand's bottom is always C + pen(C) blanks, C = the court of its last win (the pile ends with the winner's court and the loser's full payment); in a cycle every hand wins, so every hand has >= 2 cards. |
| m0 = 2 <=> the smaller hand is exactly `J-` | Same: the 2-card bottom can only be J + 1 blank. So the census split M0MAX=2 (the `J-` class) / M0MIN=3 is complete. |
| At the minimum the smaller hand lost the trick before and wins the trick after | It cannot have won before (it would have been smaller); a loser always plays >= 1 card. |
| JSEQ (every Jack in a start hand is followed by a blank) | A consequence of J0: in the J0 class a Jack is answered by one blank, which ends the trick. **Proved given J0CUT.** |
| PREFIX part r != 1 | Follows from J0 (blank, J of `J-`, court = a Jack answered at once). **Given J0CUT.** |

## Learned (not proved)

| Cut | What it skips | Checked: cut = no cut (cycle lists) | Notes |
|---|---|---|---|
| **J0CUT** | a Jack answered at once by a court | **exact only to 30**; at 32 the J0-free census = the bank (no exact J0 census) | **FAILS at 24-28** (10 J0 cycles at 28). Every later class cut (JSEQ, JRUN, JALL, JCC, PREFIX r != 1) depends on it. **Weakest link.** |
| PREFIX=2 | canonical long hand: first blank run r = 2 mod 3, second gap in a short list | 32, 34 (v15 vs v14); 38 (v15 = v14/v16 lists) | full-pack fact: 3 each has r = 7 at 50 |
| JRUN | a Jack's blank run in the canonical long hand is 2 mod 3 | 32-38 (v17 = v16/v15) | full pack only (3 each fails at 50) |
| JALL | every Jack's run in every hand is 2 mod 3 (pile appends) | 32-42 (v18 = v17) | |
| JCC | no `J - - C C` | 32-40 (v20 = v18); 44 (v20 = v19, line for line) | |
| CC2 | no `- - C C - C C` | 32-40 (v21 = v18); 36-44 (v21 = v20) | |
| KPAT | short-hand pattern screen | 34-52: = plain v20 (52 = the GPU list, cycle by cycle) | counting/screening only |
| TAILJ (m0 >= 3) | smallest hand not ending `J-` | 30-42 (uncut = cut, key for key); 44 with GRAM only = 0 | not a game law: **loses the `Q--` cycles of the full pack at 48+ (48 at 52, `../segments/crossing/`)**; fails in AAAJJJQQQ, JJJKKKQQQ, ... (`../segments/anchors/tailj_counterexamples.txt`) |
| GRAM (m0 >= 3) | smallest-hand grammar | 30-42 (uncut) | |
| PRE3 (m0 >= 3) | canonical start shape | 30-42 (uncut); 44 with GRAM only = 0 | |

The "uncut" m0 >= 3 checks at 40/42 (2026-12-11) and 36 removed only TAILJ, GRAM, PRE3; they kept
J0CUT, JSEQ, JRUN, JALL, JCC, CC2.

## What the count at 52 is today

Exact **within the J0-free class**, given the learned cuts above. The one cut that is known to be false for small
full-pack sizes (J0CUT, fails at 28) is checked exactly only to 30. So the first thing to settle is J0:
(a) the cost of a census WITHOUT J0CUT (and so without JSEQ, JRUN, JALL, JCC, PREFIX) at 32-36 on the current engine,
and (b) a proof attempt: why J0 cycles die out above 28 in the full pack (the 10 J0 cycles at 28
are one family; the bank has no J0 cycle at 29-52).

## J0: what the bank shows (2026-12-11; `j0scan.c`, every real 3/4-count pack with Jacks, 7.6 M + 4.8 M cycles)

- **Full pack: one family only**, sizes 24-28: 10 rank fillings of one layout (`-A-JQ--A-AQ-K-JQ--/AKK-JKQ-J-` at 28),
  spread by blank insertion (10 per size, 20 at 26). In EVERY trick of these cycles a Jack is answered at once by a
  court. The family ends at 28; the bank has no full-pack J0 cycle at 29-52. List: `j0_cycles_fullpack.txt`
  (`key n tricks nJ0 events`).
- **Other real packs: J0 cycles at every size up to 52** (`j0_cycles_real_packs.txt`, `key pack n tricks nJ0`, 314):
  AAAAJJJJQQQQ 33-50 (dozens), JJJJQQQQ / JJJJKKKK / JJJKKK up to 52, 3-rank packs AAAJJJKKKQQQ 34-37, JJJKKKQQQ 30-52,
  AAAJJJKKK, AAAJJJQQQ. There J0 occurs in only SOME tricks.
- **Packs with 13+ courts: 0 J0 cycles in ~3 M bank cycles** - but biased: most of those cycles come from J0CUT censuses
  or the `J-` generator (J0-free by construction); only small packs were brute forced without cuts.

Conclusion: J0 is not a game law (the same moves give J0 cycles in other real packs up to 52), so no local proof; for
the full pack it is a deck-specific fact, exact only to 30. Route: the census without J0CUT,
extending the exact range step by step; paper 2 states the 52 result as a class result ("J0-free
cycles"), with the 24-28 family and the other packs' J0 cycles as the reason.

## Update 2026-12-12: J0 without the cut

- **`J-` class (m0 = 2) (`results/census_nj0_20261211/`):** the census WITHOUT J0CUT (and so without
  JSEQ/JRUN/JALL/JCC/PREFIX/CC2) at 30 / 32 / 34 gives 183,336 / 627,272 / 578,393 cycles, all in the bank, 0 J0 cycles.
  J0CUT loses nothing in this class to 34. Cost x12 (30->32), x15 (32->34): 34 took 20 h (CPU + GPU); 36 ~12 days.
- **CAVEAT - smallest hand >= 3 class:** every run of this class above 30 kept J0CUT (30-38 references,
  40/42 checks, 48/50/52). Without any cut it is exact only to 30 (v11: 0 cycles at 30). And the known J0 family lives
  in THIS class (26: `M0MAX=2` without J0CUT finds 0 cycles, all classes find the 20). So "no J0 cycle above 28" holds
  for the `J-` class to 34, but for the m0 >= 3 class only to 30 - except the family's own skeleton (next point).
  (Written before the runs of m0 >= 3 without J0CUT: 32 finished on 2026-12-14, 34 on 2026-12-27.)
  2026-12-25: 34 (near the end, 0 cycles at 50.9% on 2026-12-23) treated as checked by the author; paper 2
  now states J0 checked to 34 without a mark. Complete run: `results/census_nj0m3_34_20261227/`.
- **m0 >= 3 without J0CUT at 30, timed (2026-12-13, `v22f_m0ge3_noJ0CUT_30_totals.txt`):** 0 cycles (= v11);
  21.3 h on 4 threads (~306,000 thread-s) vs 4.26 s on 8 threads with the cuts: ~9,000x. Most time in m0 = 3-7.
  Estimates (x12 / x15 per step as in the `J-` class, not measured here): 32 ~3.7 M thread-s (~2 days on 20 threads),
  34 ~55 M thread-s (~1 month on 20 threads).
- **The J0 family's skeleton** `AJQ**Q*JQ/***J*QJ`, exact census with no learned cuts restricted to it (`skel_j0/`):
  24 / 26 / 28 = the family exactly (10 / 20 / 10); 0 cycles at every even size 30-52 (52: 16.2 h on 20 threads).
- **Dead end - a J0 budget** (allow up to k J0 events per cycle, cut at k + 1; `lc24j.c`, not kept): 26 cards, all
  classes, 4 threads: k = 0: 2.7 s, 1: 10.6 s, 2: 26.1 s, 4: 61.9 s, 8: 104.7 s, 14: 121.3 s, unlimited: 123.0 s (the 20
  cycles; plain census without cuts: 55.1 s, same 20). The cost comes from branches with only 1-2 J0 events, and the
  family needs k > 14; with a large k it is slower than no cut (each open court answered at once must be split J /
  not J). Not a way to speed up the J0-free check.

## Every cut against the bank (2026-12-30)

`cutaudit.c` replays each full-pack cycle of the bank for one period and marks the cuts that lose it, with the rules of
`balanced/lcbal.c`. All 9,860,630 cycles, by the length of the smallest hand:

| Smallest hand | Cycles | J0CUT | J0LEAD | JSEQ | JRUN | JCC | CC2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2 | 9,707,325 | 21,452 | 21,452 | 21,452 | 62,642 | 0 | 5,236 |
| 3 to 17 | 153,292 | 108 | 44 | 104 | 67,880 | 0 | 16,720 |
| 18 or more | 13 | 0 | 0 | 0 | 0 | 0 | 6 |

- Counts are cycles lost by each cut on its own. JSEQ loses no cycle that J0CUT keeps.
- The 13 balanced cycles are C. D. Long's and the 12 of one family at 64 to 72 cards.
- Checked against census runs: the 2 cycles CC2 loses at 34, the 48 cycles JRUN loses at 52, and the ten-trick cycles at 40 and 42.
- A cut that loses no known cycle can still lose unknown ones.
- Later the same day: 12 new cycles of 56 tricks at 52 cards with the smallest hand `J-`, entered by equal deals, are lost by J0CUT,
  J0LEAD, JSEQ and JRUN (kept by JCC and CC2). So the cycle list of the census at 52, made with J0CUT, is not complete.
