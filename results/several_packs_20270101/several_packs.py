"""several_packs.py M1 M2 SECONDS : equal deals on a cycle for M1 to M2-1 standard packs shuffled together.
Tape = blocks with T(B)=B and a blank; other hand = J- and the cards it plays in one pass (README). Integer program over the blocks."""
import gzip,os,sys,numpy as np
from multiprocessing import Pool
from scipy.optimize import milp,LinearConstraint,Bounds
V={'J':1,'Q':2,'K':3,'A':4}
def step(a,b):
    # a leads; returns (winner hand, other) i.e. next leader first
    h=[a,b];i=[0,0];t=0;pile=[];owe=0;last=None
    while 1:
        if i[t]==len(h[t]):return None
        c=h[t][i[t]];i[t]+=1;pile.append(c);v=V.get(c)
        if v:last=t;owe=v;t^=1
        elif last is None:t^=1
        else:
            owe-=1
            if owe==0:break
    return h[last][i[last]:]+''.join(pile),h[1-last][i[1-last]:]
def trick(h,rd):
    i=[0,0];t=0;pile=[];owe=0;last=None
    while 1:
        if i[t]==len(h[t]):return None
        c=h[t][i[t]];i[t]+=1;pile.append(c);rd[t]+=c;v=V.get(c)
        if v:last=t;owe=v;t^=1
        elif last is None:t^=1
        else:
            owe-=1
            if owe==0:break
    return [h[0][i[0]:]+(''.join(pile) if last==0 else ''),h[1][i[1]:]+(''.join(pile) if last==1 else '')],last
def one_pass(B):
    "play of the single-block ring B- / J- : image and the cards the short hand plays during one pass"
    h=[B+'-','J-'];rd=['',''];l=0;n=0
    while len(rd[0])<len(B):
        if l: r=trick(h[::-1],x:=['','']);
        else: r=trick(h,x:=['',''])
        if r is None:return None
        q,w=r
        if l:h=q[::-1];rd[0]+=x[1];rd[1]+=x[0];l=1-w
        else:h=q;rd[0]+=x[0];rd[1]+=x[1];l=w
        n+=1
        if n>500:return None
    if len(rd[0])!=len(B) or l!=0 or h[1]!='J-':return None
    return h[0][:-1],rd[1],n
F=[]
for l in gzip.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../code/linux/segments/blocks/two_jack_search/blocks_known.txt.gz'),'rt'):
    b=l.split()[-1]
    if len(b)>99 or '*' in b:continue
    r=one_pass(b)
    if r and r[0]==b:F.append((b,r[1],r[2]))
R='JQKA-';M=np.array([[b.count(c)+s.count(c) for b,s,_ in F] for c in R]);D=np.array([len(b)-len(s) for b,s,_ in F])
def build(x):
    P=''.join(b*c for c,(b,_,_) in zip(x,F))+'-';S=''.join(s*c for c,(_,s,_) in zip(x,F));return P,(S+S)[:len(S)+2]
def run(s0):
    "tricks of the cycle and the positions with equal hands"
    q=s0;n=0;eq=[]
    while n<100000:
        if len(q[0])==len(q[1]):eq.append(q)
        q=step(*q);n+=1
        if q is None:return None,[]
        if q==s0:return n,eq
    return None,[]
def work(a):
    m,lo,hi,T=a;need=np.array([4*m-1,4*m,4*m,4*m,36*m-2])
    r=milp(np.ones(len(F)),constraints=[LinearConstraint(M,need,need),LinearConstraint(D[None,:],lo,hi)],integrality=np.ones(len(F)),bounds=Bounds(0,np.inf),options={'time_limit':T})
    if r.x is None:return m,lo,hi,r.status,None
    s=build(np.round(r.x).astype(int));n,eq=run(s);return m,lo,hi,0,(n,len(eq),(eq or [s])[0])
if __name__=='__main__':
    T=float(sys.argv[3]);J=[(m,lo,lo+9,T) for m in range(int(sys.argv[1]),int(sys.argv[2])) for lo in range(-49,50,10)]
    with Pool(6) as p:
        for m,lo,hi,st,o in p.imap(work,J):
            if o:print(m,'packs, difference',lo,hi,'tricks',o[0],'equal positions',o[1],o[2][0]+'/'+o[2][1] if o[1] else '',flush=True)
            elif st==1:print(m,lo,hi,'time limit',flush=True)
