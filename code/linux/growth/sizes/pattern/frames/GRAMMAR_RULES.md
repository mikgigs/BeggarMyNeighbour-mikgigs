# Grammar rules found on 2026-11-23 for paper 2

Data: full-pack census (6,491 skeletons) plus every skeleton found since (about 7,700 in all), 14-pack census.

## Gap grammar (observed)
Over all patterns with at least 8 skeletons, by the court a gap stands before:

| gap before | always fixed | varies 0-3 | long (>= 5, steps of 3) |
|---|---|---|---|
| A | 53 | 0 | 0 |
| K | 57 | 0 | 5 |
| Q | 84 | 2 | 11 |
| J | 55 | 107 | 18 |
| free court | 218 | 110 | 0 |
| end of hand | 90 (= penalty, pile-tail lemma) | 0 | 0 |

1. The gap before a working Ace is always fixed; before a working K or Q fixed except some long gaps.
2. All short variation (0-3) is before Jacks and free courts.
3. Long gaps stand only before J, Q, K, never before A or a free court; values step by 3.
4. The last gap of each hand is the penalty of its last court (proved).
A skeleton = pattern + fixed core (9-15 of 18 gaps) + 3-9 free gaps with no linear relation between them;
2% (Jack engines) to 50% (31-family-like) of the free-gap combinations are cycles.

## Reachability: frame plus slot (observed, pattern level)
- Never: `**K**J|_|_K/KJ` (0/13 slot uses, all packs), `**J|_|_Q/Q*J` (0/6).
- Always: `*AJ|_|_KKAK/K*J`, `*QJ|_|_QKQK/K*J` (19/19).
- Frames with a K...Q tail (`KQ*KQ`, `KQQ*KQ`, `QK*QK`): slot `AJ` never (0/7), slot `KJ` 5/7.
- `**J|_|_K/K*J`: `KJ` 2/2, others rarely.
- Jack engine `******J|_|_/J`: empty or free slots 12/12, four-court blocks 8/10, two- or three-court blocks 0/4.

## Relabelling Q, K, A (observed)
- A generator: 4 relabelled patterns of reachable patterns found today, 16/16 new skeletons reachable,
  29,330 new deals at 36-40.
- Not a gap shift: of 43 relabelled pairs of known patterns, 36 occur at different size sets, and no shared size
  has identical skeletons. Relabelling keeps the mechanism and moves the spacing: it needs a search.

## Period (a filter, not a law)
Reach rate by skeleton period, census: 10, 14, 25, 32, 42, 84, 87, 90: 0%; 33: 0.3% (1,594); 36: 1.7%;
41: 2.2%; 75: 1%; 31: 59%; 44 and 48: 89%. Swapped partners always have equal periods. "Period 31 implies
reach" is false (16 new period-31 skeletons are unreachable).

## Filters checked on the census (6,491 skeletons, 854 reachable)
| filter | removes | reachable lost |
|---|---|---|
| skip rewind if n/2 - closest hand >= 7 | 5,276 | 91 (do not use) |
| skip rewind if n/2 - closest hand >= 9 | 3,677 | 0 |
| period 33, 36, 41, 75 | 3,020 | 30 (order only) |
| frame + slot rules | 724 | 0 |

## Ceiling of the smaller hand (observed, 2026-11-23; ceiling_sample.tsv)
Sample: up to 8 reachable + 15 unreachable skeletons per pattern at even sizes, 127 patterns, 1,186 skeletons
(rebuilt GPU census). M = the largest size the smaller hand ever reaches in the cycle.
- M is a constant of the pattern: equal for every skeleton and every size in 106 of 126 patterns, within 3 in the rest.
  Extra cards go into the long gaps of the bigger hand; the smaller hand's peak does not grow with n.
- Reach depends on n/2 - M: 0-2 -> 66 of 72 reachable; 3-8 -> mixed; >= 9 -> 0 of 809.
- Pattern-level test: if n/2 - M >= 9 already at the pattern's smallest size, the pattern never reaches.
  49 patterns fail this test, none of them reachable. Example: **K**J|_|_K/KJ has M = 12 and lives at 44-52 (n/2 >= 22).
  Reaching frames *AJ|_|_KKAK/K*J and *QJ|_|_QKQK/K*J have M = 22, so they can reach up to n = 2(M+8) = 60.
