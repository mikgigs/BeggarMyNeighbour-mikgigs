# independent check: run lengths a+b*t as pairs; every comparison must have one sign for ALL t>=0
import sys
PEN={'J':1,'Q':2,'K':3,'A':4}
class Undecided(Exception): pass
def nonneg(x):           # a+bt >= 0 for all t>=0 -> True, < 0 for all -> False
    a,b=x
    if a>=0 and b>=0: return True
    if a<0 and b<=0: return False
    raise Undecided(x)
sub=lambda x,y:(x[0]-y[0],x[1]-y[1]);add=lambda x,y:(x[0]+y[0],x[1]+y[1])
def parse(h,inc):
    out=[];n=0
    for c in h:
        if c=='-': n+=1
        else: out+=[(n,next(inc)),c];n=0
    return out+[(n,next(inc))]
def norm(h):             # merge neighbouring runs
    o=[]
    for x in h:
        if o and not isinstance(x,str) and not isinstance(o[-1],str): o[-1]=add(o[-1],x)
        else: o.append(x)
    return o
def trick(H,l):
    pile=[(0,0)];q=l;u,v=H[l][0],H[1-l][0]
    if nonneg(sub(v,u)): first,cnt,rest=l,(2*u[0],2*u[1]),sub(v,u)           # leader reaches the court first
    else: first,cnt,rest=1-l,(2*v[0]+1,2*v[1]),sub(sub(u,v),(1,0)); assert nonneg(rest)
    pile.append(cnt);assert len(H[first])>1,'no court left'
    own=first;court=H[first][1];pile.append(court);H[first]=H[first][2:];H[1-first]=[rest]+H[1-first][1:]
    while True:
        p=1-own;r=H[p][0];need=PEN[court]
        if nonneg(sub(r,(need,0))): pile.append((need,0));H[p]=[sub(r,(need,0))]+H[p][1:];break
        assert r[1]==0 and r[0]<need
        pile.append(r);assert len(H[p])>1,'hand empty';court=H[p][1];pile.append(court);H[p]=H[p][2:];own=p
    H[own]=norm(H[own]+pile);return own
ok=bad=0;S=[]
for l in open(sys.argv[1]):
    f=l.rstrip('\n').split('\t')
    if not f[0].isdigit(): continue
    n0,D,T=int(f[0]),int(f[1]),int(f[2]);inc=[int(x) for x in f[4].split(',')];a,b=f[3].split('/')
    try:
        assert min(inc)>=0 and sum(inc)==D and len(a)+len(b)==n0 and sorted((a+b).replace('-',''))==sorted(sys.argv[2])
        it=iter(inc);H=[parse(a,it),parse(b,it)];H=[norm(h) for h in H];A=[list(h) for h in H];w=0
        for _ in range(T): w=trick(H,w)
        assert (w==0 and H==A) or (w==1 and H==A[::-1]),'no return'
        ok+=1;S.append((n0,D))
    except (AssertionError,Undecided) as e: bad+=1;print('BAD',f[:3],repr(e)) if bad<5 else None
print(sys.argv[2],'series ok',ok,'bad',bad)
open(sys.argv[3],'w').writelines('%d %d\n'%x for x in S)
N=2000000;c=bytearray(N+1)
for n,D in S:
    c[n::D]=b'\1'*len(range(n,N+1,D))
gap=[n for n in range(43,N+1) if not c[n]];print('not covered from 43:',gap[:8],'share covered to 2e6: %.5f'%(1-len(gap)/(N-42)),'open to 1e6:',sum(g<=10**6 for g in gap),'below 43 not covered',[n for n in range(5,43) if not c[n]])
