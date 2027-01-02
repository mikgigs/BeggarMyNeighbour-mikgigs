"""What has been searched: reads results/cycle_map/<deck>/*.txt.gz and the older runs, gives two sets of flags per class.
Subpieces (parts of heavy pieces, results/cycle_map/subpieces.tsv): 'D class piece word positions cycles seconds' and 'C class piece word cycle'.
Result file:  '# key value' lines, 'D piece m0 positions cycles seconds[ T]' (T = stopped at the cap), 'C piece cycle',
'F class chunk chunks bits' (a sweep: which pieces of the chunk are finished; zlib + base64), always for one class."""
import gzip, glob, zlib, base64
from decks import *

def chunks(n, cls): return -(-count(n, cls) // CHUNK)
def chunk_pieces(n, cls, k): return range(k, count(n, cls), chunks(n, cls))
def pack_bits(flags):
    b = bytearray((len(flags) + 7) // 8)
    for i, f in enumerate(flags):
        if f: b[i >> 3] |= 1 << (i & 7)
    return base64.b64encode(zlib.compress(bytes(b), 9)).decode()
def unpack_bits(s, m):
    b = zlib.decompress(base64.b64decode(s)); return [b[i >> 3] >> (i & 7) & 1 for i in range(m)]

class State:
    """proved[cls], cuts[cls]: bytearrays, 1 = finished without cuts / with cuts; tried: (class, piece) -> largest cap
    reached without cuts; files: names of the tasks returned; cycles: {(class, piece): set of cycles}"""
    def __init__(s, n, old=True, folder=None):
        s.n = n; s.proved = {c: bytearray(count(n, c)) for c in CLASSES}; s.cuts = {c: bytearray(count(n, c)) for c in CLASSES}
        s.tried, s.cycles, s.files, s.positions = {}, {}, set(), 0
        s.subs = {}                              # (class, piece) -> {word: positions}, finished without cuts
        q = os.path.join(RES, 'quick_search.tsv')                            # quick searches finished for a whole class or deck
        for w in (l.rstrip('\n').split('\t') for l in (open(q, encoding='utf-8') if old and os.path.exists(q) else [])):
            if w[0] == str(n) and w[2] == 'all':
                for c in (CLASSES if w[1] == 'all' else [{'2': 'S', '3-17': 'M', '18-26': 'B'}[w[1]]]): s.cuts[c] = bytearray(b'\1') * count(n, c)
        for f in sorted(glob.glob(os.path.join(folder or RES, str(n), '*.txt.gz'))): s.read(f, os.path.basename(f)[:-7])
        if old and n == 52:
            for f in glob.glob(os.path.join(ROOT, 'results', 'balanced_hunt_52', 'returned', '*.txt')): s.lines(open(f), 'B', 'learned')
            for f in glob.glob(os.path.join(ROOT, 'results', 'balanced_census_52', 'returned', '*.txt')): s.lines(open(f), 'B', 'none')
            for f in glob.glob(os.path.join(ROOT, 'results', 'mid_hunt_52', 'returned', '*.txt')): s.lines(open(f), 'M', 'learned')
        if old and n == 36:
            for f in glob.glob(os.path.join(ROOT, 'results', 'mid_census_36', 'returned', '*.txt')): s.lines(open(f), 'M', 'learned')
    def read(s, f, name):
        with gzip.open(f, 'rt') as h: s.lines(h, None, None)
        s.files.add(name)
    def lines(s, h, cls, cuts):
        for l in h:
            w = l.split()
            if not w: continue
            if w[0] == '#' and len(w) > 2:
                if w[1] == 'class': cls = w[2]
                elif w[1] == 'cuts': cuts = w[2]
                elif w[1] == 'positions': s.positions += int(w[2])
            elif w[0] == 'D' and len(w) == 7 and w[1] in CLASSES:          # a finished subpiece proves only itself; the whole piece when all words are there
                k = w[1], int(w[2]); d = s.subs.setdefault(k, {}); d[w[3]] = int(w[4])
                if len(d) >= 1 << SUBK and sum(len(x) == SUBK for x in d) == 1 << SUBK: s.proved[k[0]][k[1]] = 1
            elif w[0] == 'C' and len(w) == 5 and w[1] in CLASSES: s.cycles.setdefault((w[1], int(w[2])), set()).add(w[4])
            elif w[0] == 'D' and len(w) >= 6 and w[1].isdigit():
                q = int(w[1])
                if w[-1] == 'T':
                    if cuts == 'none': s.tried[cls, q] = max(int(w[3]), s.tried.get((cls, q), 0))
                else: (s.proved if cuts == 'none' else s.cuts)[cls][q] = 1
            elif w[0] == 'F':
                ps = chunk_pieces(s.n, w[1], int(w[2])); a = (s.proved if cuts == 'none' else s.cuts)[w[1]]
                for q, b in zip(ps, unpack_bits(w[4], len(ps))):
                    if b: a[q] = 1
            elif w[0] == 'C' and len(w) == 3 and w[1].isdigit(): s.cycles.setdefault((cls, int(w[1])), set()).add(w[2])

def subpieces(n):
    """the promising subpieces of a deck, the lightest first: [(positions, class, piece, word, known cycles)]"""
    f = os.path.join(ROOT, 'results', 'cycle_map', 'subpieces.tsv')
    if not os.path.exists(f): return []
    return sorted((float(r[6]), r[1], int(r[2]), r[3], int(r[4])) for r in (l.split() for l in list(open(f))[1:]) if int(r[0]) == n)

def sizes(n):
    """estimated positions without cuts of the priority pieces: (class, piece) -> number (results/cycle_map/sizes/)"""
    f = os.path.join(ROOT, 'results', 'cycle_map', 'sizes', '%d.tsv' % n)
    if not os.path.exists(f): return {}
    return {(r[0], int(r[1])): float(r[5]) for r in (l.split() for l in list(open(f))[1:])}

def priority(n):
    f = os.path.join(HERE, 'priority', '%d.tsv' % n)
    return [(r[1], int(r[2]), r[3], int(r[4])) for r in (l.split() for l in list(open(f))[1:])]
