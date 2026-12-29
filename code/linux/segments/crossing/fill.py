import sys
from collections import Counter
def fills(k):
    pos=[i for i,c in enumerate(k) if c=='*'];need=Counter({r:4-k.count(r) for r in 'JQKA'});s=list(k)
    def go(x):
        if x==len(pos): yield ''.join(s);return
        for r in 'JQKA':
            if need[r]>0:
                need[r]-=1;s[pos[x]]=r;yield from go(x+1);need[r]+=1
        s[pos[x]]='*'
    return go(0)
for k in sys.stdin:
    k=k.strip()
    if k:
        for f in fills(k):print(f)
