"""frames.py SKELETONS OUT : frame of every skeleton (P/Q, P to move, free courts '*').
Frame = short hand + set of pieces. Short hand = crossing state (other hand + pile) that is the same on every lap and cuts
the tape into the most pieces (ties: fewest cards, then least string). Piece = its court word without blanks, least over
all its laps. A cycle that no constant state cuts in two or more pieces is one piece: short hand '1'.
OUT: skeleton, frame, number of pieces."""
import sys,collections
from multiprocessing import Pool
from graph import cyc,nodes
def frame(k):
    a,b=k.split('/');r=cyc((a,b,0,'',0))
    if r is None:return k,None,0
    best=None
    for h in (0,1):
        ev,f,per=nodes(r[0],r[1],h);R=len(ev);P=sorted(per);phi=lambda i:i+ev[i%R][3]
        g=collections.defaultdict(list)
        for i in P:
            if len(per[i])==1:g[per[i]].append(i)
        for s,I in g.items():
            i=I[0];cut=sorted(j+m*R for j in I for m in range(0,(i+ev[i][3])//R+2) if i<=j+m*R<=phi(i));n=len(cut)-1
            t=(-n,len(s[0][0])+len(s[0][1]),s[0][0],s[0][1])
            if n>=2 and (best is None or t<best[0]):best=(t,ev,R,cut,phi)
    if best is None:
        # one piece: least pattern of the cycle is its name
        return k,'1 '+k.replace('-',''),1
    t,ev,R,cut,phi=best;ps=[]
    for x,y in zip(cut,cut[1:]):
        x0=x%R;y0=y-x+x0;w0=None;seen=set();m=None
        while (x0%R,y0-x0) not in seen:
            seen.add((x0%R,y0-x0));w=''.join(ev[z%R][4] for z in range(x0,y0)).replace('-','');m=w if m is None or w<m else m
            x0,y0=phi(x0),phi(y0)
        ps.append(m)
    return k,f"{t[2] or '.'}:{t[3] or '.'} "+' + '.join(sorted(ps)),len(ps)
if __name__=='__main__':
    ks=sorted(set(open(sys.argv[1]).read().split()))
    with Pool(2) as p, open(sys.argv[2],'w') as o:
        for k,f,n in p.imap(frame,ks,chunksize=50):o.write(f'{k}\t{f}\t{n}\n')
