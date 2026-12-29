"""Print the next free chunks of the balanced census at 52, and the command to run each.
Usage: python contribute/balanced_52/next.py [HOW_MANY]
Free = not in claims.tsv as claimed (or claimed more than 14 days ago with no result) and not returned."""
import os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunks import NCHUNKS, name, pieces
from progress import load_done
HERE = os.path.dirname(os.path.abspath(__file__))
how_many = int(sys.argv[1]) if len(sys.argv) > 1 else 5
today = datetime.date.today()
taken = set()
for line in open(os.path.join(HERE, 'claims.tsv')):
    f = line.rstrip('\n').split('\t')
    if f[0] == 'chunk' or len(f) < 6:
        continue
    if f[5] == 'done':
        taken.add(f[0]); continue
    age = (today - datetime.date.fromisoformat(f[4])).days
    if age <= 14:
        taken.add(f[0])
done = load_done()
shown = 0
for k in range(NCHUNKS):
    c = name(k)
    a, b = pieces(k)
    if c in taken or all(p in done for p in range(a, b + 1)):
        continue
    print(f'{c}  pieces {a}..{b}')
    print(f'  env M0MIN=18 SPLITK=14 NOWEIGHT=1 UFIRST={a} ULAST={b} ./lcbal 52 > {c}.txt')
    shown += 1
    if shown == how_many:
        break
