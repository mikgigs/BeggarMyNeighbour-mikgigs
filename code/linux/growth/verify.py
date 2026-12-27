import sys, gzip, glob
sys.path.insert(0, './code/gpu_bmn')
import process_skeleton as ps
key = lambda st: min(((a, b) if p == 0 else (b, a)) for a, b, p in st)
for N in map(int, sys.argv[1:]):
    new = [l.split() for l in open(f'ins{N - 2}.txt') if ' NEW ' in l]
    bank = set()
    for f in sorted(glob.glob('./results/cycle_bank/bank_0*.txt.gz')):
        for l in gzip.open(f, 'rt'):
            x = l.split()
            if x[2] == str(N) and x[1] == 'AAAAJJJJKKKKQQQQ': bank.add(tuple(x[0].split('/')))
    ok = 0; inb = 0; keys = set()
    for pos, _, per, parent in new:
        a, b = pos.split('/'); st = ps.loop_of((a, b, 0))
        if st and (a, b, 0) in st:
            ok += 1; k = key(st); keys.add(k); inb += k in bank
    print(f'{N} cards: {len(new)} NEW lines; real cycles {ok}; distinct {len(keys)}; already in bank by key {inb}; tricks {sorted(len(ps.loop_of((k[0],k[1],0))) for k in keys)}')
    with open(f'new_full{N}.txt', 'w') as f:
        for k in sorted(keys): f.write(f'{k[0]}/{k[1]} AAAAJJJJKKKKQQQQ {N} {len(ps.loop_of((k[0],k[1],0)))}\n')
