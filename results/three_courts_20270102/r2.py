# close the open sizes one after the other: rounds.py XYZ seconds maxtricks threads
import sys,pickle,subprocess,time,numpy as np
from concurrent.futures import ThreadPoolExecutor
from cov2 import one
X,SEC,T,TH=sys.argv[1],float(sys.argv[2]),sys.argv[3],int(sys.argv[4]); C=pickle.load(open('C_'+X,'rb')); hi=1000000; NM=int(sys.argv[5]); t0=time.time(); none=set()
c=np.zeros(hi+1,bool)
for (r,D),q in C.items(): c[q[0]::D]=True
def go(n): return n,subprocess.run(['./short',X,str(n),str(n),T],capture_output=True,text=True).stdout.splitlines()
rnd=0
while time.time()-t0<SEC:
    u=[int(n) for n in np.flatnonzero(~c) if 44<n<=NM and n not in none][:TH*3]
    if not u: break
    with ThreadPoolExecutor(TH) as ex: R=list(ex.map(go,u))
    for n,L in R:
        ok=False
        for l in L:
            z=one(l)
            if z:
                m,t,k,D,v=z;r=(m%D,D); ok=True
                if r not in C or C[r][0]>m: C[r]=(m,t,k,v); c[m::D]=True
        if not ok: none.add(n)
    rnd+=1
pickle.dump(C,open('C_'+X,'wb')); u=np.flatnonzero(~c[5:])+5
print(X,'rounds',rnd,'series',len(C),'| open to 200:',u[u<=200].tolist(),'| to 3000:',u[(u>200)&(u<=3000)].tolist()[:40],'| to 10^5:',int((u<=100000).sum()),'| to 10^6:',len(u),'| tried, no short cycle with a series:',sorted(none)[:30],'| last n',max([x for x in none]+[0]),flush=True)