- 50 of the 127 patterns have reachable skeletons at some size (most at 30-40).

## Why M is constant: the climb (observed, 2026-11-23; peak.py, peak2.py)
The smaller hand reaches its peak at the end of a run of won tricks, its last Jack ending each one. Its size climbs in rungs:
2, 4, 6 or 7, 10-13, 18-23 (most common: 2,4,7,12 in 525 of 1,186; 2,4,7,12,22 in the always-reaching frames).
Each rung is about double the previous minus 0-2: the smaller hand plays out its cards against blanks from the front of the
bigger hand and wins them all. The climb stops at the first rung where a court in the bigger hand's front wins the trick.
That front is the frame head plus fixed-core gaps; the gaps that change with n (long gaps, gaps before J and free courts)
lie further back and are not reached. So M is set by the front of the bigger hand: constant per pattern (106/126);
constant per frame in 10 of 20 frames, varying by 1-4 in the others (slot or free-court filling enters the front).
Consequence: to reach at n = 46-52, M >= n/2 - 8 = 15-18, i.e. the climb needs a 5th rung (18-23), which needs a
blank stretch of about 10 or more cards at the right place in the bigger hand's front (the 17-gap of K*J frames).
Not yet proved: the exact rung rule and where the 5th rung's stretch must start.

## The climb, derived (2026-11-23; rung.py, eaten.py, climb_table.py)
Proved from the rules:
- Pure trick (the bigger hand plays only blanks): the smaller hand wins and s' = s + i + pen(c) (+1 if the bigger hand
  led), c = its first court, i = blanks before c. Checked on 29,124 of 29,124 such steps of the sample.
  Lone Jack at the end (-...-J-) leading: s' = 2s - 1, the doubling.
- In any trick the smaller hand wins, it grows by exactly the number of cards the bigger hand put in.
- Climb lemma: if the smaller hand is J- and the bigger hand leads, then until the smaller hand first loses a trick it
  holds only J- and cards taken from the front of the bigger hand. So the climb, and M, are a function of that front:
  M = 2 + (cards eaten from the front). climb_table.py lists M for every front with up to 3 courts in 24 cards.
Observed:
- 1,152 of 1,186 climbs start at J- (ties in with "the smallest hand passes through J-", 6,471 of 6,491 skeletons).
- M = start + eaten in 1,175 of 1,186. The eaten block is short: --------X- (M = 12), 11 blanks (M = 13),
  --------K---------X- (M = 22, the always-reaching frames). The climb ends at the first court of the front that the
  smaller hand cannot answer (bK 411, bQ 383, bA 272).
- The eaten block (with its gaps) is identical in all skeletons of 93 of 126 patterns: it lies in the fixed core.
  The 33 others have a varying gap inside the eaten block (e.g. 11 blanks vs --------Q-).
Why M is constant: the cycle passes through J-, the climb reads only the front of the bigger hand, and that front is
fixed-core. Reach at n needs M >= n/2 - 8, so at 46-52 an eaten block of at least 13-16 cards.

## Minimum-hand lemma (proved, 2026-11-23; minhand.py)
In a cycle, take a hand H at its smallest size, and O the other hand.
(i) O leads and H wins the next trick. Proof: both players play at least one card in every trick and the loser gets
    nothing back, so a losing H would shrink below its minimum; H reached the minimum by losing, so the winner O leads.
(ii) H contains a court. Proof: a trick is won by the player of its last court; a hand of blanks cannot win.
(iii) H ends with c followed by pen(c) blanks, c = the court with which H won its last trick. Proof: since that trick
    H has only lost, playing from the top, so its bottom is still the tail of that pile, which is c + pen(c) blanks of
    the loser (pile-tail lemma); had H played past c, it would hold only blanks, against (ii).
Corollary: every hand in every cycle keeps at least 2 cards; exactly 2 only as J- with the other hand to lead.
Generalized climb: from a minimum h0, until H next loses, H holds only h0 and cards eaten from O's front, so
M = |h0| + eaten.
Checked on 2,372 hand minima of the sample: (i), (ii), (iii) hold in all.
Observed, not proved: the smaller hand's minimum ends with J- in 1,186 of 1,186 cycles (its last win before the
minimum is always with a Jack), and is exactly J- in 1,154 (97%); others: AJ- 8, A-J- 7, J--J- 2, ...

