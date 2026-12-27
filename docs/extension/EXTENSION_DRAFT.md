# Skeletons, free courts and reachability in Beggar My Neighbour — extension draft

*Working notes that followed paper 1. Started
2026-11-21. Every statement is marked
**Theorem** (proved), **Verified** (a finite check of every case in the stated data), **Conjecture** (observed, no
counterexample), or **Refuted**. Sources: `code/linux/LEMMAS_STRUCTURE.md` (L1–L9, O1–O4),
`code/linux/COVERAGE_AUDIT.md`, code in `code/linux/`.*

## 1. Aim

The submitted paper lists infinite deals and explains some cycle lengths. This extension asks *why* the known
non-terminating games look the way they do, and which structure can shrink the searches. Three findings carry it:

1. A cycle is determined by a **skeleton**: the courts that never win a trick can take any rank above what they are
   paid. This explains the cycle lengths at 52 cards exactly and collapses 593,468 known 52-card cycles to 1,022
   skeletons.
2. **Reachability from an equal deal is a property of the skeleton.** It is now proved for every skeleton in the bank
   (4.69 million cycles), by one explicit certificate deal per reachable skeleton. Relabelling the certificates gave
   3,964 new infinite deals with no search.
3. For the full 52-card deck no smallest-hand rung has ever been searched completely (about 10^18 positions per
   part). Proved end-of-hand lemmas give only constant factors. A significant reduction has to work at the level of
   skeletons; this is the main open problem.

## 2. Definitions

Positions are taken between tricks; the trick winner leads. pen(J, Q, K, A) = 1, 2, 3, 4.

- A **free court** of a cycle never completes its payment (never ends a trick) on the cycle. d(c) is the most blanks
  ever paid to the free court c on the cycle.
- The **skeleton** of a cycle is the cycle with its free courts written as wildcards. p_s is its period and tau the
  permutation of the free courts after p_s tricks. A **placement** is an assignment of ranks to the free courts.
- The **transient** of a game from a deal is the run of tricks before the cycle is entered.
- A **junction** is a position where the small hand S has its cycle minimum |S| and the big hand leads. The
  **smallest-hand rung m** is the set of all junction positions with |S| = m.

## 3. Theorems

**Theorem 1 (per-card exchange; L1).** Let c be a court that never ends a trick in a game, paid at most d(c) blanks.
Replacing the ranks of any such courts by ranks with penalty > d(c) gives the same sequence of plays.
*Proof.* The rules read a court's rank only through "has it received pen(c) blanks?". For c the answer is always no,
before and after the change. Induction on the cards played. ∎

This is a per-card version of the paper's prop:swap. Unlike that proposition, it applies to Cycles A–D.

**Theorem 2 (period formula; L2).** The rank period is T = p_s × (length of the orbit of the placement under tau).
*Proof.* By Theorem 1 the skeleton repeats every p_s tricks; the cycle repeats once the placement also returns. ∎
*Check:* all 6,525 cycles of `results/cycles/cycles.jsonl`.
*At 52 cards:*
- 62 = 31 × 2: in each of Cycles A–D one free Ace and one free Queen trade places every 31 tricks.
- 39, 52, 78, 156 = 13 × {3, 4, 6, 12}: the orbits of the 7 free courts of the 13 family.

This answers the question left open in the paper: whether the longer cycles repeat a shorter one with courts exchanged.
They do, but the exchanged courts are Q, K and A, not only K and A.

**Theorem 3 (closure; L3).** Every placement with pen > d(c) for each free court lies on a cycle with the same
skeleton. (Theorem 1 applied to the cycle itself.)

**Theorem 4 (transient exchange; L4).** Suppose that in the game from deal D into cycle C every free court of C also
never ends a trick during the transient and is paid at most d(c). Then relabelling the free courts of D into any
placement allowed by Theorem 3 gives a deal into that placement.
*Proof.* Theorem 1 applied to the whole game from D. ∎

**Corollary (skeleton reachability).** One such deal is a certificate that every placement of the skeleton is
reachable. A skeleton is unreachable when complete rewinds of its cycles find no equal deal.

**Theorem 5 (wildcard search; L8).** Let W be a court whose payment never completes, allowed at most 3 blanks (the
Ace limit). A cycle of positions containing W's, each W paid at most d(W), gives a real cycle for every rank
assignment with pen > d(W). These are all the placements of its skeleton.
*Use:* a frame search with W's in place of free courts finds each skeleton once. *Validated:* on the 13-family frame
it gives exactly the 121 cycles of the full search, with 4.4× fewer arrangements and 72× fewer candidates.
*Cost:* it is cheap only when the enumerated part has at most one trick-winning court (0.2–4.5% of the full search),
and dearer than the full search from 3 such courts on.

