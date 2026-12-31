# Donating computing power

The searches are split into independent, resumable jobs, so a machine of any size can take a piece.

## The easiest way: fill the map

`python contribute/cycle_map/task.py --run` draws a small task at random and runs it: [`cycle_map/`](cycle_map/README.md), with
[maps of all decks from 36 to 52 cards](../results/cycle_map/README.md). No reservation is needed, and the search runs without any cut, so every
piece you finish is proved. The other open searches are in [`TASKS.md`](TASKS.md).

## Block-solver jobs

An older kind of work: building cycles from words of tricks.

1. Pick a size from `../docs/open_sizes_map.md`.
2. Open an issue saying which size or job range you are taking, so that work is not repeated.
3. Run it. For block-solver jobs, build `code/gpu_bmn/solve_blocks_t.cpp` and use `run_chunk.sh`:

   ```
   bash contribute/run_chunk.sh SIZE WORDS MIN_HAND FIRST_JOB LAST_JOB THREADS
   bash contribute/run_chunk.sh 52 code/gpu_bmn/plan/mol8.txt 18 0 300000 8
   ```

   Keep chunks to about 300,000 jobs. Each job is limited to 10 minutes; jobs over the limit are listed in
   `*.deferred` and should be reported with the results.
4. Rewind any cycles found to equal deals with `code/gpu_bmn/rewind_full.py`.
5. Check the deals, one per line in the form `P/Q`:

   ```
   python contribute/check_deals.py my_deals.txt
   ```

6. Send the deals, the log and the job range in a pull request.

A result enters the shared lists only after this replay check: the deal is played until a position repeats, which proves that
the game never ends.

## How contributions are accepted

The repository is public: anyone can read it, copy it, open issues and send pull requests, but only the maintainer can
change it. A pull request changes nothing until it is reviewed and merged.

- A **result** pull request may only **add result files** (for the map: one file under `results/cycle_map/<cards>/`; for the balanced census: one file under
  `results/balanced_census_52/returned/`, and your lines in `contribute/balanced_52/claims.tsv`). A pull request that
  also changes code, scripts or other files is not merged as a result; send code changes separately, with a reason.
- Results are **data, not trusted claims**. Every cycle is replayed to an exact repeat before it enters a list or the
  cycle bank, and we rerun a few pieces of returned chunks at random and compare the counts. A chunk whose rerun
  differs is run again.
- Please do not run code from other people's pull requests or issues on your machine; use the programs in this
  repository.
