"""Merge a courts=4 --level 2 pattern file into the master file, each deck replayed first.

Usage: python gpu_bmn/merge_level2_patterns.py SIZE PATTERN_FILE
"""
import itertools
import sys

sys.path.insert(0, "gpu_bmn")
import cpu_jobs  # noqa: E402


def main():
    size, path = int(sys.argv[1]), sys.argv[2]
    rows = []
    patterns = 0
    for line in open(path):
        if not line.strip():
            continue
        patterns += 1
        d = line.split()[1]
        slots = [i for i, ch in enumerate(d) if ch == "H"]
        assert len(slots) == 8, d
        for aces in itertools.combinations(slots, 4):
            s = list(d)
            for i in slots:
                s[i] = "A" if i in aces else "K"
            rows.append((4, size, "".join(s)))
    added, total = cpu_jobs.merge(rows, "level2_pattern_20261102",
                                  "**Courts=4 level 2 patterns (2026-11-02):** source `level2_pattern_20261102` also marks courts=4 decks expanded from level 2 searches with short blank runs; each was replayed to an exact repeat.")
    text = f"merge of courts=4 size {size} level 2 patterns: {patterns} patterns, {added:,} decks added, master file now {total:,}"
    cpu_jobs.status(text)
    cpu_jobs.summary(f"Merged courts=4 size {size} level 2 patterns", text)


if __name__ == "__main__":
    main()
