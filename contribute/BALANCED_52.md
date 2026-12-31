# The balanced census of the standard pack (52 cards)

## Why

In 2026 C. D. Long proved that the shortest cycle of the standard pack has 6 tricks and that it is unique
([NEWS](../NEWS.md), [`results/long_six_trick_20261229/`](../results/long_six_trick_20261229/README.md)). Our searches had
missed it: both of its hands always hold at least 22 cards, and every search we ran starts from a short hand. Nobody has
searched the cycles of the standard pack whose two hands both stay long.

This task does it with our exact census (no learned cut, nothing assumed about the cycles): **every cycle of the
52-card pack whose smaller hand never drops below 18 cards**. Each cycle is found exactly once, from one start position.

## The pieces

The search is cut into **4,194,880 pieces**, grouped into **4,097 chunks** of about 1,024 pieces (`C0000` to `C4096`).
The chunks are interleaved: chunk `C0123` holds the pieces 123, 4220, 8317, ... (every 4,097th piece). The cost changes slowly from chunk to
chunk (in one run from 125 to 19 seconds within 360 chunks), so a few chunks do not tell the total time. Most pieces take less than a second, but a few take hours on one
thread, and they dominate the total (about a hundred CPU-years in all). That is why there is also a hunt. Progress, with a map of
all chunks (free, claimed, done and how heavy, where cycles were found) and a map of where the heavy pieces are:
[`results/balanced_census_52/PROGRESS.md`](../results/balanced_census_52/PROGRESS.md).

## How to take part

1. **Build** the program (C with OpenMP; Linux, macOS or WSL):

   ```bash
   gcc -O3 -march=native -fopenmp -o lcbal code/linux/census_lazy/balanced/lcbal.c -lm
   ```

2. **Check your build** on a small piece with many cycles (a few seconds):

   ```bash
   env M0MIN=3 M0MAX=17 SPLITK=14 NOWEIGHT=1 UFIRST=19173 ULAST=19173 OMP_NUM_THREADS=1 ./lcbal 42 | grep '^D '
   ```

   It must print `D 19173 17 25722952 1552` and the seconds. If you like, run also the piece that holds Long's cycle (much longer):

   ```bash
   env M0MIN=18 SPLITK=14 NOWEIGHT=1 UFIRST=3252868 ULAST=3252868 OMP_NUM_THREADS=1 ./lcbal 52 | grep -E '^[CD] '
   ```

   It must print `C 3252868 ---QK-A-----Q---Q-A---QK-A----/-J----J-K-J--AK-----J-` and a `D 3252868 22 ...` line.

3. **Reserve chunks.** See which are free:

   ```bash
   python contribute/balanced_52/next.py 5
   ```

   Then open an issue titled `claim C0123` (or several: `claim C0123 C0124`), using the *Claim balanced chunks* template, or
   send a pull request that adds your lines to [`balanced_52/claims.tsv`](balanced_52/claims.tsv). Claims are recorded
   daily. A claim with no result after 14 days becomes free again. Our own machines take chunks from the top end
   (`C4096` downward), so start from the bottom.

4. **Run** each chunk with the command that `next.py` prints, for example:

   ```bash
   env M0MIN=18 SPLITK=14 NOWEIGHT=1 USTEP=4097 UOFF=123 ./lcbal 52 > C0123.txt
   ```

   The program uses all cores (set `OMP_NUM_THREADS` to use fewer). It writes one `D` line per finished piece and one
   `C` line per cycle, as it goes. If it is stopped, keep the file: the pieces with a `D` line are done, and you can run
   the rest later with `RESUME=C0123.txt` added to the same command and `>>` instead of `>`: the program then skips the
   pieces already done (`progress.py` counts only pieces with a `D` line). Do not change `M0MIN`, `SPLITK`, `USTEP` or the
   size: they fix the numbering of the pieces and chunks.

5. **Send the result**: a pull request that adds `C0123.txt` to
   [`results/balanced_census_52/returned/`](../results/balanced_census_52/returned/), or attach the file to your claim
   issue.

## The hunt

The exact census is long. The project's **hunt** runs the same pieces and chunks (named `H0000` to `H4096`) in a fast mode that is
**not exhaustive**: the learned cuts of the cycle census (`J0CUT JSEQ`), and work split by a budget
(`SPLIT=1 BUDGET=60000000`). A cycle
the hunt finds is real (it is replayed); a hunt that finds nothing proves nothing, which is what the exact census is for.