**Theorem 6 (backward dead suffixes; L9; computer-assisted).** At a junction, the last L cards of the big hand are
*dead* if every backward path gets stuck while the undone piles stay inside them. Dead endings never occur at cycle
junctions.
*Proof sketch:* a cycle position always has a predecessor on the cycle. Lemmas 1–3 hold on cycles. R1 predecessors
are exact. The known front of the big hand grows at every backward step, so no state repeats.
*Validated:* 328,520 junction positions of 20,258 known 52-card cycles, none dead.
*Cut:* 11–24% at L = 13. Together with Lemma 5 that is a factor of about 2.5–3.

**Theorem 7 (lazy-rank search; L10).** Play positions with anonymous courts and reveal a court's rank only when the
rules ask whether its payment is complete, branching over the ranks still available. Every real position follows exactly
one branch path, every cycle found is a skeleton, and every completion of its unrevealed courts is a real cycle. So the
search is complete and finds every cycle once. *Validated* exactly on 2 each at 14, 16 and 18 cards (18, 168 and 82 of
the known cycles; nothing extra), with 126x, 42x and 16x fewer games than full enumeration. Solving each symbolic position once (shared memory, C) gives
318x, 124x and 55x fewer positions than the ranked ones, again exactly the known cycles; the saving still falls about
2.5x per 2 cards, so on its own it does not reach large decks (open problem 1).
With the cycle filter (keep only states obeying Lemmas 1–3 and the pile-tail lemma) the saving over all ranked
positions is 6,993x, 1,822x, 509x, 184x and 90x at 14, 16, 18, 20 and 22 cards (exactly the known cycles; none at 20
and 22). The same filter on fully ranked states gives 125x, 78x, 58x and 48x at 14–20 cards, so the lazy ranks
add only 56x, 23x, 8.8x and 3.9x on top. The states still grow about 5.7x per 2 cards (33M at 20, 187M at 22). The
method is therefore a complete counter for small decks, not a route to 52 cards. Most of the saving comes from
the filter, which declines slowly.

**Proposition (last transient trick).** The court that wins the last trick of a transient also wins a trick of the
cycle.
*Proof.* That trick's pile and the cycle trick into the entry position are both tails of the winner's hand at entry.
Each ends with its winning court followed by exactly pen blanks (pile-tail lemma), so they end with the same card. ∎

## 4. Computational results

**4.1 Skeleton census (Verified).**
- 52 cards, full pack: the 593,468 bank cycles have 1,022 skeletons. The reachable ones are exactly the 24 skeletons
  of the 258 standard cycles: 242 cycles come from 8 skeletons of the 13 family (7 free courts each), and 16 from 16
  skeletons of the 31 family (2 free courts each).
- In the 88 pack/size groups with both reachable and unreachable cycles (4,690,645 cycles, 9,456 skeletons), no
  skeleton has both.

**4.2 Certificates and new deals (Verified).**
- All 3,489 reachable skeletons of the bank have a certificate deal: 1,592 in the mixed groups and 1,897 in the 651
  groups where every cycle is reachable.
- Relabelling the certificates gave 1,971,791 deals with no search. All replayed ones were infinite, so Theorem 4 had
  no violations. **3,964 deals are in no list and no Jack-only pattern:**
  - full pack 4 each: 34 cards 2,238; 36: 1,386; 32: 93;
  - J Q A and J K A 4 each, 28 cards: 69 each; J Q K 4 each, 28: 27;
  - J K A 3 each: 42 cards 22; 38: 20; 32: 13; 30: 11; 36: 8;
  - Q K A 3 each: 38: 4; 36: 3; J Q K 3 each, 30: 1.
- All 3,964 were replayed by two simulators. None lies in a pack/size listed as complete. None is in the standard
  52-card pack.
- Files: `code/linux/skeletons/relabel_NEW_DEALS.txt`, `relabel_ext_NEW_DEALS.txt`.

**4.3 The 13 family is one frame (Verified by exhaustive enumeration).**
- Leader hand = r blanks + `J--J--` + X + `J-`, other hand `J-`, where X runs over every arrangement of 4 Q, 4 K, 4 A
  and 30 − r blanks. Cycles exist **only at r = 20**, and there they are exactly the 121 census cycles. There are none
  at r = 14, 16, 17, 18, 19, 21, 22.
- The **Jack jump** (J followed by 20 blanks becomes 18 blanks + `J--`) pairs the 242 cycles of the 13 family into
  121 pairs of equal period.

**4.4 Local isolation at 52 (Verified for the tested neighbourhood).** I took the 61 skeletons that are reachable or
near-even and applied every single and every double change, with every placement. The result was 634 cycles: the 258
known ones and 376 others, all unreachable by complete rewind. Six 31-family frames (7×10^11 positions) add 25 more
unreachable cycles. New standard deals need new skeletons.

**4.5 Three courts each, near 42 cards (Verified for the searched frames).**
- 4 new 43-card cycles, all one skeleton (closest hand 13), and their 4 one-blank extensions to 44 cards, all
  unreachable.
