"""What are the small-hand hits: start hand, whether the start lies on its loop, the loop and whether it is known."""
import collections, glob, sys
sys.path.insert(0,"gpu_bmn"); sys.path.insert(0,"gpu_bmn/plan")
import process_skeleton as ps
T=str.maketrans("KA","HH")
def key(st): return min((a.translate(T),b.translate(T)) for a,b in (ps.norm(s) for s in st))
ad={}
for n in "ABCD":
    x,y=open(f"arxiv_draft/deals_cycle_{n}.txt").readline().strip().split('/');ad[key(ps.loop_of((x,y,0)))]=n
known={}
for f in ["gpu_bmn/blocksolve_c4_52.infinite.txt"]+glob.glob("gpu_bmn/piece52*_hits.infinite.txt"):
    for l in open(f):
        for w in l.split():
            if "/" in w:
                x,y=ps.real_deck(w).split('/');st=ps.loop_of((x,y,0))
                if st: known[key(st)]=len(st)
c=collections.Counter();seen={}
for l in open(sys.argv[1]):
    if not l.strip(): continue
    r=l.split();d=ps.real_deck(r[1]);x,y=d.split('/')
    st=ps.loop_of((x,y,0))
    if not st: c["no loop"]+=1;continue
    on=(x,y,0) in st
    k=key(st)
    c[("start hand",y)]+=1
    c[("start on the loop" if on else "start leads into loop")]+=1
    seen.setdefault(k,(d,r[0],len(st),on,max(min(len(s[0]),len(s[1])) for s in st),min(min(len(s[0]),len(s[1])) for s in st)))
print(sorted(c.items(),key=str))
for k,(d,score,n,on,cl,sm) in seen.items():
    tag=ad.get(k) or ("known" if k in known else "NEW")
    print(tag,"tricks",n,"closest",cl,"smallest",sm,"on loop",on,"score",score,d)
