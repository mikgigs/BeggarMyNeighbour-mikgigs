import sys
from collections import Counter
from cyc import load, analyse
def rot_shift(pos, sigma):
    # pos sorted positions of a class; sigma[i] = where the card now at i came from
    m=len(pos); idx={p:j for j,p in enumerate(pos)}
    sh=set((j - idx[sigma[p]]) % m for j,p in enumerate(pos))
    return sh.pop() if len(sh)==1 else None
res=Counter(); allrot=Counter(); ex=[]
for r in load(sys.argv[1]):
    a=analyse(r); s=a['layout']; sig=a['sigma']; fam=r['label'].split('_')[0]
    ok=True
    for X in set(s):
        pos=[i for i,c in enumerate(s) if c==X]
        if rot_shift(pos,sig) is None: ok=False
        res[(fam, X, rot_shift(pos,sig) is not None)]+=1
    allrot[(fam, ok, rot_shift(list(range(len(s))),sig) is not None)]+=1
for k in sorted(res): print(k,res[k])
print()
for k in sorted(allrot): print(k,allrot[k])
