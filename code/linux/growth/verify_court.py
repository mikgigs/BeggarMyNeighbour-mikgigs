import sys, gzip, glob, collections
from multiprocessing import Pool
sys.path.insert(0, './code/gpu_bmn')
import process_skeleton as ps
key = lambda st: min(((a, b) if p == 0 else (b, a)) for a, b, p in st)
def check(pos):
    a, b = pos.split('/'); st = ps.loop_of((a, b, 0))
    if not st or (a, b, 0) not in st: return None
    k = key(st); deals, complete = ps.rewind(st, 26, 120)
    return k, len(st), ('deal' if deals else ('no' if complete else 'open')), sorted(deals)[:1]
if __name__ == '__main__':
    bank = set()
    for f in sorted(glob.glob('./results/cycle_bank/bank_0*.txt.gz')):
        for l in gzip.open(f, 'rt'):
            x = l.split()
            if x[2] == '52' and x[1] == 'AAAAJJJJKKKKQQQQ': bank.add(tuple(x[0].split('/')))
    pos = [l.split()[0] for fn in ('cm_52.txt', 'cs_52.txt') for l in open(fn) if ' NEW ' in l]
    res = {}
    with Pool(26) as p:
        for r in p.imap_unordered(check, pos, chunksize=8):
            if r: res[r[0]] = r[1:]
    inb = sum(k in bank for k in res)
    print('NEW lines', len(pos), 'real distinct cycles', len(res), 'already in bank', inb)
    print('reach', collections.Counter(v[1] for v in res.values()))
    print('tricks', sorted(collections.Counter(v[0] for v in res.values()).items())[:30])
    with open('new_court52.txt', 'w') as f:
        for k, (t, r, d) in sorted(res.items()):
            if k not in bank: f.write(f'{k[0]}/{k[1]} AAAAJJJJKKKKQQQQ 52 {t} {r} {d[0] if d else "-"}\n')
    for k, (t, r, d) in res.items():
        if r == 'deal': print('DEAL', f'{k[0]}/{k[1]}', t, d)
