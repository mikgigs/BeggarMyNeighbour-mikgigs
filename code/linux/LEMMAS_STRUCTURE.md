# Lemmas and structure results (2026-11-20/21)

Numbering here is L1, L2, ...
to avoid clashes. Each item says whether it is **proved**, **proved for the bank** (a finite check
of every case), or **observed**. Code: `code/linux/skeletons/`.

Notation. A *free court* of a cycle is a court that never completes its payment (never ends a trick) inside the cycle.
d(c) = the most blanks ever paid to the free court c inside the cycle. The *skeleton* of a cycle is the cycle with
its free courts written as wildcards `*`; p_s is the skeleton period and tau the permutation of the free courts after
p_s tricks. A *placement* is an assignment of ranks to the free courts.

## L1 (per-card exchange lemma) - proved
Let c be a court that never ends a trick in a game (from any start), and let d(c) be the most blanks paid to it.
Replacing the ranks of any set of such courts by ranks with penalty > d(c) each gives the same sequence of plays.

*Proof.* Induction on the cards played. The rank of a court is read by the rules only through the question "is the
payment to it complete?", i.e. "has it received pen(c) blanks?". For c the answer is always "no", both before and
after the change, as long as pen > d(c). So every step of play is the same. ∎

Per-card version of the paper's prop:swap. Unlike the global version it applies to Cycles A-D (two free courts each).

**Use.** One skeleton stands for all its placements: search, store and rewind skeletons, not cycles.

## L2 (period formula) - proved; checked on all 6,525 cycles of cycles.jsonl
T = p_s x (length of the orbit of the placement under tau).

*Proof.* By L1 the skeleton repeats every p_s tricks; the real cycle repeats when, in addition, the placement returns,
i.e. after the orbit length of the placement under tau. ∎

Consequences at 52 cards: 62 = 31 x 2 (Cycles A-D: one free Ace and one free Queen trade places every 31 tricks);
39, 52, 78, 156 = 13 x {3, 4, 6, 12} (orbits of the 7 free courts of the 13 family).

## L3 (closure) - proved
Every placement with pen(r(c)) > d(c) for each free court c lies on a cycle with the same skeleton (L1 applied to the
cycle itself). Checked: every such placement of all 6,525 cycles replayed to a cycle.

**Use.** From one cycle, all cycles of its skeleton are obtained without search. Applied to the bank and the census it
produced 8,242 + 27,420 + ... cycles outside cycles.jsonl and 109 new reachable cycles (76,489 equal deals).

## L4 (transient exchange lemma) - proved; verified for the bank, see below
Let D be a deal whose game enters the cycle C. If during the transient (the tricks before C is entered) every free
court c of C also never completes its payment and is paid at most d(c) blanks, then for every placement allowed by
L3 the deal D' (D with the free courts relabelled) enters the cycle C' with that placement.

*Proof.* L1 applied to the whole game from D: the condition makes each free court a court that never ends a trick in
the whole game, paid at most d(c) < pen of any allowed rank. ∎

**Consequence (skeleton reachability).** One deal meeting the condition proves that every placement of the skeleton
is reachable, each by an explicit deal (relabel D). Together with complete rewinds of the skeletons that are not
reachable, this makes "reachability is a property of the skeleton" a proved statement for every skeleton so checked.

**Verification on the bank (2026-11-21, `code/linux/skeletons/trans.py`, `trans_nodeal.py`; 4 CPU, 9 min):**
all 1,592 reachable skeletons of the 88 mixed pack/size groups have a deal meeting the condition (967 from the deal
files, 625 from one rewind each). The unreachable skeletons have complete rewinds of all their cycles. So, for the
whole census (4,690,645 cycles, 9,456 skeletons), "reachability is a property of the skeleton" is **proved**, not
only observed. Strikingly, the condition held for **every** deal tested (101,735 + 625, no exception): in no game
did a free court of the final cycle end a trick or get paid more than in the cycle during the transient (see O3).

