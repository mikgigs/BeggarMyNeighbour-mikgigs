import sys,pickle,glob
from multiprocessing import Pool
from cov2 import one
if __name__=='__main__':
    X=sys.argv[1]; C=pickle.load(open('C_'+X,'rb')); L=sorted({l for f in glob.glob('n_%s_???'%X) for l in open(f)}); k0=len(C)
    with Pool(4) as p: R=p.map(one,L,chunksize=50)
    for z in R:
        if z:
            n,T,k,D,v=z;r=(n%D,D)
            if r not in C or C[r][0]>n: C[r]=(n,T,k,v)
    pickle.dump(C,open('C_'+X,'wb')); print(X,'cycles',len(L),'series before',k0,'now',len(C))