**Splitting.** A piece that reaches 60 million positions does not stop: every branch it has not entered yet is written
out as a work item, a line `S piece path` (the path is the branch taken at each choice point from the piece's start), and
its `D` line ends in `T`. `ITEMS=H0123.txt` runs the items of a returned file: each item replays its path and then
searches in full, and writes `E piece path m0 positions cycles seconds` (with `T` and new `S` lines if it reaches the
budget again). The items of a piece divide its search exactly: nothing is searched twice, and their positions and cycles
add up to those of the unsplit piece (checked on Long's piece, 160 items in 5 rounds, and on 25 pieces at 36 cards
without the learned cuts, 198,044 items in 15 rounds). So the hunt goes in passes: the first pass runs every chunk and
gives a picture of the whole census (about 60 % of the pieces finish in it); later passes run the open items, the most
promising first (the command for round `r` of chunk `k` is `items_command(k, r)` in
[`balanced_52/chunks.py`](balanced_52/chunks.py); output `H0123_2.txt`, `H0123_3.txt`, ...). The progress page counts the pieces finished and the open items.
On a GPU, which searches a piece as tens of thousands of parallel branches, splitting would write far too many items, so
the project's GPU passes use a plain budget instead: pass 1 at 60 million positions per piece (a `T` without `S` lines). In
a sample of 42 pieces, 81 % finish within 30 million, 88 % within 60 million, and no more within 300 million. Pass 1 is therefore a
filter for the easy pieces, not a search for cycles that lie deep, such as Long's. A later pass reruns the stopped pieces from their
start with a larger budget (`RETRY`; `retry_command(k, budget)` in `chunks.py`); its budget is decided when pass 1 is complete. A piece counts as
finished when one of its runs ends without `T`.

Long's cycle is found by the hunt in its piece:

```bash
env M0MIN=18 SPLITK=14 NOWEIGHT=1 J0CUT=1 JSEQ=1 BUDGET=3000000000 UFIRST=3252868 ULAST=3252868 OMP_NUM_THREADS=1 ./lcbal 52 | grep -E '^[CD] '
```

(one to two minutes; it must print the `C` and `D` lines of
[`long_piece_j0cut_jseq.txt`](../results/balanced_hunt_52/long_piece_j0cut_jseq.txt), apart from the seconds). It also tests your build.

**Changed 2026-12-30: the hunt keeps only the cuts `J0CUT JSEQ`.** It looks for balanced cycles in which no Jack is answered at
once by a court. We replayed all 9.86 million full-pack cycles of the bank against each cut
([table](../code/linux/census_lazy/CUTS_STATUS.md#every-cut-against-the-bank-2026-12-30)): `CC2` loses 6 of the 13 balanced cycles
we know, `JRUN` loses many cycles of the other classes, and `JCC` loses none but saves only about 1 %. Without the three, the first
pass takes about 1.6 times as many positions at the same budget ([42 sample pieces](../results/balanced_hunt_52/sample_j0cut_jseq.txt)).
Long's piece takes 1,272,651,724 positions ([output](../results/balanced_hunt_52/long_piece_j0cut_jseq.txt)); with the budget of
300 million its cycle was already missed with `JCC CC2=3`, so the budget of the second pass is still open. The project started
the first pass again from zero with these settings.

**The cuts were checked on known cycles.** For a sample of known cycles of the full pack (the class whose smallest hand
is `J-` at 44, 46 and 48 cards, and the class whose smallest hand has 3-17 cards at 36, 38 and 40, the largest sizes where
such cycles are known), the search of the cycle's own piece, restricted to its order of courts, was run with and without
the cuts: they kept every sampled one (745 of 745 in the class 3-17, all known ones at 40 and 300 sampled at 36 and 38;
in the `J-` class, 57 of 57). **But they do not keep every known cycle:** the second J0 family
(`*JQJKKJ/*QAQ*A*QJ`, 2 cycles at 34 cards and 2 at 36) is lost at 34 by each of `J0CUT`, `JRUN` and `CC2=3`, and at 36
by `J0CUT`. The cuts `J0LEAD JSEQ` keep it (but lose other cycles at 40 and 42 cards), and take about 100 times more positions (on the pieces at 34 that hold the
known cycles); the hunt keeps the fast cuts and may miss
cycles of that kind. `JRUN` also loses all 48 known cycles at 52 cards with the smallest hand `Q--`. An earlier version of the hunt (2026-12-29) also limited how far a hand may fall below
the smallest hand in the middle of a trick (`DIP=-1`, a third of the smallest hand). Known cycles fall further (2 cards
at a smallest hand of 3, 3 at 4, 5 at 9), so that limit is dropped; the chunks run with it are kept in
[`returned_dip/`](../results/balanced_hunt_52/returned_dip/) and are run again. Everything else works as above with `--hunt` added to the
scripts: `python contribute/balanced_52/next.py 5 --hunt` prints the free hunt chunks and their commands, the project's claims go to
[`balanced_52/hunt_claims.tsv`](balanced_52/hunt_claims.tsv), results to
[`results/balanced_hunt_52/returned/`](../results/balanced_hunt_52/returned/), progress in
[`results/balanced_hunt_52/PROGRESS.md`](../results/balanced_hunt_52/PROGRESS.md). The project takes hunt chunks from
the top (`H4096` downward).

**Volunteers run only the exact census (the chunks `C0000` to `C4096` above).** It is the one that counts as proof. The hunt uses learned cuts and a budget,
and the project runs it itself; please do not claim `H` chunks.

## How results are accepted

The repository is public: anyone can read it, copy it, open issues and send pull requests, but only the maintainer can
change it. A pull request changes nothing until it is reviewed and merged.

- A **result** pull request may only **add result files** (for the balanced census: one file under
  `results/balanced_census_52/returned/`, and your lines in `contribute/balanced_52/claims.tsv`). A pull request that
  also changes code, scripts or other files is not merged as a result; send code changes separately, with a reason.
- Results are **data, not trusted claims**. Every cycle is replayed to an exact repeat before it enters a list or the
  cycle bank, and we rerun a few pieces of returned chunks at random and compare the counts. A chunk whose rerun
  differs is run again.
- Please do not run code from other people's pull requests or issues on your machine; use the programs in this
  repository.

## What we do with the results

Every day we collect the returned files, check that each piece of a chunk has its `D` line, replay every cycle found to
an exact repeat, put new cycles into the cycle bank and update the progress page and the counter in the README. A new
cycle is announced in the [NEWS](../NEWS.md) with the name of whoever found it, unless they prefer not to be named.

## The mid-hand hunt

**On hold since 2026-12-30: please do not claim `M` chunks.** The budgets are too small for the cycles we know: three of the four pieces
with the 48 known cycles were run to 300 million positions, and two of them to 8 billion, without finding one.

The same hunt for the other class that no census of ours reaches at 52 cards: cycles whose smallest hand has 3 to 17
cards (at 36 to 40 there are 20,560; at 52 we know 48, all with the smallest hand `Q--`). Its cuts are `J0CUT JSEQ JCC CC2=3`,
without `JRUN`: they keep all 48, but can lose cycles like the second J0 family, see above. The budget is a second limit:
the 48 cycles sit in four pieces (951176, 951688, 952712, 954760); the three of them that were run (not 951176) reach
300 million positions before finding any. Same program and scripts with `--mid` instead of `--hunt`: 7,275,384 pieces (`M0MIN=3
M0MAX=17`) in 7,105 interleaved chunks `M0000` to `M7104`, claims in
[`balanced_52/mid_claims.tsv`](balanced_52/mid_claims.tsv), results in
[`results/mid_hunt_52/returned/`](../results/mid_hunt_52/returned/), progress in
[`results/mid_hunt_52/PROGRESS.md`](../results/mid_hunt_52/PROGRESS.md). A sample of 41 pieces (every 180,000th) with
a budget of 30 million positions: 13 stopped by the budget, no cycle, 2.9 s per piece on average. The project runs it on
its GPU if the hold is lifted.

## The mid-hand census at 36

**On hold since 2026-12-30: please do not claim `Q` chunks.** The cuts `J0LEAD JSEQ` keep every cycle of the exact census at 34,
but they lose two of the new ten-trick cycles at 40 cards and two at 42
([details](../results/court_orders_20261230/README.md)), so they are not safe and this census would not close the class.

The same class (smallest hand 3 to 17 cards) at 36 cards, with the cuts `J0LEAD JSEQ` only. These keep all
25,456 cycles of the exact census at 34, including the second J0 family (`*JQJKKJ/*QAQ*A*QJ`, found only by the exact
census), while `J0CUT`, `JRUN` and `CC2=3` each lose that family. At 36 the known list (19,872 cycles of this
class) comes from a census with those cuts, so new cycles may be found. Scripts with `--mid36`: 7,275,384 pieces in
7,105 interleaved chunks `Q0000` to `Q7104`, claims in [`balanced_52/mid36_claims.tsv`](balanced_52/mid36_claims.tsv),
results in [`results/mid_census_36/returned/`](../results/mid_census_36/returned/). Pass 1 with a budget of 30 million
positions per piece; pieces marked `T` are rerun with `RETRY` and a budget of 300 million (`retry_command(k, 300000000)`
with `--mid36`). The piece of the family at 36 (460197) needs the second pass: it reaches 30 million positions with
no cycle and finds both family cycles before 300 million
([`check_family_460197_b300M.txt`](../results/mid_census_36/check_family_460197_b300M.txt)). Lowest priority of the
project's queues.
