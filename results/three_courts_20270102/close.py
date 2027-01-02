# is there a modulus M at which the series cover every remainder? greedy choice of the steps
import pickle,sys,collections,time,numpy as np
from math import gcd,log
C=pickle.load(open('C_'+sys.argv[1],'rb')); B=collections.defaultdict(list)
for r,D in C: B[D].append(r)
Ds=sorted(d for d in B if d<10**6); tab={}
for D in Ds:
    t=np.zeros(D,bool); t[B[D]]=True; tab[D]=t
M=1;U=np.array([0],dtype=np.int64);t0=time.time();LIM=int(sys.argv[2]);TL=float(sys.argv[3])
def filt(M,U):
    for D in Ds:
        if M%D==0 and len(U): U=U[~tab[D][U%D]]
    return U
while len(U) and time.time()-t0<TL:
    best=None; S=U if len(U)<4000 else U[np.random.default_rng(1).integers(0,len(U),4000)]
    for g in range(3,400,2):
        M2=M*g
        if len(U)*g>LIM or M2>4*10**18: break
        use=[D for D in Ds if M2%D==0 and M%D]
        if not use: continue
        W=(S[:,None]+M*np.arange(g)[None,:]).ravel()
        for D in use: W=W[~tab[D][W%D]]
        left=len(W)/len(S); sc=log(left/g+1e-12)/log(g)   # power by which the share falls
        if left==0: best=(-99,g,left);break
        if best is None or sc<best[0]: best=(sc,g,left)
    if not best: break
    g=best[1]; U=(U[:,None]+M*np.arange(g)[None,:]).ravel(); M*=g; U=filt(M,U)
    print('M=%d (x%d) open remainders %d, share %.2e, power %.2f'%(M,g,len(U),len(U)/M,best[0]),flush=True)
print('COVERED' if not len(U) else 'not covered','M=',M)
