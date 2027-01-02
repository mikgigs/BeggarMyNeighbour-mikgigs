# lcbal: the exact census in numbered pieces

`lcbal.c` is the lazy census of the full pack (`../skel_j0/lazycensus_skel.c`, no learned cut) with the work cut into
numbered start pieces, so that a long search can be shared between machines and resumed:

- `UFIRST`, `ULAST`: run only the pieces in this range (the numbering is fixed by the size and by `M0MIN`, `SPLITK`).
- `USTEP`, `UOFF`: run only the pieces q with q % USTEP == UOFF (an interleaved chunk: USTEP=4097, UOFF = chunk number).
- `RESUME=file`: skip the pieces that already have a D line in that file. To resume an interrupted chunk: `RESUME=C0123.txt ... >> C0123.txt`.
- `M0MIN`: only cycles whose smaller hand never drops below this many cards.
- Output, as each piece ends: `D piece m0 positions cycles seconds`, and `C piece cycle` for each cycle (census start form).
- Hunt mode (not exhaustive): `DIP=d` stops a line when a hand falls more than d cards below the smallest hand in the
  middle of a trick (`DIP=-1`: d = ceil(m0/3)); `BUDGET=n` stops a piece after n positions and marks its D line with `T`.
  With learned cuts (`J0CUT JSEQ` since 2026-12-30), which keep the six-trick cycle, these give the hunt of
  [`contribute/BALANCED_52.md`](../../../../contribute/BALANCED_52.md). The six-trick cycle appears in its piece at position
  214,164,624 with `DIP=-1` and at 256,393,917 without it. `DIP` is not used by the hunt any more: known cycles
  with a smallest hand of 3-17 cards fall further than ceil(m0/3) in the middle of a trick.
- `SPLIT=1` with `BUDGET=n`: a unit that reaches n positions writes every branch it has not entered as a work item
  `S piece path` instead of stopping (path: one digit per choice point from the piece's start; reveal blank 0 / court 1,
  rank fix by penalty 1-4, penalty paid in full: rank now 0 / raise the bound 1). `ITEMS=file` runs the S lines of a file
  (with `RESUME` on its own output); output `E piece path m0 positions cycles seconds[ T]`, and new S lines. The units of
  a piece add up exactly to the unsplit run.
- `RETRY=file`: run only the pieces whose D line in that file ends in `T`, for a second pass with a larger `BUDGET`
  (with `RESUME` on its own output file if it is interrupted).
- `J0LEAD=1`: the J0 cut only for a Jack that opens the trick (the first court in the pile) and is answered at once by a
  court; a Jack played while paying an earlier court may be answered at once. Sets `J0CUT`. With `JSEQ` and no other learned cut it
  keeps every one of the 25,456 cycles of the exact census at 34 (smallest hand 3-17), the second J0 family
  (`*JQJKKJ/*QAQ*A*QJ`) included; `J0CUT`, `JRUN` and `CC2=3` each lose that family. **Not safe in
  general:** it loses the ten-trick cycles at 40 and 42 of
  [`results/court_orders_20261230/`](../../../../results/court_orders_20261230/README.md).
- `JRUNV=2` (with `JRUN=1`): a weaker JRUN that also allows runs of 1 and 3 blanks after a Jack. `J0LEAD JSEQ JRUN
  JRUNV=2 JCC` also keeps all 25,456 cycles at 34, with about a quarter fewer positions than `J0LEAD JSEQ`. The rule was
  fitted to those cycles, so it is less safe at other sizes. `JCC` works with `JSEQ`; it no longer needs `JRUN`.
- `SEED=n`: tries the branches in another order (n = 1, 2, ...). The tree is the same, so a finished piece gives the same count and the same
  cycles; a piece stopped by `BUDGET` reaches other parts of it. Checked at 24 cards (complete, 20 cycles) and on pieces at 52. Not with `SPLIT` or `ITEMS`.
- `PIECES=file`: run only the pieces listed in the file, one number per line (used by [`contribute/cycle_map/`](../../../../contribute/cycle_map/README.md)).
- `UNITOF="T0 T1 A F0 F1"`: print the piece that holds a given start (tail courts, split, first cards) and stop.

