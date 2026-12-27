import sys
from collections import Counter, defaultdict
from cyc import load, analyse
def minper(w, swap):
    T=len(w)
    for d in range(1,T+1):
        if T % d: continue
        if swap:
            ok = all((w[i][0]^1, w[i][1]^1, w[i][2], w[i][3]) == w[(i+d)%T] for i in range(T))
        else:
            ok = all(w[i] == w[(i+d)%T] for i in range(T))
        if ok: return d
    return None
tab=defaultdict(Counter); fam52=Counter()
for r in load(sys.argv[1]):
    a=analyse(r); w=a['tricks']; T=a['T']
    p=minper(w,False); q=minper(w,True)
    c=r['label'].split('_')[0]
    tab[c][(T//p, (T//q) if q else 0)]+=1
    if r['label']=='full:4_JQKA_52': fam52[(T, a['L'], p, q)]+=1
for c in sorted(tab): print(c, 'repeats(plain, with swap): count ->', sorted(tab[c].items()))
print()
print('52-card full pack: (T, L, word period, swap period) -> cycles')
for k,v in sorted(fam52.items()): print('  ',k,v)