**Deals for free (2026-11-21, `relabel.py`).** Relabelling the 1,592 certificate deals into every allowed placement
gives 1,925,612 deals with no search: 1,462,319 already listed, 459,345 in Jack-only patterns, **3,948 new**
(full pack 34: 2,238, 36: 1,386, 32: 93; J Q A and J K A 4 each 28: 69 each; J Q K 4 each 28: 27; J K A 3 each 42: 22,
38: 20, 32: 13, 30: 11). All 40,807 replayed relabelled deals were infinite (0 violations) and all 3,948 new ones were
replayed with two simulators. File `code/linux/skeletons/relabel_NEW_DEALS.txt`.

**Extension to the 651 all-reachable groups (relabel_ext.py, 2 min):** 11,256 reachable cycles, 1,897 skeletons, every
one certified by a deal meeting the condition; 46,179 relabelled deals, all replayed infinite; 46,163 already listed,
**16 new** (J K A 3 each 36: 8; Q K A 3 each 38: 4, 36: 3; J Q K 3 each 30: 1). Together: 3,489 skeletons certified,
3,964 new deals, none in a pack/size whose count GAPS_OPEN.md lists as complete.

**Use.** Reachability is decided once per skeleton: about 500 times less work than per cycle
(4,690,645 cycles in 9,456 skeletons in the 88 mixed pack/size groups).

## L5 (skeleton census) - proved for the bank (complete rewinds)
* 52 cards, full pack: the 593,468 bank cycles have 1,022 skeletons; reachable = exactly the 24 skeletons of the 258
  census cycles; the other 998 have no equal deal (complete rewinds of all 593,210 cycles).
* 88 pack/size groups with both reachable and unreachable cycles (4,690,645 cycles): no skeleton has both.
* The 258 standard cycles: 242 come from 8 skeletons (13 family: periods 13, 26, 52, 7 free courts); 16 from 16
  skeletons of the 31 family (2 free courts).

**Use.** A 52-card infinite deal not yet listed must come from a skeleton not in the bank, not from rearranging courts
of a known skeleton.

## L6 (13 family = one frame + the Jack jump) - proved by exhaustive enumeration
* Frame: leader hand r blanks + J--J-- + X + J-, other hand J-, X = every arrangement of 4 Q, 4 K, 4 A and 30-r blanks.
  Cycles exist only at r = 20 (exactly the 121 census cycles); none at r = 14, 16, 17, 18, 19, 21, 22 (GPU/CPU,
  all 4e9 - 3e11 positions per r enumerated).
* Jack jump: J followed by 20 blanks -> 18 blanks + J--. On the census it maps cycles to cycles at every position or at
  none; the 242 cycles of the 13 family form 121 pairs, each pair of equal period.

**Use.** The 13 family is closed and isolated: no search near it can give a new standard deal.

## L7 (local isolation of reachable 52-card skeletons) - proved for the tested neighbourhood
Around the 61 52-card skeletons that are reachable or within 8 of even: every single change (move a card up to 8
places, move a blank to the other hand, swap two fixed courts) and every pair of such changes, with every placement of
the free courts: 634 distinct cycles, the 258 census cycles and 376 others; all 376 rewound completely, none
reachable. The 31-family frames (6 frames, 7e11 positions) add 25 more cycles, all unreachable.

**Use.** Local search in skeleton space around known reachable cycles is exhausted; new standard deals need new skeletons.

## L8 (wildcard search) - proved (from L1 and L3); validated exactly
Add a court W whose payment never completes. If a position with W's lies on a cycle of this game and each W is paid at
most d(W) blanks, then every assignment of ranks with pen > d(W) to the W's lies on a real cycle (L1), and these are all
the placements of its skeleton (L3). So a frame search with W's in place of the free courts finds each skeleton once.

*Validation* (frame_enum_w.cu, wtools.py): 13-family frame, two W runs (7 W + fixed Q Q Q K; 7 W + fixed A A A K),
expanded: exactly the 121 cycles of the full search, none missed, none extra; 8.4e7 arrangements instead of 3.7e8 and
16 candidates to replay instead of 1,155. With 0 W the new kernel gives the old kernel's 1,155 candidates exactly.

*Cost.* A W saves work only when it stands for several different ranks. Blind over all sets of fixed courts, 42-card
frame with 32 free cards (full 73.6 h GPU): enumerated part with 0 fixed Q/K/A: 0.2% of full; at most 1: 4.5%; at most
2: 50%; 3 or more: dearer than the full search. **Use:** a cheap first pass over frames too big for a full run, with the
trick-ending (fixed) courts placed in the frame's fixed blocks and only W's and blanks enumerated.