- **Compact play (2026-12-30, exact):** the search now runs on a small state (court bits and court numbers) and plays court by court
  instead of card by card: about 1.7 times as fast without learned cuts. The tree is the same, so the `D` and `C` lines are the same
  apart from the seconds. Checked against the old play: complete packs at 24 cards, parts at 26, 28 and 36, all 25,456 cycles of 18
  pieces at 34, and the piece of the six-trick cycle at 52. It is used when no other cut than `J0CUT`, `J0LEAD`, `JSEQ` is on, with `NOWEIGHT=1` and without
  `SPLIT` or `ITEMS`; `NOCOMPACT=1` switches it off. Results of older builds stay valid.
- **Complete layouts (2026-12-30, exact):** without cuts, 93 to 96 % of the positions of the heavy pieces measured at 52 come after all 16 courts have a place and only
  ranks are open. All other hidden cards then become blanks at once, and a smaller state plays on. In addition, a hidden card is now turned over without
  going back to the start of the trick loop. Without cuts, and with `J0CUT JSEQ`, this is mostly 1.3 to 1.6 times as fast as the compact play alone; with `JRUN`, `JCC` or `CC2` it is not used, like the compact play. Finished pieces give
  the same positions and the same cycles. Checked against the build before: the complete pack at 24 cards, parts at 26, 28, 36 and 52, without cuts and with `J0CUT JSEQ` or `J0LEAD JSEQ`, and with `SEED`.
  Two things differ: the order of the `C` lines, and the part of the tree that a piece stopped by `BUDGET` has seen.
- **`RANKS` (2026-12-30, exact):** the comparison with the start no longer opens every rank it meets; if the position cannot equal the start, the play may go on undecided,
  and a cycle found that way is checked at the end for being its smallest start. The cycles are the same; the number of positions is not.
  - `RANKS=1` (default): in complete layouts only. 2 to 8 % fewer positions in the pieces measured at 52, 11 to 18 % in three runs with cycles at 36.
  - `RANKS=2`: also while cards are hidden. For light pieces: in some up to a quarter fewer. The piece of the six-trick cycle takes 17 % more, so not for heavy pieces.
  - `RANKS=0`: the earlier tree. **Use it to compare position counts with older results or with the GPU program.**
- **Complete layouts in registers (2026-12-31, exact):** the same tree and the same counts, written so that the whole state stays in registers and nothing is called or copied.
  Without cuts 1.1 to 1.5 times as fast as the build before in 13 pieces at 36 to 52 cards, mostly about 1.3. Checked against it: complete packs at 20 and 24 cards, parts at 28, 36, 42 and 52,
  without cuts, with `J0CUT JSEQ` and `J0LEAD JSEQ`, with `RANKS` 0, 1 and 2, with `SEED`, and the piece of the six-trick cycle. Only a piece stopped by `BUDGET` ends up to three positions earlier. `piece_size.c` has it too: the same probes give the same estimate, 1.7 times as many probes a second.
- **Two ways (2027-01-01, exact):** in heavy pieces nearly all the time goes into complete layouts where only ranks are open. Such a layout is now played on from the start and
  also undone before it, on the same open ranks. On a cycle every hand at a trick boundary ends with a complete won pile, that is with its last court and exactly that court's penalty in blanks.
  So the last pile of the leader is determined: going up from its last court, an earlier court belongs to the same pile exactly when fewer blanks follow it than its penalty. A position before
  the start must obey the same rules as one after it: no hand smaller than the smallest hand of the start, and no position smaller than the start. Both sides ask the same kind of question (is the
  rank of this court its lower bound, or higher?), and the choice whose question is answered next decides much of the gain. Every 128th layout is measured with five choices; the others take the
  best one so far, or the earlier engine where the gain is small (light pieces).
  - Time on the same sampled layouts of heavy subpieces: class M at 48, 50 and 52 cards 2.1 to 3.5 times as fast, class S at 44 to 52 cards 1.0 to 1.4 times.
  - Checks: the complete pack at 24 cards and whole pieces at 30, 40 and 42 cards give the same cycles as before; every eighth known cycle of the full pack up to 62 cards (1,235,212) passes all rules with each of the choices.
  - The cycles are the same, **the position counts are not** (fewer in heavy pieces). `TWOWAY=0` gives the earlier engine and its counts; the estimated sizes and the graphics card program count that way. Not used with `J0CUT` or `J0LEAD`.
