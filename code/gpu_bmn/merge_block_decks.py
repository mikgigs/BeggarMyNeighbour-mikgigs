"""Merge decks found through solve_blocks into the master file, each deck replayed first.

Usage: python gpu_bmn/merge_block_decks.py DECK_FILE [DECK_FILE ...]
With --skeleton first, the decks are marked as found by rewinding the skeleton cycles again without the old time limit.
"""
import sys

sys.path.insert(0, "gpu_bmn")
import cpu_jobs  # noqa: E402


def main():
    skeleton = sys.argv[1] == "--skeleton"
    rows = []
    for path in sys.argv[1 + skeleton:]:
        for line in open(path):
            d = line.strip()
            if d and not d.startswith("#"):
                x, y = d.split("/")
                flat = x + y
                assert len(x) == len(y) and all(flat.count(c) == 4 for c in "JQKA"), d
                rows.append((4, len(flat), d))
    if skeleton:
        added, total = cpu_jobs.merge(rows, "skeleton_recheck_20261103",
                                      "**Skeleton recheck (2026-11-03):** source `skeleton_recheck_20261103` marks courts=4 deals found by rewinding the skeleton cycles again, up to 30 s per cycle instead of 2 s; each replayed to an exact repeat.")
        text = f"merge of skeleton recheck decks: {len(rows):,} listed, {added:,} added, master file now {total:,}"
        cpu_jobs.status(text)
        cpu_jobs.summary("Merged skeleton recheck decks", text)
        return
    added, total = cpu_jobs.merge(rows, "block_solver_20261103",
                                  "**Block solver decks (2026-11-03):** source `block_solver_20261103` marks courts=4 deals found by rewinding cycles from `gpu_bmn/solve_blocks.cpp`, with every placement of Q, K and A tried; each replayed to an exact repeat.")
    text = f"merge of block solver decks: {len(rows):,} listed, {added:,} added, master file now {total:,}"
    cpu_jobs.status(text)
    cpu_jobs.summary("Merged block solver decks", text)


if __name__ == "__main__":
    main()
