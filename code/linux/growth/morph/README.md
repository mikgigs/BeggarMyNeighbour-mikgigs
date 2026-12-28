# How patterns and frames change with the pack size (full pack, 24-52 cards), 2026-12-28

Data: every full-pack cycle of the bank at even sizes 24-52 (4,940,341 = the census of paper 2), each run through
`../skelpat.c` (skeleton and pattern, paper 2 definitions): `results/skelpat_fullpack_20261228.txt.gz`
(`n key tricks reach skeleton pattern`, 82 s on 4 threads). Frames from `../patterns_fullpack_178_20261215.tsv`
(+ pattern 179 in the new frame). `morph.py` -> `morph_report.txt` (all numbers below).

Free courts = courts that never end a trick on the cycle (`*` in the pattern). A pattern has 17 characters (16 cards + `/`).

## Observed
1. Two layers. A bulk of patterns with all 12 non-Jack courts free (the Jack-only frame `******J|_|_/J` and its
   relatives) holds 91-100 % of the cycles at every size except 42-46; a fringe of rigid patterns (few free courts)
   holds the rest. The effective number of patterns (exp of the entropy of the cycle shares) stays 1-4.6, except
   7.5 at 44 and 8.1 at 46.
2. The trough at 42-46. Cycles fall (212,478 / 32,894 / 15,981) while the patterns rise (43 / 47 / 69): the bulk
   recedes (12-free share 80.9 / 61.6 / 44.6 %) and patterns with 9 free courts take over (13.4 / 24.0 / 40.2 %).
   From 48 the bulk returns (85-93 %).
3. Two birth waves, 12 cards apart: 34-36 (49 new patterns) and 46-48 (63). Between and after them: 6-17 per size.
4. Newborns get more rigid with size. Free courts of the patterns born at 34-36: mostly 8-12; at 42-46: 3-7; at 48-50:
   1-6; at 52: 2 (10 of 11). The mean over the living patterns falls from 9.2 (34) to 5.1 (52), while the
   cycle-weighted mean stays ~11.7 (the bulk).
5. Short lives. 121 of 179 patterns live at <= 3 sizes; 12 skip a size and return; 1 lives at all 13 sizes from 28.
6. Morphing. 49 of 178 newborn patterns differ from an earlier pattern in one character, 72 in at most two; the nearest
   earlier pattern is in the same frame for 110 of them. Frames appear until 50 (`*AJ|_|_KQAQ/Q*J`); 12 of 32 frames
   die before 52.
7. 52 from smaller sizes. Of the 95 patterns at 52, those already alive at <= 36 (11) carry 600,009 of the 625,686
   cycles (95.9 %); at <= 40 (15) 98.9 %; at <= 48 (67) 99.9 %. The 28 patterns born at 50-52 carry 678 cycles.

## Check on the reduced packs (complete deal sets, `results/brute_analysis_20261228/`)
`red_morph.py` -> `red_morph_report.txt` (skelpat on the 2,825 cycles of the 76 exhaustive reduced-pack searches).
- 3 copies of J and two other ranks (sizes up to 50): the same two layers. Small sizes: the all-free bulk holds 80-100 %
  and newborn patterns have all 6 courts free; then newborns have 0-3 free courts; from 40-44 on the bulk is GONE
  (0 % at 40-50 in J Q A and J K Q, 44-50 in J K A): only rigid patterns remain, all newborns with 0-2 free courts.
- 4 copies (sizes 24-30): bulk 75-100 %, newborns mostly all-free (as the full pack at 24-34).
- Q K A (no Jack): no Jack-only bulk at all; newborns go from 6 free courts (24-32) to 0-3 (34-52).
So the rigid trend of (4) holds in every reduced pack, and the bulk can die out. In the 3-copy packs it dies at about
35 blanks for 9 courts (blanks/courts ~4); the full pack at 52 has 36 blanks for 16 courts (2.25) - whether the
full-pack bulk thins out at a similar ratio (~78 cards) is open.

## Reading (hypotheses, not checked)
- The bulk is the Jack-only mechanism, already counted by formula (34,650 deals per class); the new structure at a
  larger size lives in the rigid fringe, and it gets more rigid as the size grows (4).
- Reduced scope for a search at a new size: search only skeletons with few free courts (e.g. <= 6), and take the bulk
  from the smaller sizes (7). Untested: whether the fringe at 54+ keeps the trend of (4).
- The 12-card spacing of the birth waves (3) and of the trough is unexplained (12 = number of non-Jack courts?).
