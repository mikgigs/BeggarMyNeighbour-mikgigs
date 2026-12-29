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
The chunks are interleaved: chunk `C0123` holds the pieces 123, 4220, 8317, ... (every 4,097th piece). So every chunk is
an even sample of the whole search, all chunks cost about the same, and every returned chunk sharpens the map of where the
heavy pieces are and the estimate of the total time. Most pieces take less than a second; a few take minutes, and the heaviest we have seen took 16 minutes on one thread. Progress, with a map of
all chunks (free, claimed, done and how heavy, where cycles were found) and a map of where the heavy pieces are:
[`results/balanced_census_52/PROGRESS.md`](../results/balanced_census_52/PROGRESS.md).

## How to take part

1. **Build** the program (C with OpenMP; Linux, macOS or WSL):

   ```bash
   gcc -O3 -march=native -fopenmp -o lcbal code/linux/census_lazy/balanced/lcbal.c -lm
   ```

2. **Check your build** on the piece that holds Long's cycle (about 16 minutes on one thread):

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