- **`PATTERNS=file` (2026-12-31, learned, not exact): the fast mode that keeps every known cycle.** Take the start position as a word of blanks and courts, with `/` between the hands, and slide a window
  over it. `patterns/start_12.txt` lists the 12-place windows that occur in any known cycle of the full pack up to 52 cards (`start_10.txt`: 10 places). A start with any other window is skipped, as soon as
  the window is complete. The known cycles cannot be lost, because the list is made from them; the question is what else is lost.
  - Piece M19173 at 42: 25,722,952 positions without cuts, 2,613 with `start_12`, the same 1,552 cycles. The piece of the six-trick cycle at 52: 116,454, instead of 1,273 million with `J0CUT JSEQ`. Piece M485733 at 36: 4,570 million, 50 million, the same 5 cycles.
  - The complete packs of 24, 26, 28 and 30 cards: all 10, 20, 6,304 and 183,336 cycles, the last in 26 seconds on two threads.
  - Estimated size of complete packs with `start_12`: about 4e10 positions at 36 cards, 1.5e11 at 38, 5e11 at 40 (without cuts: 9e14 at 36).
  - `start_12_all.txt` is made from the cycles of all sizes up to 78 cards. It opens more places (for example the pieces S20616 and S16520 at 52, which `start_12` skips at once) and costs several times more.
  - **Blind test:** lists made before 2026-12-31 were tried on the 143,319 cycles found that day without assuming a form. They keep 143,240 at 12 places, among them both at 52 cards, which `J0CUT` loses.
    The lost ones: 74 at 56 cards, both at 54, two at 55 and one at 53.
  - **What it does not find:** kinds unlike all others. A list made without the cycles in which a Jack is answered at once by a court finds none of those 78 again at 9 or more places, and 12 at 8 places.
    So it finds more of the known kinds quickly; new kinds need shorter windows, or no cut. It is **not for volunteer tasks**, which always run without cuts, and a finished piece is not proved.
  - **Early window check (2026-12-31, on by default with `PATTERNS`; `PART=0` switches it off):** a window that still has hidden cards is cut as soon as no window of the file agrees with its known places.
    It loses no cycle that the complete windows keep. Complete packs: 28 cards 362,653 positions instead of 1,843,772, the same 6,304 cycles; 30 cards all 183,336. Three pieces at 52 that took 12,000 million positions
    before (M829568, M895104, M862336) now end at once: no window of the list fits their fixed cards. The position counts above and the estimates of complete packs are those without this check.
  - **Second lists, `start_12_v2.txt` and `start_12_all_v2.txt` (2027-01-01):** the first lists miss all 33 cycles of a new kind (`results/court_orders_20261230/tricks_12/`); the second ones contain their windows as well
    (2,789 and 3,700 windows). Second blind test, the same day: of 476,450 new ring cycles at the odd sizes 35 to 69 the first lists lose none.
  - New list: `cutaudit`, last column, then `patterns/mkpat.c`.
