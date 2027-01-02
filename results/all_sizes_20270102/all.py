# full pack, gap formula: n = D*s - 4A + p(4W-30) + 2W + 41, D=4W-29, W=sum w, A=sum q*w, w powers of two
import sys,functools,itertools
PW=[1<<k for k in range(0,12)]
@functools.lru_cache(None)
def sums(m,W):  # can m powers of two sum to W
    if m==0: return W==0
    return any(w<=W and sums(m-1,W-w) for w in PW)
def As(p,W):  # set of A for the 15 other courts
    cnt={q:4-(q==p) for q in (1,2,3,4)}; S={(0,0)}
    for q in cnt:
        V=[x for x in range(cnt[q],W+1) if sums(cnt[q],x)]
        S={(a+x,b+q*x) for a,b in S for x in V if a+x<=W}
    return {b for a,b in S if a==W}
def smin(q,p,w,s): return (2*(s-q+p)+1)*w>=p+s+1
def size(p,W,A,s): return (4*W-29)*s-4*A+p*(4*W-30)+2*W+41
if __name__=='__main__':
    for W in range(15,60):
        D=4*W-29; R=set(); lo={}
        for p in (1,2,3,4):
            for A in As(p,W):
                x=size(p,W,A,8); R.add(x%D); lo[x%D]=min(lo.get(x%D,10**9),x)
        print(W,D,len(R),'ALL' if len(R)==D else '', 'from',max(lo.values()) if len(R)==D else '',flush=True)
        if len(R)==D and W>40: break
