# for every size n: one cycle of the full pack from the gap formula, written as a position; smallest W first
import sys,collections
NAME={1:'J',2:'Q',3:'K',4:'A'}
HI=int(sys.argv[1]); best={}
def position(p,s,pairs):   # pairs: (q of court t-1, weight of step t) in order t=1..N ; court order = q's
    N=len(pairs); q=[x for x,_ in pairs]; w=[y for _,y in pairs]   # q[t], w[t]: step t+1 uses r of court t
    h=''
    for t in range(N):          # gap before court t : uses r_{t-1}, w of pair t-1
        a=q[t-1];b=q[t];r=2*(s-a+p)+1;W=w[t-1]
        j=r*W-p-(s-b)-1-b; assert j>=0
        g=2*r*W-(s-a)-(s-b)-2*p-1-b; assert g>=0
        h+='-'*g+NAME[b]
    return h+'-'*q[-1]+'/'+'-'*(s-q[-1])+NAME[p]+'-'*p
# (W,A) reachable for p,s with the smallest weight allowed by j>=0
for s in range(4,HI):
    if 31*s-400>HI: break
    for p in (1,2,3,4):
        cs=[q for q in (1,2,3,4) for _ in range(4-(q==p))]
        S={(0,0):()}
        Wmax=next(W for W in range(15,10**6) if (4*W-29)*s-16*W+p*(4*W-30)+2*W+41>HI and W>15) if s>4 else 120
        Wmax=min(Wmax,120)
        for i,q in enumerate(cs):
            r=2*(s-q+p)+1; Z={}
            rest=len(cs)-i-1
            for (a,b),l in S.items():
                w=1
                while a+w+rest<=Wmax:
                    if r*w>=p+s+1:
                        k=(a+w,b+q*w)
                        if k not in Z: Z[k]=l+(w,)
                    w*=2
            S=Z
        for (W,A),l in S.items():
            n=(4*W-29)*s-4*A+p*(4*W-30)+2*W+41
            if n<=HI and n not in best: best[n]=position(p,s,list(zip(cs,l))); assert len(best[n])-1==n,(n,len(best[n])-1)
for n in sorted(best): print(n,best[n])
miss=[n for n in range(16,HI+1) if n not in best]
print('not covered up to',HI,':',len(miss),miss,file=sys.stderr)
