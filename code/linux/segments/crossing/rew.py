"""complete backward search from every state of a cycle; reports states, equal deals, smallest and most balanced hand"""
import sys,time
from multiprocessing import Pool
V=dict(J=1,Q=2,K=3,A=4)
def fwd(a,b,t):
    h=[a,b];i=[0,0];tab='';owe=0;last=None
    while True:
        if i[t]>=len(h[t]):return None
        c=h[t][i[t]];i[t]+=1;tab+=c
        if c!='-':last=t;owe=V[c];t^=1
        elif last is None:t^=1
        else:
            owe-=1
            if not owe:break
    r=[h[0][i[0]:],h[1][i[1]:]];r[last]+=tab;return r[0],r[1],last
def preds(s):
    a,b,w=s;h=(a,b);H=h[w];out=[]
    for k in range(2,len(H)+1):
        pile=H[-k:];r=[a,b];r[w]=H[:-k]
        # the trick must end on the last card: last court has rank = number of blanks behind it
        j=len(pile.rstrip('-'))
        if j==0:continue
        if V[pile[j-1]]!=k-j:
            if k-j>=4 and j==0:break
            continue
        for L in (0,1):
            t=L;own=['',''];last=None;owe=0;ok=True
            for x,c in enumerate(pile):
                own[t]+=c
                if c!='-':last=t;owe=V[c];t^=1
                elif last is None:t^=1
                else:
                    owe-=1
                    if not owe:
                        ok=x==k-1;break
            if ok and owe==0 and last==w:out.append((own[0]+r[0],own[1]+r[1],L))
    return out
def job(k):
    a,b=k.split('/');s=(a,b,0);cyc=[s];x=fwd(*s)
    while x!=s:cyc.append(x);x=fwd(*x)
    seen=set(cyc);st=list(cyc);eq=set();t0=time.time();best=min(abs(len(q[0])-len(q[1])) for q in cyc);full=True
    while st:
        q=st.pop()
        if len(q[0])==len(q[1]):eq.add(q)
        best=min(best,abs(len(q[0])-len(q[1])))
        for p in preds(q):
            if p not in seen:seen.add(p);st.append(p)
        if len(seen)>400000 or time.time()-t0>40:full=False;break
    return k,len(cyc),min(min(len(q[0]),len(q[1])) for q in cyc),len(seen),full,sorted(eq),best
if __name__=='__main__':
    L=[l.split()[0] for f in sys.argv[1:] for l in open(f)]
    with Pool(2) as p:
        for k,n,m,s,f,e,b in p.imap(job,L):print(len(k)-1,'tricks',n,'smallest hand',m,'states',s,'complete' if f else 'CUT','equal deals',len(e),'closest split',b,k,e[0] if e else '')