- **The wide fast mode (2027-01-01, learned, not exact): `PATTERNS=patterns/start_12_all_v2.txt PMISS=6 OPENINGS=patterns/openings_full_6.txt`.** It keeps every known cycle and finds far more of the kinds it has not seen. Only for the full pack.
  - `PMISS=n`: a start may have up to n windows that are not in the list (default 0, the strict mode). `PATTERNS2`, `PMISS2`: a second list with its own number.
  - `OPENINGS=file`: a line ends as soon as a trick begins with cards (up to 6, as blank, `J`, or `c` for Q, K, A) that begin no trick of any known cycle. In all 12,077,074 cycles of the full pack (24 to 78 cards) known when the lists were made only 170 such words of 1 to 6 cards occur. Another 658 cycles, found afterwards, keep both rules as well.
  - Complete packs of 24 to 34 cards: every known cycle is found, one by one (603,849 at 34, with 7.8e9 positions, 43 minutes of one thread; since then one more check of the openings, about a quarter fewer positions at 28), and no others.
  - **Hidden families:** each of the 562 orders of Jacks and other courts was left out in turn, and its cycles were tried on rules made from the rest. Cycles found again:

    | Smallest hand | strict windows | wide mode | openings alone |
    |---|---:|---:|---:|
    | 2 | 99.33 % | 99.99 % | 100 % |
    | 3 to 13 | 86.29 % | 99.88 % | 99.98 % |
    | 14 and more | 0 % (0 of 6 families) | 94.64 % (2 of 6) | 99.23 % (4 of 6) |

  - So a new family with two long hands can still be missed. Nothing is proved by it, and it is **not for volunteer tasks**.
  - A heavy piece, M485733 at 36: 36 million positions with strict windows, 20 million in the wide mode, 1.3 million with strict windows and openings; the same 5 cycles. In light pieces and in complete packs the wide mode has more positions than the strict one (8 times at 28).
  - Tests: `patterns/starts.c` (start of each cycle), `patterns/openings_test.c`, `patterns/hidden_family_test.c`.
- **Words over the join (2027-01-02, learned, not exact): `HANDWORDS=patterns/handwords_full_8.txt`, together with the wide fast mode.** After a trick the won pile goes under the winner's hand. Look at the 8 cards
  in every position over this join, as blank, `J`, or `c` for Q, K, A: in all known cycles of the full pack only 517 of the 6,561 possible words occur (143 of 729 with 6 cards: `handwords_full_6.txt`). A line ends at any other word.
  - It makes the heavy pieces much lighter. Positions in the wide mode, the same cycles one by one:

    | | without | 6 cards | 8 cards | cycles |
    |---|---:|---:|---:|---:|
    | 28 cards, complete | 3,992,645 | 2,818,501 | 2,553,414 | 6,304 |
    | 34 cards, complete | 7.8e9 | | 8.0e8 | 603,849 |
    | 36, M273125 | 448,022 | 311,897 | 147,710 | 5,864 |
    | 36, M485733 | 13,470,186 | 4,826,528 | 1,817,863 | 5 |
    | 42, M19173 | 328,451 | 286,228 | 164,226 | 1,552 |
    | 40, sample of class M | 1.80e7 | 3.87e6 | 1.34e6 | |
    | 52, sample of class M | 1.50e8 | 6.01e7 | 2.44e7 | |

  - Complete packs of 28, 30, 32 and 34 cards with 8 cards: every known cycle is found, and no others.
  - **Blind test:** the 878,874 cycles at 56 to 78 cards added on 2027-01-02 were found without any learned rule. The wide mode (`PMISS=6`, openings) keeps all of them; with `PMISS=4` or `2` it would lose 90. Words learned without these cycles keep all of them too.
  - **Hidden families** (as above, on a sample; the words alone): smallest hand 2: 99.99 % found again with 8 cards, 100 % with 6; 3 to 13: 99.53 % and 99.92 %; 14 and more: 95.50 % and 99.94 %. So 6 cards are safer for unknown kinds, and 8 cards are faster.
  - Only for the full pack, and **not for volunteer tasks**. New lists: `patterns/starts.c`, then `patterns/handwords_test.c`; `patterns/handwords_hidden_test.c` is the hidden-family test.
- **How heavy is a piece? `piece_size.c`** estimates the positions of a piece without cuts in seconds, by random probes. Checked on five pieces of known size
  (43 million to 11,000 million positions): all within about 2 % after 20 seconds.

Build: `gcc -O3 -march=native -fopenmp -o lcbal lcbal.c -lm`. Used for the balanced census at 52 cards
([`contribute/BALANCED_52.md`](../../../../contribute/BALANCED_52.md)).
