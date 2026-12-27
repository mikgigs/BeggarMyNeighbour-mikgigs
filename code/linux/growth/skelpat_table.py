"""Full-pack table of paper 2 (tab:full) from skelpat.c output.
Usage: skelpat_table.py census.out.gz bank.out.gz > table.tsv
Per even size: census cycles; skeletons and patterns in the census, all known (census + bank), reached (with a cycle
the bank marks 'yes'); census cycles not in the bank (check)."""
import sys, gzip, collections
cen_keys = collections.defaultdict(set); S = collections.defaultdict(lambda: collections.defaultdict(set))
for l in gzip.open(sys.argv[1], 'rt'):
    n, key, T, reach, sk, pat = l.split(); n = int(n)
    cen_keys[n].add(key); S[n]['cs'].add(sk); S[n]['cp'].add(pat); S[n]['as'].add(sk); S[n]['ap'].add(pat)
inbank = collections.Counter()
for l in gzip.open(sys.argv[2], 'rt'):
    n, key, T, reach, sk, pat = l.split(); n = int(n)
    S[n]['as'].add(sk); S[n]['ap'].add(pat)
    if key in cen_keys[n]: inbank[n] += 1
    if reach == 'yes': S[n]['rs'].add(sk); S[n]['rp'].add(pat)
print('n\tcycles_census\tnot_in_bank\tskel_census\tskel_all\tskel_reached\tpat_census\tpat_all\tpat_reached')
tot = collections.defaultdict(set)
for n in sorted(S):
    c = len(cen_keys[n])
    print(n, c, c - inbank[n], *(len(S[n][k]) for k in ('cs', 'as', 'rs', 'cp', 'ap', 'rp')), sep='\t')
    for k in ('cs', 'as', 'rs', 'cp', 'ap', 'rp'): tot[k] |= S[n][k]
print('all', sum(len(v) for v in cen_keys.values()), '', *(len(tot[k]) for k in ('cs', 'as', 'rs', 'cp', 'ap', 'rp')), sep='\t')
