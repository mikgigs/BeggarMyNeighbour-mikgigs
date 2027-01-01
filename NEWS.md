# News

**Last infinite deals found for the standard 52-card pack: 31 December 2026.** [204 new deals](#2026-12-31--204-more-infinite-deals-of-the-standard-52-card-pack) in 2 new cycles of 81 tricks; [9,055 deals](results/standard_pack/deals_52_all.txt) in 273 cycles are known in all.

## 2027-01-01 — More than half a million new infinite cycles in one day

**522,451 new cycles of the full pack** (four Jacks, Queens, Kings and Aces, with 33 to 78 cards in all). The cycle bank now holds **25,541,760**.

- **A new family with two long hands.** In most known cycles one player is almost out of cards at some moment. In 33 new ones both hands always keep at least 14 cards, and the game repeats after only 12 or 24 tricks.
- **1,130 new infinite deals with equal hands** come from this family: 690 with 46 cards and 440 with 56. All of them were replayed with a second program.
- **476,450 cycles at odd sizes**, from 35 to 69 cards, built from pieces we already knew.
- **45,950 more found right next to the known cycles**, by adding or removing blank cards and exchanging court cards.
- **18 more at 33 cards**, found by the fast search.
- None of them has 52 cards: the standard pack keeps its 273 known cycles.

Details: [the new family](results/court_orders_20261230/tricks_12/README.md) · [odd sizes](results/rings_odd_20270101/README.md) · [neighbours](results/neighbours_20270101/README.md) · [33 cards](results/census_odd_33/README.md)

## 2027-01-01 — Fourteen packs shuffled together: an equal deal that never ends

**728 cards, 364 for each player, and the game repeats every 78 tricks.** Until now no infinite deal with equal hands was known for more than one standard pack.

- It comes from a new rule: **every** infinite game can be made longer. Give a player the next round of their own cards in advance, and every trick stays the same.
- The rule also works for games in which both hands stay long, such as Long's shortest cycle of six tricks.
- **One full pack with 120 cards, 60 each:** four of every court and 104 blanks. This deal never ends either, and it repeats after only four tricks.
- Can it be done with fewer packs? With the pieces known today and this construction, 2 to 13 packs do not work.

[The deal, the rule and its proof](results/several_packs_20270101/README.md)

## 2027-01-01 — 476,450 new infinite cycles of the full pack at odd sizes

Four Jacks, Queens, Kings and Aces, with 35 to 69 cards in all. They are built from pieces we already knew: put any three that fit next to each other,
add a blank, and the game never ends. More than half of them have **53 cards**, one more than the real pack.

- **Why only now?** An odd pack cannot be dealt into two equal hands, so nobody had combined the pieces there.
- At even sizes up to 68 cards, the real pack included, the same pieces give nothing new: those lists already hold every combination.
- The cycle bank now holds **25,495,810** cycles.

[Details](results/rings_odd_20270101/README.md)

## 2026-12-31 — 204 more infinite deals of the standard 52-card pack

**2 new infinite cycles of the real game: 52 cards, 26 each, four of every court.** 204 equal deals fall into them, 102 each. The known
infinite deals of the standard pack rise from 8,851 to **9,055**, and the cycles they enter from 271 to **273**.

- One of the deals: `-------------JQ-A-J-----KK/Q----AQ-A-A-J--KKQJ-------`
- **81 tricks, never seen before:** no known infinite game of the standard pack repeated after 81 tricks until now.
- **Always on the brink:** in every round of 81 tricks, one player is down to **two cards, a Jack and a blank, against 50**. This happens
  twelve times, always to the same player, and each time the Jack saves the game. In all 204 deals it is the player who was dealt fewer courts,
  sometimes only 4 of the 16. In 60 of the deals the other player even starts with all four Aces, and still never wins.
- They were found without assuming any form: courts were added one at a time to infinite games of smaller packs.
- They turned out to be rings of two pieces. One is a **new piece with two Jacks that cannot be split**, the longest of its kind so far.

[The deals](results/standard_pack/deals_cycle_G.txt) · [details](results/court_growth_20261231/README.md)

## 2026-12-31 — The full pack at other sizes

- **54 cards:** the same new piece gives 2 more cycles with 144 equal deals.
- **143,319 new cycles of the full pack** at 47 to 61 cards, most of them at 53 and 55. The cycle bank now holds more than **25 million** ([details](results/court_growth_20261231/README.md)).

- **Packs with fewer courts:** new pieces with two Jacks, and one with three, give 432 more cycles; every one of the 207 with an even size is reached, by 7,438 equal deals ([details](results/two_jack_pieces_20261231/README.md)).
- **A formula for every choice of courts:** any two or more courts, of any ranks, have infinite games, in infinitely many pack sizes ([program](code/linux/segments/blocks/theory/gap_formula.py)).

## 2026-12-30 — 768 new infinite deals of the standard 52-card pack

**12 new infinite cycles of the real game: 52 cards, 26 each, four of every court.** 768 equal deals fall into them, 64 each. The known
infinite deals of the standard pack rise from 8,083 to **8,851**, and the cycles they enter from 259 to **271**.

- One of them: `-AA-JA-KQ---JKQ-K-QJ------/-----A--J-----------K---Q-`
- They repeat every 56 tricks, a length not seen before in the standard pack.
- They have a new form: a ring of two pieces, one of which holds **two Jacks and cannot be split**. All cycles of the census are rings of three pieces with one Jack each.
- The census had missed them, because it skips games in which a Jack is answered at once by a court.

[The deals](results/standard_pack/deals_cycle_F.txt) · [details](results/rings_engines_20261230/two_jack/README.md) · [paper 3, version 2, Section 9](papers/Georgiev_BMN_periodic_blocks_preprint.pdf)

## 2026-12-30 — The ring theory extended: other pack sizes and other packs

- **Any cut works, not only the Jack.** Cycles can be cut wherever the state of play is the same on every lap, and matching pieces join freely: 130,414 new full-pack cycles at 48 to 78 cards ([details](code/linux/segments/crossing/README.md)).
- **First infinite equal deals of the full pack at 54 to 62 cards:** 25,385 deals ([details](results/rings_fullpack_rewound_20261230/README.md)), and now 998 more at 54 to 60.
- **Two new engines**, the big pieces that carry the rings reached from equal deals: `KAKAKAAJ` and `KQKQKQQJ`, eleven in all with one Jack ([details](results/rings_engines_20261230/README.md)).
- **6,574 more full-pack cycles** at sizes other than 52, odd sizes included.
- **Two, three or more packs shuffled together:** any cycles built from blocks for the standard pack join into an infinite game for 104 cards, 156 cards and so on ([paper 3, version 2, Section 10](papers/Georgiev_BMN_periodic_blocks_preprint.pdf)).
- **Packs with fewer courts:** 711,202 new cycles, 249,036 of them reached from 18.6 million equal deals ([details](results/reduced_pieces_20261230/README.md)).
- **And 207,436 more** in such packs, 6,111 of them reached from 163,556 equal deals ([details](results/rings_reduced_20261230/README.md)). A [table of all 400 packs](results/ALL_PACKS.txt) gives an example for each size.
- **Long blocks:** pieces with few courts and many blanks, up to 93 cards, give 708 new infinite equal deals of the full pack at 54 to 64 cards, in 102 new cycles, and about 1.46 million deals of smaller packs ([details](results/long_blocks_20261230/README.md)).
- **A formula for pieces:** infinitely many of them, with one Jack, any number of Queens and gaps given by powers of two ([program](code/linux/segments/blocks/theory/levels.py)).
- **Pieces of all packs in one pool:** 165,771 new cycles of the full pack at 53 to 78 cards ([details](results/pooled_pieces_20261230/README.md)).
- **The two-Jack piece works in packs with fewer courts too:** 1,074 more cycles; every one of the 554 with an even size is reached, by 22,770 equal deals ([details](results/two_jack_reduced_20261230/README.md)).

## Earlier entries

**2027-01-01** — 45,950 new cycles of the full pack at 35 to 78 cards, found next to the known ones; none at the even sizes up to 54 cards ([details](results/neighbours_20270101/README.md)).

**2027-01-01** — 33 new cycles of the full pack at 45 to 47 and 55 to 57 cards, of a new kind in which both hands stay long, and 1,130 new infinite deals: 690 with 46 cards, 440 with 56 ([details](results/court_orders_20261230/tricks_12/README.md)).

**2027-01-01** — 27 cards: all cycles known, there are 10 ([details](results/census_odd_27/README.md)). 33 cards: 18 new cycles ([details](results/census_odd_33/README.md)).

**2027-01-01** — Proved: the full pack has infinite cycles at infinitely many pack sizes ([details](results/added_blanks_20270101/README.md)).

**2027-01-01** — 1,377,876 new cycles of the full pack at 72, 74 and 76 cards, made by adding blanks to cycles of smaller packs ([details](results/added_blanks_20270101/README.md)).

**2027-01-01** — New picture: how long the infinite cycles are, for every even pack of 24 to 52 cards. The largest groups come back in larger packs when blanks are added to the long hand ([details](results/cycle_map/README.md#how-long-the-cycles-are)).

**2027-01-01** — New maps: where the infinite cycles start, for every even pack of 24 to 52 cards, with the number of cycles ([details](results/cycle_map/README.md)).

**2027-01-01** — The search without cuts is faster: it now also plays backward from the start, up to 3.5 times as fast in the heavy pieces measured, with the same cycles ([details](code/linux/census_lazy/balanced/README.md)).

**2026-12-31** — The heavy promising pieces, where most known cycles lie, are now cut into portions: 2,930 subpieces to search first, open to volunteers ([details](contribute/cycle_map/README.md)).

**2026-12-31** — Paper 2, version 2, corrected again: all 9,055 known infinite deals of the standard pack with the cycles of 56 and 81 tricks, and more references ([PDF](papers/Georgiev_BMN_generative_grammar_preprint.pdf)).

**2026-12-31** — Volunteer pages brought up to date: one command to start, always without cuts, and what the promising places gave so far ([how to take part](contribute/cycle_map/README.md)).

**2026-12-31** — A fast search mode that keeps every known cycle of the full pack up to 52 cards: all 183,336 cycles of the 30-card pack in 26 seconds. It is learned from known cycles, so it proves nothing ([details](code/linux/census_lazy/balanced/README.md)).

**2026-12-31** — Which decks are solved: every full pack of even size up to 34 cards; the page now also counts the promising pieces solved above that ([map](results/cycle_map/README.md)).

**2026-12-31** — The exact census program is mostly about 1.3 times faster again without cuts, with the same results; please rebuild it ([details](code/linux/census_lazy/balanced/README.md)).

**2026-12-31** — How much work an exact map is: a program that estimates the size of any piece in seconds, and the sizes for 36, 42 and 52 cards ([details](results/cycle_map/sizes/README.md)).

**2026-12-30** — The exact census program is 1.3 to 1.5 times faster again, with the same results; please rebuild it ([details](code/linux/census_lazy/balanced/README.md)).

**2026-12-30** — Fill the map of infinite games: random tasks for volunteers, all without cuts, with maps of the full pack from 36 to 52 cards ([maps](results/cycle_map/README.md), [how to take part](contribute/cycle_map/README.md)).

**2026-12-30** — The exact census program is about 1.7 times faster, with the same results; please rebuild it ([details](code/linux/census_lazy/balanced/README.md)).

**2026-12-30** — 711,202 new cycles in packs with fewer courts, 249,036 of them reached from equal deals ([details](results/reduced_pieces_20261230/README.md)).

**2026-12-30** — First infinite equal deals of the full pack at 54 to 62 cards: 25,385 deals from 1,260 cycles ([details](results/rings_fullpack_rewound_20261230/README.md)).

**2026-12-30** — All full-pack cycles of 11 tricks up to 78 cards: 472, all known before ([details](results/court_orders_20261230/README.md)).

**2026-12-30** — 170,638 more infinite deals in the master list, now 46,481,229 ([counts](results/infinite_counts.md)).

**2026-12-30** — The balanced hunt at 52 now uses only the cuts `J0CUT JSEQ`; all cuts tested on the 9.86 million full-pack cycles of the bank ([details](code/linux/census_lazy/CUTS_STATUS.md#every-cut-against-the-bank-2026-12-30)).

**2026-12-30** — Paper 2, version 2: corrected counts and the known cycles that the census misses ([PDF](papers/Georgiev_BMN_generative_grammar_preprint.pdf)).

**2026-12-30** — The 12 cycles found with Long's method grow to 56, with 1,710 new equal deals at 40, 42 and 64-72 cards ([details](code/linux/bank_sync/batch15_2026-12-30/README.md)).

**2026-12-30** — 12 new full-pack cycles: 9 tricks at 64-72 cards, 10 tricks at 40-43, found with C. D. Long's method ([details](results/court_orders_20261230/README.md)).

**2026-12-30** — On hold: the mid-hand hunt at 52 and the mid-hand census at 36 ([BALANCED_52.md](contribute/BALANCED_52.md#the-mid-hand-hunt)).

**2026-12-29** — 130,414 new full-pack cycles at 48-78 cards, 48 of them at 52; no equal deal reaches those up to 60 ([details](code/linux/segments/crossing/README.md)).

**2026-12-29** — Paper 3, version 2: cycles can be cut wherever the state of play is the same on every lap ([PDF](papers/Georgiev_BMN_periodic_blocks_preprint.pdf)).

**2026-12-29** — 1,750 new full-pack cycles at odd sizes 33-41 ([details](code/linux/segments/crossing/README.md)).

**2026-12-29** — Census cuts `J0LEAD JSEQ` keep all 25,456 cycles of the exact census at 34, the second J0 family included (corrected 2026-12-30: they lose cycles at 40 and 42). New queue: the mid-hand census at 36 ([BALANCED_52.md](contribute/BALANCED_52.md#the-mid-hand-census-at-36)).

**2026-12-29** — Longest finite games: 2.25e13 more deals, 18,095 new games in the top 100,000; the whole list rescored. Record 8,344 stands ([list](results/longest_games/top100k_turns_tricks_deck.txt)).

**2026-12-29** — C. D. Long's six-trick cycle ([Hexagon](https://hexagonmath.org/abs/2611.00846v1)): it was not in our bank and is now; 19 equal deals enter it. Our full-pack census is not exhaustive for cycles with two long hands ([details](results/long_six_trick_20261229/README.md)).

**2026-12-28** — Rings up to 78 cards: 7,379 new cycles; the pattern list of the `J-` class ends at 78 with the known blocks ([details](results/rings_66_78_20261228/README.md)).

**2026-12-28** — 28 new full-pack patterns at 54-64 cards, no new frame ([details](results/patterns_54_64_20261228/README.md)).

**2026-12-28** — Packs without Jacks: the Queen takes the Jack's role; 9,965 new cycles ([details](results/rings_jackfree_20261228/README.md)).

**2026-12-28** — 138,764 new cycles in reduced packs from the block theorem ([details](results/rings_reduced_20261228/README.md)).

**2026-12-28** — 243,438 new full-pack cycles at 54-64 cards from the block theorem ([details](results/rings_54_64_20261228/README.md)).

**2026-12-28** — How patterns and frames change with the pack size ([details](code/linux/growth/morph/README.md)).

**2026-12-28** — Cycles of the exhaustive reduced-pack searches: 2,825 cycles, 123 new; the 4 cycles of the second Jack family added to the bank ([details](results/brute_analysis_20261228/README.md)).
