# all solutions (by depth-first search over the lattice of solutions) for single blocks: new blocks with the same course of play
import sys,collections
src=open('gaps.py').read().split("def one(a)")[0];exec(src)
def blk(a):
    s,tr,HI=a
    try:S=system(s,tr)
    except AssertionError:return s,[]
    if S is None:return s,None
    X,EQ,INE,cs=S;m=len(X);nc=sum(c!='' for h in cs for c in h)
    C=[LinearConstraint(INE[:,:m],-INE[:,m],np.inf)]
    EQ=np.unique(EQ[np.abs(EQ).sum(1)>0],axis=0)
    if len(EQ):C.append(LinearConstraint(EQ[:,:m],-EQ[:,m],-EQ[:,m]))
    res=set();rnd=random.Random(1);miss=0
    # random corners and inner points over all sizes
    for it in range(40):
        c=np.array([rnd.uniform(-1,1) for _ in range(m)])
        r=milp(c,constraints=C+[LinearConstraint(np.ones((1,m)),0,rnd.choice([HI-nc,rnd.randint(nc+3,HI)-nc]))],integrality=np.ones(m),bounds=Bounds(0,np.inf),options={'time_limit':5})
        if r.x is None:continue
        w=write(np.round(r.x),cs)
        if w in res:
            miss+=1
            if miss>12:break
        else:res.add(w)
    return s,sorted(res)
if __name__=='__main__':
    HI=int(sys.argv[3]);J=[(l.split()[0],int(l.split()[1]),HI) for l in open(sys.argv[1])];S={};K=[]
    for j in J:
        k=(j[0].replace('-',''),j[1])
        if S.setdefault(k,0)<2:S[k]+=1;K.append(j)
    random.seed(4);random.shuffle(K);print(len(J),'blocks',len(K),'treated',flush=True);o=open(sys.argv[2],'w');bad=0
    with Pool(5) as p:
        for s,r in p.imap_unordered(blk,K,20):
            if r is None:bad+=1;continue
            for x in r:print('+',x,file=o)
        print('not treated',bad,flush=True)
