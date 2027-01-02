import sys,pickle,collections
from multiprocessing import Pool
from cover import series
import numpy as np
def one(l):
    n,T,k=l.split()
    try: z=series(k,int(T))
    except Exception as e: return None
    return (int(n),int(T),k)+z if z else None
if __name__=='__main__':
    X=sys.argv[1];C={}
    with Pool(4) as p: R=p.map(one,open('sh_'+X).read().splitlines(),chunksize=20)
    for z in R:
        if z:
            n,T,k,D,v=z;r=(n%D,D)
            if r not in C or C[r][0]>n: C[r]=(n,T,k,v)
    pickle.dump(C,open('C_'+X,'wb')); hi=1000000;c=np.zeros(hi+1,bool)
    for (r,D),q in C.items(): c[q[0]::D]=True
    u=np.flatnonzero(~c[5:])+5
    print(X,'cycles',len(R),'no series',sum(z is None for z in R),'series',len(C),'| not covered up to 200:',u[u<=200].tolist(),'| to 3000:',int((u<=3000).sum()),'| to 10^5:',int((u<=100000).sum()),'| to 10^6:',len(u),flush=True)
