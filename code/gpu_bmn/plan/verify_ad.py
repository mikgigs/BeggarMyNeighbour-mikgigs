"""Independent check of A-D: plain rules, no project code. Every deal must repeat a position; the four cycles must share no position."""
PEN={'J':1,'Q':2,'K':3,'A':4}
def run(x,y):
    a,b=list(x),list(y);H=[a,b];p=0;seen={};states=[];t=0
    while a and b:
        k=(''.join(a),''.join(b),p)
        if k in seen: return seen[k],states[seen[k]:]
        seen[k]=t;states.append(k);t+=1
        pile=[];q=p;pay=0;court=False
        while True:
            if not H[q]: return None,None
            c=H[q].pop(0);pile.append(c)
            if c in PEN: court=True;pay=PEN[c];q^=1
            elif court:
                pay-=1
                if pay==0: break
            else: q^=1
        p=q^1;H[p].extend(pile)
    return None,None
cycles={}
for n in "ABCD":
    ds=[l.strip() for l in open(f"arxiv_draft/deals_cycle_{n}.txt") if l.strip()]
    bad=0;shapes=set();tails=[];cyc=set();lens=set()
    for d in ds:
        x,y=d.split('/')
        assert len(x)==len(y)==26 and all((x+y).count(r)==4 for r in "JQKA")
        tail,st=run(x,y)
        if st is None: bad+=1;continue
        tails.append(tail);lens.add(len(st));cyc|=set(st)
    # a hand swap with the mover swapped is the same game seen from the other side
    cycles[n]=cyc|{(b,a,1-p) for a,b,p in cyc}
    print(n,"deals",len(ds),"distinct",len(set(ds)),"not infinite",bad,"cycle tricks",lens,"tricks before the cycle",min(tails),"to",max(tails))
ns="ABCD"
for i in range(4):
    for j in range(i+1,4):
        print(ns[i],ns[j],"shared positions",len(cycles[ns[i]]&cycles[ns[j]]))