- Both known 3-each families at 43 start at 43: removing any blank from any position ends the game (2,511 of 2,511
  tries), while adding one blank gives 44.
- The frames tried, with 25 and 28 free cards plus 2,051 wildcard frames, contain no 42-card cycle.
- *Pending:* the complete smallest-hand rung m = 4 at 42 cards (GPU, running since 2026-11-21 16:45).

**4.6 Coverage of smallest-hand searches (audit; `COVERAGE_AUDIT.md`).**
- Full pack 4 each: **no complete rung at any size**. All 52-card junction runs so far used a word dictionary with a
  hand limit and prove nothing. A complete rung 2 at 52 cards would cost about 43 GPU-years.
- Full pack 3 each: every cycle is known at 13–24 and 26 cards. Rung 2 is complete at 30. At 42, rung 3 is complete
  with no cycle, but rung 2 lacks 3 parts.
- Reduced packs: rungs 2–4 are complete at many sizes. Where they found nothing, every cycle has smallest hand ≥ 5.

**4.7 Doubling does not scale (Verified).**
- 2 each at 26 cards has no infinite deal at all.
- Four doubling maps applied to all infinite 2-each deals (14, 16, 18, 24 → 28, 32, 36, 48 cards) give 0 infinite
  deals. The one exception is "repeat each hand" from 18 to 36 cards: 900 deals. Those have unrelated periods and
  were all known already.
- Reason: pile lengths are fixed by the penalties, which do not double with the deck.

## 5. Conjectures

**Conjecture A (transient behaves like the cycle; O3).** In every game from a deal into a cycle, the free courts of
the cycle never end a trick during the transient and are never paid more than d(c).
- *Evidence:* 102,360 deals and the certificates of all 3,489 reachable skeletons, with no exception.
- *Sharper form:* H1 (every transient trick is won by a court that wins in the cycle) and H2 (every transient payment
  also occurs in the cycle). Both hold on all 5,000 deals tested. H1 is proved for the last transient trick.
- 99.1% of transient piles lie unbroken in the entry position.
- *Refuted strengthenings:* "every transient pile is a suffix of a cycle pile" (false for 29%), and "suffix plus whole
  cycle piles" (false for 33%).
- *If proved:* reachability is a skeleton property for every cycle, known or not.

**Conjecture B (bounded backward gain; O4).** Backward play from a cycle gains at most 8 cards of balance for
reachable cycles (9 for any). So a reachable cycle has closest hand ≥ n/2 − 8, as observed in the paper.
- *Evidence:* the backward trees of all 9,456 census skeletons.
- Unreachable trees all die by depth 6, 1–6 cards short of even. Their dead ends look exactly like those of reachable
  trees, so reachability is a race, not a local pattern.

**Conjecture C (52-card rule; O2).** At 52 cards a skeleton is reachable only if its closest hand is ≥ 18 and every
free court is paid at most 1 blank.
- 24 of 24 reachable skeletons satisfy it; 2 of 998 unreachable ones do too. It held on 39 later cycles not used to
  fit it.
- As a general law it is false below 50 cards (see §6).

## 6. Refuted

- "A free court paid ≥ 2 blanks implies unreachable": false at every even size from 20 to 48.
- No two-number boundary (blanks paid, distance from even) separates reachable from unreachable cycles at 50–52 cards.
- "One period is a rotation of each rank": false.
- The 52-card game does not scale from the 26-card game with 2 of each court (§4.7).

## 7. Open problems (research programme)

1. **Skeleton-level search (main problem).** Find a proved reduction that lets a complete search run over skeletons
   instead of positions. The data suggest a factor of about 500, since 593,468 cycles have only 1,022 skeletons.
   Theorem 5 does this only when few courts win tricks. End-of-hand lemmas (Lemma 5, Theorem 6) give constant factors.
2. Prove Conjecture A. The remaining step is how the cycle replays the unbroken transient piles of the entry position.
3. Prove Conjecture B. It would make "closest hand ≥ n/2 − 8" a theorem and let deal searches skip lopsided cycles.
4. The 31 family: find the move that pairs its skeletons, the analogue of the Jack jump.
5. Families across sizes: the 3-each families at 43 start at 43 and only grow. Find a law for where families start.

## 8. Data and code

- Lemmas: `code/linux/LEMMAS_STRUCTURE.md`
- Coverage audit: `code/linux/COVERAGE_AUDIT.md`
- Skeletons, census, frames, certificates, relabelling, O3/O4 tests: `code/linux/skeletons/`
- 42-card work and wildcard frames: `code/linux/c3_42/`
- Ladder with the C prefix step: `code/linux/ladder/`
- New deals for the master list: `relabel_NEW_DEALS.txt`, `relabel_ext_NEW_DEALS.txt`
- New cycles for the bank: `frame31_cycles_not_in_census.txt`, `neigh*_cycles*.txt`, `c3_42/new_cycles_43_44.txt`
