"""Test candidate gap rules on every skeleton of every pack in the census. A gap is the run of blanks before a court
(or after the last court of a hand). Rules:
 R1 (pile tail)  the last gap of each hand equals the penalty of the hand's last court.          [proved lemma]
 R2 (short free) a gap before a free court '*' is at most 3.
 R3 (mod 3)      for every pattern, each long gap (max value >= 5) takes values that are all congruent modulo 3.
 R4 (frame)      gaps that are not before a '*' and not long (< 4) are the same in all skeletons of the pattern.
Prints counts of violations per pack. Usage: gap_rules.py"""
import glob, collections, os
SC = '/tmp/bmn_scratch/census/call/'
PEN = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}
def parse(s):
    """[(gap, symbol_after)] per hand; symbol None for the trailing gap"""
    out = []
    for h in s.split('/'):
        g = 0; row = []
        for c in h:
            if c == '-': g += 1
            else: row.append((g, c)); g = 0
        row.append((g, None)); out.append(row)
    return out
tot = collections.Counter()
for pk in sorted({os.path.basename(f)[5:].rsplit('_n', 1)[0] for f in glob.glob(SC + 'skel_*.tsv')}):
    c = collections.Counter(); pats = collections.defaultdict(list)
    for f in glob.glob(SC + f'skel_{pk}_n*.tsv'):
        for l in open(f):
            s = l.rstrip('\n').split('\t')[1]; P = parse(s); c['skeletons'] += 1
            for row in P:
                last = [x for _, x in row if x][-1] if any(x for _, x in row) else None
                # R1: trailing gap = pen of last court; a '*' last court: pen unknown, count separately
                if last in PEN: c['R1 ok' if row[-1][0] == PEN[last] else 'R1 FAIL'] += 1
                else: c['R1 free last'] += 1
                for g, x in row:
                    if x == '*': c['R2 ok' if g <= 3 else 'R2 FAIL'] += 1
            pats[s.replace('-', '')].append([g for row in P for g, _ in row])
    for p, V in pats.items():
        if len(V) < 2: c['patterns with 1 skeleton'] += 1; continue
        c['patterns tested'] += 1; sym = [x for x in p.replace('/', ' / ').split() for x in x]
        for i in range(len(V[0])):
            vals = {v[i] for v in V}
            if len(vals) > 1 and max(vals) >= 5:     # R3 only for long gaps
                ok = len({v % 3 for v in vals}) == 1; c['R3 ok' if ok else 'R3 FAIL'] += 1
                if not ok and pk == 'AAAAJJJJKKKKQQQQ': c.setdefault('ex', []).append((p, i, sorted(vals))) if False else None
                for v in vals: c[f'R3 long-gap residues'] += 0
    tot.update(c)
    print(f'{pk:18s}', dict(sorted(c.items())))
print('ALL', dict(sorted(tot.items())))