## Is the smaller hand's last winning court always the cheapest? (2026-11-23; minpack.py, randcyc.c)
Not a law of the game. Bank sample, 58 packs, 6,215 cycles: the smaller hand's minimum ends with the pack's cheapest
court in 5,690, with another court in 525 -- all in small packs (AAAJJJQQQ 58/400, JJQQ 36/78, AJKQ 37/59: forms
Q--, -K---, K---). In the packs with 12 or more courts it holds in 2,399 of 2,400 (full pack 400/400).
Caution: the large-pack cycles were found by pattern searches that build hands from blocks ending with the cheapest
court, so this may be partly a property of the search. An unbiased check by random play is not possible:
15,000,000 random full-pack positions (random split, 36/44/52 cards, 20,000 tricks) gave no cycle.
Status: the minimum-hand lemma (>= 2, = 2 only as J-) is proved; "the minimum is J-" stays an observation.

## Out-of-sample test of the ceiling rule (2026-11-23; oos.py) and registered predictions (PREDICTIONS.tsv)
The rule was derived on the full pack only. Tested on 55 other packs (6,121 cycles with reach labels):
gap n/2-M 0-2: 2,724 reachable / 36 not; 3-8: 1,690 / 1,065; 9-10: 2 / 400 (JJKKQQ gap 10, JJJJQQQQ gap 9); >= 11: 0 / 204.
So the prediction holds out of sample with 2 failures; safe form for all packs: gap >= 11 -> never reachable.
PREDICTIONS.tsv (registered before the GPU results): per pattern M, the largest
size where deals are possible, 2(M+8). Of the 6 census patterns now on the GPU at 44-52 only **JQJ**JQK*QK/K*J (M = 21)
can give deals; the other 5 (M = 12-13) cannot. 92 of 126 patterns cannot give deals at 44-52.

## Generator from the J- state (2026-11-23; seedcyc.c, seedcyc2.c, tailgen.py, suffix_test.py)
State "smaller hand J-, bigger hand leads", bigger hand built and played up to 20,000 tricks (C, ~1M states/s).
- Random rest behind a good front (climb table, M = 12-22): 0 cycles in 16M states at 48/52. The front alone is not enough.
- Bigger hand of real reachable 52-cycles at J-: 20 blanks | J--K---A---- | a cluster of ~9 courts in the last ~14 cards.
  Keeping the first 38 cards and reshuffling the last 12 gives 3-13 cycles per seed (random positions: 0 in 15M).
- Tail reshuffle on every reachable seed at 46, 48, 50, 52 (L = 28-38, 0.3-3M games each), and front reshuffle keeping
  the last 14-26 cards (40 seeds at 52, 2M games each): every cycle found is already in the bank. 0 new cycles.
Meaning: the structure predicted by the climb lemma is right (the generator finds cycles where random play finds none),
and the bank already covers these neighbourhoods of all reachable cycles at 46-52.
- New engines (cluster.py): front of the reachable 52-seeds fixed (20 distinct fronts, mainly 20 blanks|J--K---A----),
  last 18 cards (12 courts + 6 blanks, ~5e9 arrangements) random: 160M states, 25 cycles, all in the bank.
  With 25 hits and 0 unknown, the unknown share of this family is below ~12% (95% bound, 3/25).
- Only the leading 16-20 blanks fixed, all courts free (blanks_front.py, 48/50/52): 240M states, 0 cycles.
- 44 cards (gen44.py; 8,688 deals known, 480 reachable cycles): tail reshuffles of the 480 J- seeds (L = 26-34, 300k each)
  and 12 fronts of 46-seeds two blanks shorter with random clusters (10M each): 480 distinct cycles, all in the bank,
  0 new deals.
- 52 from grown seeds (grow52.py): reachable 50/48 cycles at J-, 2/4 blanks inserted into the front (leading run or
  before one of the first 3 courts), last 12/16/18 cards reshuffled: 855 grown hands, 770M states, 51 cycles, all in
  the bank, 0 new deals at 52.