## L9 (backward dead suffixes; mirror of Lemma 5) - proved, computer-assisted; validated
At a junction (small hand S known, big hand leads), let s be the last L cards of the big hand. A cycle position always
has a predecessor on the cycle, and every cycle position obeys Lemmas 1-3 (and, in minhand mode, no hand below |S|).
Undoing a trick removes the last pile of the winner's hand (R1, exact) and puts the played cards on the FRONTS of the
hands, so while the piles stay inside s the backward play is known exactly; both players play at least one card per
trick, so the known front of the big hand grows at every step and no state repeats. s is DEAD if every backward path
gets stuck inside s (a pile may reach into the unknown part only if all of the known end lies inside one pile).
Dead suffixes never occur at cycle junctions. Code `code/linux/skeletons/backsq.py`.
*Validation:* 328,520 J- junction positions of 20,258 known 52-card cycles (all 258 reachable included), lengths 4-14:
0 dead. *Cut* (52 cards, full pack, small hand J-, exact weights): length 8: 1-12%; 11: 6-20%; 13: 11-24% (J-/Q-- 24%,
J-/J- 20%, J-/K--- 11%, J-/A---- 11%). Weak: with Lemma 5 about a factor 2.5-3. **Lesson:** conditions at the two ends of
a hand give constant factors only; the 1e18 positions of a full-deck rung need a global reduction (skeletons, free courts).

## L10 (lazy-rank search = skeleton search) - proved; validated exactly on complete data
Write every court as an anonymous C and reveal a court's rank only when the rules ask for it: after k blanks paid to
the active court, "is its payment complete?". If the rank is unknown and k >= its lower bound lb, branch: yes (the rank
with pen = k, if one is left) / no (lb = k + 1); keep only branches whose remaining ranks can meet every lower bound.
Every real position (all ranks) follows exactly one branch path, because the game asks the same questions in the same
order; positions differing only in unrevealed ranks share the path. A cycle found is a skeleton (unrevealed courts are
free, with pen >= lb); every completion is a real cycle (L1). So the search is complete and finds each cycle once.
Code `code/linux/skeletons/lazy.py`.
*Validation* (2 each, every cycle known from the 2-court atlas): 14 cards: 18 of 18 cycles, 0 extra, 126x fewer games
than all ranked positions (2 skeleton states); 16 cards: 168 of 168, 42x fewer (42 states); 18 cards: 82 of 82, 16x
fewer (36 states). Every expansion was a real cycle. *Scaling:* the saving falls about 3x per 2 cards (lazy games per
start 20, 60, 153 of at most 2,520 rank assignments): longer games reveal more ranks. As written it does not scale to
large decks; next: solve each symbolic position once (memory shared between starts).
*Shared-memory version* (`lazymemo.c`, C; each symbolic position solved once, cycles by DFS on one graph; reproduces
the Python state counts exactly): 14 cards 309,098 positions, 18/18 cycles, 318x fewer than ranked positions (0.4 s);
16 cards 3,921,259, 168/168, 124x (3.1 s); 18 cards 34,172,088, 82/82, 55x (25.7 s); nothing missed, nothing extra.
The saving still falls about 2.5x per 2 cards: as it stands it would vanish near 26-28 cards.
*With the cycle filter* (`lazymemo_filter.c`; only states obeying Lemmas 1-3 + pile tail are kept, since the successor
of a cycle state is a cycle state; an unrevealed last court followed by k blanks is revealed as the rank with pen k):
lazy + filter 14,068 / 267,031 / 3,684,507 states at 14 / 16 / 18 cards (6,993x / 1,822x / 509x fewer than all ranked
positions), exactly 18 / 168 / 82 cycles. Fair split, the same filter on fully ranked states: 789,660 / 6,267,369 /
32,573,292 states, so the filter alone gives 125x / 78x / 58x and the lazy ranks on top 56x / 23x / 8.8x. The filter is
the strong, slowly declining part; the lazy part fades because on cycle-like states almost every rank gets asked.
*20 and 22 cards* (`lazymemo3.c`): lazy + filter 32,711,424 states at 20 (0 cycles, correct), ranked + filter
126,802,195; so filter alone 48x, lazy on top 3.9x, together 184x over all 6,031,443,600 ranked positions. 22 cards:
187,076,233 states, 0 cycles (correct), 90x over all ranked positions, 141 s. 24 cards was started (34 GB table) and stopped.

