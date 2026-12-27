"""Independent check with plain rules: shape of each deal, and that a position repeats. Usage: verify_plain.py SIZE FILE"""
import sys, collections
PEN={'J':1,'Q':2,'K':3,'A':4}
def run(x,y):
    a,b=list(x),list(y);H=[a,b];p=0;seen={};t=0
    while a and b:
        k=(''.join(a),''.join(b),p)
        if k in seen: return t-seen[k],seen[k]
        seen[k]=t;t+=1
        pile=[];q=p;pay=0;court=False
        while True:
            if not H[q]: return None
            c=H[q].pop(0);pile.append(c)
            if c in PEN: court=True;pay=PEN[c];q^=1
            elif court:
                pay-=1
                if pay==0: break
            else: q^=1
        p=q^1;H[p].extend(pile)
    return None
n=int(sys.argv[1]);ds=[l.strip() for l in open(sys.argv[2]) if l.strip() and l[0]!='#']
bad=0;c=collections.Counter();tails=[]
for d in ds:
    x,y=d.split('/')
    assert len(x)==len(y)==n//2 and all((x+y).count(r)==4 for r in "JQKA"),d
    r=run(x,y)
    if r is None: bad+=1
    else: c[r[0]]+=1;tails.append(r[1])
print(f"deals {len(ds)}, distinct {len(set(ds))}, NOT infinite {bad}, cycle lengths {sorted(c.items())}, tricks before entering {min(tails)} to {max(tails)}")
