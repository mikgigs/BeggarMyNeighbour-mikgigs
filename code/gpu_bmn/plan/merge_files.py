"""Merge the deals in rewind_full output files into the master file (each is replayed to a repeat first).

Usage: merge_files.py COURTS SIZE SOURCE_TAG FILE [FILE ...]   prints the number of decks added.
"""
import os, sys, time, multiprocessing
sys.path.insert(0, "gpu_bmn")
import cpu_jobs

LOCK = "ALL_INFINITE_DECKS_MASTER.lock"


class P4:
    def __init__(self, n): self.p = multiprocessing.Pool(int(os.environ.get("BMN_MERGE_PROCS", "4")))
    def __enter__(self): return self.p.__enter__()
    def __exit__(self, *a): return self.p.__exit__(*a)


if __name__ == "__main__":
    cpu_jobs.mp = type("m", (), {"Pool": P4})
    c, z, tag = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    rows = set()
    for name in sys.argv[4:]:
        try:
            for l in open(name):
                l = l.strip()
                if "/" in l and not l.startswith("#"):
                    rows.add((c, z, l.split()[0]))
        except FileNotFoundError:
            pass
    added = 0
    if rows:
        note = ("**Generated unit dictionary (2026-11-06 onwards):** source `" + tag + "` marks deals found by the block solver with "
                "generated words (bits 1 0^a 1 0^b, JJJ...J), rewound from their cycles; each replayed to an exact repeat."
                if tag.startswith("mol") else
                "**12 words with a free block (2026-11-06):** source `" + tag + "` marks courts=4 deals found by the block solver with "
                "the 12 words of alpha12.txt plus one free block of up to 6 tricks, rewound from their cycles with all rank placements; each replayed to an exact repeat."
                if tag.startswith("alpha12_free") else
                "**Rank placements of new cycles (2026-11-07):** source `" + tag + "` marks deals found by playing every K/A/Q placement "
                "of each new cycle, then rewinding the loops; each replayed to an exact repeat."
                if tag.startswith("placements") else
                "**Words of new cycles (2026-11-07):** source `" + tag + "` marks deals found by the block solver with the words of "
                "newly found cycles added to the 13 base words, rewound from their cycles with all rank placements; each replayed to an exact repeat."
                if tag.startswith("words") else
                "**3-card junctions (2026-11-07):** source `" + tag + "` marks deals found by the junction solver with a 3-card small hand, "
                "rewound from their cycles; each replayed to an exact repeat."
                if tag.startswith("junction") else
                "**Generated unit dictionary with the Jack rule (2026-11-07):** source `" + tag + "` marks deals found by the block solver "
                "with generated words and the rule that a court answered by a court is not a Jack, rewound from their cycles with all "
                "rank placements; each replayed to an exact repeat."
                if tag.startswith("jrule") else
                "**Complete search within A/K families (2026-11-08):** source `" + tag + "` marks deals found by the exhaustive GPU search "
                "(bmn_crunch --family 1): one deck per family of Aces and Kings swapped among their places, every member of an infinite "
                "family replayed; no family was only partly infinite. Each replayed to an exact repeat."
                if tag.startswith("family") else
                "**Complete searches (2026-11-11 onwards):** source `" + tag + "` marks deals found by playing every equal deal of the "
                "pack on the GPU (bmn_crunch, in chunks); each replayed to an exact repeat."
                if tag.startswith("complete") else
                "**Cycle bank rewinding (2026-11-16):** source `" + tag + "` marks deals found by rewinding cycles recovered from the "
                "positions saved by earlier runs (rank placements, block-solver traces) and from growth-family walks (one blank inserted "
                "or removed along known cycles); each replayed to an exact repeat."
                if tag.startswith("bank") else
                "**Odd-size junction search (2026-11-16):** source `" + tag + "` marks deals found by the block solver at odd sizes "
                "(no deal there), growing a found cycle by one blank to the even size and rewinding it; each replayed to an exact repeat."
                if tag.startswith("odd") else
                "**Cycle surgery (2026-11-06 onwards):** source `" + tag + "` marks deals found by inserting or removing two blanks "
                "in the positions of known cycles at the neighbouring sizes, then rewinding the new cycles; each replayed to an exact repeat.")
        # one merge at a time: runs side by side all write the master file
        while True:
            try:
                os.mkdir(LOCK)
                break
            except FileExistsError:
                time.sleep(5)
        try:
            added, total = cpu_jobs.merge(sorted(rows), tag, note)
        finally:
            os.rmdir(LOCK)
        cpu_jobs.status(f"merge {tag}: courts {c}, size {z}: {len(rows):,} listed, {added:,} added, master file now {total:,}")
    print(added)