## Court-order closure (2026-11-24, modules/engmut.py + engmut_class.py, logs in modules/engmut/)
One (front, engine) per distinct (size, engine court word) of modules/split.tsv: 170,679 engines at 30-52.
Smaller hand J-, bigger hand front + engine leads (playlist, C); looping games -> cycle -> skeleton -> court word ->
match against the 134 patterns of complete/patterns_all.tsv ('*' = free court). Classifier check: 300 of 300 known
module cycles matched known patterns.
| move | games | distinct cycles | court words | NEW patterns |
|---|---|---|---|---|
| swap two courts of different rank in the engine | 11,872,890 | 1,940,950 | 105 (99 known patterns) | 0 |
| swap a front court with any other court | 2,420,498 | 95,475 | 40 | 0 |
| shuffle all engine courts at random (50 per engine, blanks fixed) | 8,526,315 | 57,398 | 29 | 0 |
Result: the 134 patterns are closed under every single court swap and under random court orders on a known front and
known blank layout (loop rate 16% for one swap, 0.7% for a full shuffle; every loop lands in a known pattern).
With the module result (blank moves on known modules: new skeletons, 0 new patterns), a new pattern needs a new blank
layout AND a new court order at once: out of reach of local moves; it is the job of the exhaustive spacing runs
(frame candidates) or of a structurally different seed (cycles whose smallest hand is never J-).

## Jack-closing (2026-11-24, modules/trick_script.py, modules/jshare.c)
One cycle per known pattern (55 patterns reached from the engmut cycles), one full period trick by trick; the court
that closes a trick (last court, its penalty paid in blanks):
| | J | Q | K | A |
|---|---|---|---|---|
| random 52-card games (3,000) | 40% | 27% | 19% | 14% |
| cycles, all tricks of 55 patterns (15,670 tricks) | 96.2% | 1.6% | 1.6% | 0.7% |
Per pattern the J share is 71-100% (median 86%, 7 patterns 100%). Q, K, A pass the trick on (answered by a court
within their penalty); a Jack closes it for one blank, so piles stay small and the hands keep their shape.
No cycle shows a half-period swap of the hands (0 of 55).
Test of the prediction "a high early J share flags long or endless games" (jshare.c): 200M random deals, 7.7M survive
100 tricks; J share of the first 100 tricks 20-69%; games > 3000 cards: 0.0017% (30-39%), 0.0015% (40-49%), 0.0029%
(50-59%, 5 games): no usable signal. The world-record game (8344 cards, 1163 tricks) runs at 43% J share, 36-52% in
every tenth. Result: long finite games are NOT near-cycles; the cycle regime (J share >= 71%) is never visited by
random play, which is why random play finds no full-pack cycle. Jack-closing is a property of the cycle, not a filter
on deals.

## Jack-closing generator (2026-11-24, modules/jgen.c, jgenf.c, jgenf_run.py)
Cards fixed when first played, by a policy favouring Jack-closing (against J: blank; against Q/K/A: another court).
- From J- with all 50 cards of the bigger hand unknown (jgen.c): 400M games, 194M fully fixed, 0 loops.
- Behind each of the 13,103 known fronts (jgenf.c, 30,000 games per front, sizes 30-52): 25,444 loops (0 at 46-52,
  5 at 44, 12 at 42, 26 at 40, 104 at 38, the rest at 30-36), 12,982 distinct cycles, 15 court words, 0 new patterns.
- Control at 36 (4,484 fronts x 30,000): policy 14,229 loops (2.3e-4 per fixed game) vs uniform random cards 23,791
  (5.5e-4): the policy HALVES the loop rate.
Result: Jack-closing is an emergent property of the whole cycle; choosing cards greedily for it during the first pass
does not lead into the cycle regime and is worse than chance.

## Correction (2026-11-25)
The Jack-closing generator run (jgenf_run.py) had 8 processes writing into one file per size; spliced lines passed the
format check and produced 10 cycles of irregular packs (5 Q / 3 K; 3 at 30, 4 at 32, 3 at 36). Those 10 were the only
"reachable" cycles of that run; their 14,104 deals are withdrawn (modules/new_deals_2026-11-24.txt emptied) and the
cycles removed from modules/new_cycles_2026-11-24.tsv.gz (5,329 left, 12 reachable, all at 48, deals already in the
master). The swap runs (engmut, front swaps, shuffles) are clean. The rank-blind check of 24 Nov (27,720 orders) was on
those irregular cycles; valid replacement: the 3,430 Jack-only classes at 4/36, 34,300 random fillings, all loop.
The "0 new patterns" results stand (irregular cycles cannot create a full-pack pattern).
