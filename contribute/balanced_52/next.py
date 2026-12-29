"""Print the next free chunks of the balanced census at 52, and the command to run each.
Usage: python contribute/balanced_52/next.py [HOW_MANY] [--hunt | --mid | --mid36]
Free = not in claims.tsv as claimed (or claimed more than 14 days ago with no result) and not returned."""
import os, sys, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunks import NCHUNKS, name, pieces, command, claims_file
from progress import load_done
HERE = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if a not in ('--hunt', '--mid', '--mid36')]
how_many = int(args[0]) if args else 5
today = datetime.date.today()
taken = set()
for line in open(claims_file(HERE)):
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
    ps = pieces(k)
    if c in taken or all(p in done for p in ps):
        continue
    print(f'{c}  ({len(ps)} pieces: {k}, {k + NCHUNKS}, {k + 2 * NCHUNKS}, ...)')
    print('  ' + command(k))
    shown += 1
    if shown == how_many:
        break