| cards | lazy+filter states | filter alone | lazy on top | together |
|---|---|---|---|---|
| 14 | 14,068 | 125x | 56x | 6,993x |
| 16 | 267,031 | 78x | 23x | 1,822x |
| 18 | 3,684,507 | 58x | 8.8x | 509x |
| 20 | 32,711,424 | 48x | 3.9x | 184x |
| 22 | 187,076,233 | - | - | 90x |

*Verdict:* exact and complete, but states grow about 5.7x per 2 cards and the lazy part tends to 1x. A complete counter
for small decks (up to about 24 cards), not a route to 52. Level splitting would cut memory but not the growth rate.
The open question is whether stronger cycle filters can scale: test the fraction of filtered states that lie on cycles.

## Observed (not proved)
* O1. Every backward tree dies within 6 tricks; reachable skeletons reach 26/26 at depth 3-4, near misses stop 1-2
  cards short (agrees with REACHABILITY.md: at most 8).
* O2. From 40 cards up, reachable skeletons have few free courts (at most 6-7) cut off early (paid at most 1-2 blanks);
  at 52: closest hand >= 18 and every free court paid <= 1 blank (24 of 24 reachable, 2 of 998 unreachable; 0 of 39
  unreachable found later).

* O3 (conjecture; 102,360 deals of the census and the certificates of all 3,489 reachable skeletons, 0 exceptions). In every game from a deal into a cycle, the free courts of the cycle
  behave in the transient as in the cycle: they never end a trick and are never paid more than d(c). If proved in
  general, L4 needs no check: reachability would be a skeleton property for every cycle, known or not.
  Sharper form (o3.py, 5,000 deals): O3 = H1 + H2 with
  H1: the court that ends each transient trick also ends some trick of the cycle (5,000 of 5,000);
  H2: each court in a transient pile receives a payment it also receives in some cycle trick (5,000 of 5,000).
  The stronger "every transient pile is a suffix of a cycle pile" is FALSE (fails in 1,456 of 5,000).
  **Proved: H1 for the last transient trick.** Its pile and the cycle trick into the entry position are both tails of
  the winner's hand at entry; each ends with its winning court followed by exactly pen of it in blanks (Lemma 2), so
  the two end with the same card, which therefore ends a cycle trick. Transients: 0-6 tricks (2 in 55%).
  Next test (o3b.py, 5,000 deals, 11,283 transient piles): 99.1% of transient piles are never played again before the
  entry, so they lie unbroken in the entry position (a won pile stays contiguous at the bottom until played); H3 "each
  transient pile lies unbroken in a hand at some cycle position" fails for 1 pile in 11,283. H2 holds only in the weak
  form (some cycle trick, not the first one that plays the court). Remaining step for a proof: how the cycle replays the
  unbroken transient piles of the entry position.
* O4 (backward trees, all 9,456 census skeletons, block.py, 138 s). Dead ends (positions failing R1) have the same mix of
  hand endings in reachable and unreachable trees (J+0 about 16%, J+2 about 15%, then A+0, K+0, Q+0, ...): there is no
  local blocking pattern. Unreachability is a race: every unreachable tree dies by depth 6 (7,864 of 7,864), ending 1-6
  cards short of even (a few up to 12); reachable trees reach even, at depth up to 12. Backward play never gains more
  than 9 cards of balance (reachable: at most 8, matching the paper's closest >= n/2 - 8; unreachable: one tree 9).
  Not proved. A complete rewind costs about 15 ms per skeleton, so deciding reachability is cheap: the cost of the
  search lies in finding cycles.

## Refuted
* "A free court paid >= 2 blanks => unreachable": false below 50 cards (reachable counterexamples at every even size
  20-48, e.g. AAAJJJQQQ 48 `---------------Q-Q--/-----A--Q--J----A---AJ----J-`, d = 3). Holds at 50-52 on 36 skeletons only.
* No two-number boundary (d, distance of the hands from even) separates reachable from unreachable at 50-52.
* "One period is a rotation of each rank": false (blanks almost never rotate).
