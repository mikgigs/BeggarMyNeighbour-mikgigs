"""Piece graph of crossing sequences on skeletons ('*' = free court, never pays out: debt 99)."""
import collections,random,sys
PEN={'J':1,'Q':2,'K':3,'A':4,'*':99}
def step(s):   # s=(hand0,hand1,p,pile,to) ; to=0: no battle
    H=[s[0],s[1]];p,pile,to=s[2:]
    if not H[p]: return None
    c=H[p][0];H[p]=H[p][1:];pile+=c
    if c=='-':
        if not to: p^=1
        else:
            to-=1
            if to==0:
                w=p^1;H[w]+=pile;pile='';p=w
    else: to=PEN[c];p^=1
    return (H[0],H[1],p,pile,to)
def cyc(s,lim=200000):  # Brent: returns a state on the cycle and card period, or None
    pw=lam=1;t=s;h=step(s)
    if h is None:return None
    n=0
    while t!=h:
        if pw==lam:t=h;pw*=2;lam=0
        h=step(h);lam+=1;n+=1
        if h is None or n>lim:return None
    return h,lam
def nodes(s0,L,h):   # periodic boundaries of tape hand h: list i -> (seq tuple), next, piece info
    ev=[];s=s0
    for _ in range(L):
        if s[2]==h: ev.append((s[h^1],s[3],s[4],len(s[h]),s[h][0]))
        s=step(s)
    R=len(ev);f=[(i+ev[i][3])%R for i in range(R)]
    seen=[0]*R;per={}
    for i in range(R):
        j=i
        while not seen[j]:seen[j]=i+1;j=f[j]
        if seen[j]==i+1 and j not in per:
            o=[j];k=f[j]
            while k!=j:o.append(k);k=f[k]
            sq=[ev[k][:3] for k in o];n=len(o)
            d=next(d for d in range(1,n+1) if n%d==0 and all(sq[t]==sq[(t+d)%n] for t in range(n)))
            for t,k in enumerate(o):per[k]=tuple(sq[(t+u)%n] for u in range(d))
    return ev,f,per
def build(sks):
    E=collections.defaultdict(dict)  # sigma -> {(word,sigma2): set(source)}
    for si,k in enumerate(sks):
        a,b=k.split('/');r=cyc((a,b,0,'',0))
        assert r,k
        for h in (0,1):
            ev,f,per=nodes(r[0],r[1],h);R=len(ev);P=sorted(per)
            for x,i in enumerate(P):
                j=P[(x+1)%len(P)];n=(j-i)%R or R
                E[per[i]].setdefault((''.join(ev[(i+t)%R][4] for t in range(n)),per[j]),set()).add(si)
    return E
shift=lambda s:s[1:]+s[:1]
def start(sig,word): return (word,sig[0][0],0,sig[0][1],sig[0][2])
