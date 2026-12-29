"""Chunks of the balanced census of the full pack at 52 cards (smaller hand at least 18 cards).
4,194,880 pieces (numbering fixed by N=52, M0MIN=18, SPLITK=14), in 4,097 INTERLEAVED chunks: chunk k holds the pieces
q with q % 4097 == k (k, k + 4097, k + 8194, ...), 1,023 or 1,024 pieces each. Every chunk is an even sample of the whole
search, so chunks cost about the same and every returned chunk improves the cost map and the time estimate."""
PIECES = 4194880
NCHUNKS = 4097
SIZE = 1024          # pieces per chunk (the last 448 chunks have 1,023)

def name(k):
    return 'C%04d' % k

def pieces(k):
    return range(k, PIECES, NCHUNKS)

def chunk_of(piece):
    return piece % NCHUNKS

def command(k):
    return f'env M0MIN=18 SPLITK=14 NOWEIGHT=1 USTEP={NCHUNKS} UOFF={k} ./lcbal 52 > {name(k)}.txt'
