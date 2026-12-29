"""Progress of the balanced census at 52: reads results/balanced_census_52/returned/*.txt (lines 'D piece m0 positions
cycles seconds' and 'C piece cycle'), checks them, and writes results/balanced_census_52/PROGRESS.md and cycles.txt.
Usage: python contribute/balanced_52/progress.py [--write]"""
import os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chunks import PIECES, NCHUNKS, SIZE, name, pieces
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
RES = os.path.join(ROOT, 'results', 'balanced_census_52')

def load_done():
    done = {}
    for f in sorted(glob.glob(os.path.join(RES, 'returned', '*.txt'))):
        for line in open(f):
            x = line.split()
            if len(x) >= 6 and x[0] == 'D' and x[1].isdigit():
                done[int(x[1])] = (int(x[2]), int(x[4]), float(x[5]))
    return done

def load_cycles():
    cyc = {}
    for f in sorted(glob.glob(os.path.join(RES, 'returned', '*.txt'))):
        for line in open(f):
            x = line.split()
            if len(x) == 3 and x[0] == 'C' and x[1].isdigit():
                cyc.setdefault(x[2], set()).add(int(x[1]))
    return cyc

if __name__ == '__main__':
    done = load_done(); cyc = load_cycles()
    nd = len(done); secs = sum(v[2] for v in done.values())
    chunks_done = sum(1 for k in range(NCHUNKS) if all(p in done for p in range(*[pieces(k)[0], pieces(k)[1] + 1])))
    bad = [c for c, ps in cyc.items() if not all(p in done for p in ps)]
    lines = ['# Balanced census of the full pack at 52 cards: progress', '',
             f'Pieces done: **{nd:,} of {PIECES:,}** ({100.0 * nd / PIECES:.4f} %); complete chunks: {chunks_done:,} of {NCHUNKS:,}.',
             f'CPU time of the pieces done: {secs / 3600:.1f} hours (one thread).', '',
             f'Cycles found: {len(cyc)} (listed in [`cycles.txt`](cycles.txt), with the pieces that found them).', '']
    if bad:
        lines.append(f'Warning: {len(bad)} cycles come from pieces without a done line.')
    print('\n'.join(lines))
    if '--write' in sys.argv:
        open(os.path.join(RES, 'PROGRESS.md'), 'w').write('\n'.join(lines) + '\n')
        with open(os.path.join(RES, 'cycles.txt'), 'w') as o:
            o.write('# cycle (census start)  pieces\n')
            for c in sorted(cyc):
                o.write(c + '  ' + ','.join(map(str, sorted(cyc[c]))) + '\n')
        badge = f'{nd:,}'.replace(',', '%2C')
        rp = os.path.join(ROOT, 'README.md'); s = open(rp).read()
        import re
        s = re.sub(r'balanced%20census%2052-[0-9%C]+%20of%204%2C194%2C880', f'balanced%20census%2052-{badge}%20of%204%2C194%2C880', s)
        open(rp, 'w').write(s)
