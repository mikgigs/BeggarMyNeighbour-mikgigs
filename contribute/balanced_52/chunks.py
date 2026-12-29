"""Chunks of the balanced census of the full pack at 52 cards (smallest hand at least 18 cards).
4,194,880 pieces (fixed by: N=52, M0MIN=18, SPLITK=14), cut into 4,097 chunks of 1,024 consecutive pieces.
Chunk C0000 = pieces 0..1023, ..., C4096 = pieces 4194304..4194879."""
PIECES = 4194880
SIZE = 1024
NCHUNKS = (PIECES + SIZE - 1) // SIZE

def name(k):
    return 'C%04d' % k

def pieces(k):
    first = k * SIZE
    return first, min(first + SIZE, PIECES) - 1

def number(chunk):
    return int(chunk.lstrip('Cc'))
