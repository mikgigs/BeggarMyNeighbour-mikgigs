"""Chunks of the balanced census of the full pack at 52 cards (smaller hand at least 18 cards).
4,194,880 pieces (numbering fixed by N=52, M0MIN=18, SPLITK=14), in 4,097 INTERLEAVED chunks: chunk k holds the pieces
q with q % 4097 == k (k, k + 4097, k + 8194, ...), 1,023 or 1,024 pieces each. Every chunk is an even sample of the whole
search, so chunks cost about the same and every returned chunk improves the cost map and the time estimate."""
PIECES = 4194880
NCHUNKS = 4097
SIZE = 1024          # pieces per chunk (the last 448 chunks have 1,023)
# Hunt mode (--hunt on any script): the same pieces and chunks, run with learned cuts that keep C. D. Long's cycle, a
# mid-trick dip limit and a budget of positions per piece. Fast (about 5 s per piece), NOT exhaustive: a preview.
import sys
HUNT = '--hunt' in sys.argv
# SPLIT: a piece that reaches the budget writes its unexplored branches as work items ("S piece path") instead of
# stopping; ITEMS=file runs them ("E piece path ..." lines, and new S lines if they split again). Nothing is searched twice.
HUNT_FLAGS = 'J0CUT=1 JSEQ=1 JRUN=1 JCC=1 CC2=3 DIP=-1 SPLIT=1 BUDGET=30000000'

def name(k):
    return ('H%04d' if HUNT else 'C%04d') % k

def pieces(k):
    return range(k, PIECES, NCHUNKS)

def chunk_of(piece):
    return piece % NCHUNKS

def command(k):
    extra = HUNT_FLAGS + ' ' if HUNT else ''
    return f'env M0MIN=18 SPLITK=14 NOWEIGHT=1 {extra}USTEP={NCHUNKS} UOFF={k} ./lcbal 52 > {name(k)}.txt'

def items_command(k, r):
    """Round r >= 2 of hunt chunk k: runs the S lines of round r - 1 (H0123.txt, then H0123_2.txt, ...)."""
    prev = name(k) + ('' if r == 2 else f'_{r - 1}') + '.txt'
    return f'env M0MIN=18 SPLITK=14 NOWEIGHT=1 {HUNT_FLAGS} ITEMS={prev} ./lcbal 52 > {name(k)}_{r}.txt'

def claims_file(here):
    import os
    return os.path.join(here, 'hunt_claims.tsv' if HUNT else 'claims.tsv')
