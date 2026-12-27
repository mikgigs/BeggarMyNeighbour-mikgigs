"""Full pack: is the cycle filter sound (all cycle states pass) and how strong (pass rate of random positions)?"""
import sys, gzip, glob, random
sys.path.insert(0, './code/gpu_bmn')
import process_skeleton as ps
PEN = {'J': 1, 'Q': 2, 'K': 3, 'A': 4}
def hand_ok(h):
    i = len(h) - 1
    while i >= 0 and h[i] == '-': i -= 1
    return i >= 0 and len(h) - 1 - i == PEN[h[i]]
ok = lambda a, b: hand_ok(a) and hand_ok(b)
P = 'AAAAJJJJKKKKQQQQ'; random.seed(1)
for N in (34, 36, 52):
    keys = [l.split()[0] for f in sorted(glob.glob('./results/cycle_bank/bank_0*.txt.gz'))
            for l in gzip.open(f, 'rt') if l.split()[1] == P and l.split()[2] == str(N)]
    random.shuffle(keys); ns = npass = 0
    for k in keys[:3000]:
        a, b = k.split('/')
        for x, y, m in ps.loop_of((a, b, 0)): ns += 1; npass += ok(x, y)
    deck = list(P + '-' * (N - 16)); r = 0; T = 200000
    for _ in range(T):
        random.shuffle(deck); c = random.randint(1, N - 1); r += ok(''.join(deck[:c]), ''.join(deck[c:]))
    print(f'full pack {N} cards: cycle states pass {npass}/{ns}; random positions pass {r}/{T} = 1 in {T / max(r, 1):.0f}', flush=True)
