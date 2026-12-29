"""Chunks of the balanced census of the full pack at 52 cards (smaller hand at least 18 cards).
4,194,880 pieces (numbering fixed by N=52, M0MIN=18, SPLITK=14), in 4,097 INTERLEAVED chunks: chunk k holds the pieces
q with q % 4097 == k (k, k + 4097, k + 8194, ...), 1,023 or 1,024 pieces each. Chunks are not even
samples of the search: neighbouring chunks are alike and the cost changes slowly with k."""
import sys
# --mid: the mid-hand hunt, the class whose smallest hand has 3 to 17 cards (M0MIN=3 M0MAX=17), 7,275,384 pieces in
# 7,105 interleaved chunks M0000-M7104, run in hunt mode; results in results/mid_hunt_52/, claims in mid_claims.tsv.
# --mid36: the same class at 36 cards (also 7,275,384 pieces, 7,105 chunks Q0000-Q7104) with the cuts J0LEAD JSEQ
# only (they keep all 25,456 known cycles at 34, the second J0 family included; J0CUT, JRUN, JCC, CC2 lose that family).
# Results in results/mid_census_36/, claims in mid36_claims.tsv. ON HOLD (2026-12-30): these cuts lose cycles at 40 and 42.
MID36 = '--mid36' in sys.argv
MID = '--mid' in sys.argv or MID36
N = 36 if MID36 else 52
if MID:
    PIECES, NCHUNKS, CLASS = 7275384, 7105, 'M0MIN=3 M0MAX=17'
else:
    PIECES, NCHUNKS, CLASS = 4194880, 4097, 'M0MIN=18'
SIZE = 1024          # pieces per chunk (some chunks have 1,023)
# Hunt mode (--hunt on any script): the same pieces and chunks, run with learned cuts that keep C. D. Long's cycle, a
# mid-trick dip limit and a budget of positions per piece. Fast (about 5 s per piece), NOT exhaustive: a preview.
HUNT = '--hunt' in sys.argv or MID
# SPLIT: a piece that reaches the budget writes its unexplored branches as work items ("S piece path") instead of
# stopping; ITEMS=file runs them ("E piece path ..." lines, and new S lines if they split again). Nothing is searched twice.
# The balanced hunt uses only J0CUT and JSEQ (since 2026-12-30): CC2 loses 6 of the 13 known balanced cycles, JRUN many cycles of
# other classes, JCC saves only 1 %. The mid-hand hunt (on hold) runs without JRUN.
HUNT_FLAGS = 'J0LEAD=1 JSEQ=1 SPLIT=1 BUDGET=30000000' if MID36 else 'J0CUT=1 JSEQ=1 JCC=1 CC2=3 SPLIT=1 BUDGET=30000000' if MID else 'J0CUT=1 JSEQ=1 SPLIT=1 BUDGET=30000000'

def name(k):
    return ('Q%04d' if MID36 else 'M%04d' if MID else 'H%04d' if HUNT else 'C%04d') % k

def pieces(k):
    return range(k, PIECES, NCHUNKS)

def chunk_of(piece):
    return piece % NCHUNKS

def command(k):
    extra = HUNT_FLAGS + ' ' if HUNT else ''
    return f'env {CLASS} SPLITK=14 NOWEIGHT=1 {extra}USTEP={NCHUNKS} UOFF={k} ./lcbal {N} > {name(k)}.txt'

def items_command(k, r):
    """Round r >= 2 of hunt chunk k: runs the S lines of round r - 1 (H0123.txt, then H0123_2.txt, ...)."""
    prev = name(k) + ('' if r == 2 else f'_{r - 1}') + '.txt'
    return f'env {CLASS} SPLITK=14 NOWEIGHT=1 {HUNT_FLAGS} ITEMS={prev} ./lcbal {N} > {name(k)}_{r}.txt'

def retry_command(k, budget):
    """Rerun the pieces of hunt chunk k that a plain budget stopped (D line ending in T, no S lines), from their root,
    with a larger budget (the GPU passes: 3e8, then 3e9). Output H0123_b300M.txt etc."""
    flags = HUNT_FLAGS.replace('SPLIT=1 ', '').rsplit('BUDGET=', 1)[0] + f'BUDGET={budget}'
    tag = f'{budget // 1000000}M'
    prev = budget // 10                       # the pass before: its T pieces are rerun
    src = f'{name(k)}.txt' if prev <= 30000000 else f'{name(k)}_b{prev // 1000000}M.txt'
    return f'env {CLASS} SPLITK=14 NOWEIGHT=1 {flags} USTEP={NCHUNKS} UOFF={k} RETRY={src} ./lcbal {N} > {name(k)}_b{tag}.txt'

def claims_file(here):
    import os
    return os.path.join(here, 'mid36_claims.tsv' if MID36 else 'mid_claims.tsv' if MID else 'hunt_claims.tsv' if HUNT else 'claims.tsv')
