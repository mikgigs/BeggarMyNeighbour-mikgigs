import sys,re,collections
sys.path.insert(0,"gpu_bmn")
import process_skeleton as ps
T=str.maketrans("QKA","XXX")
pats=set()
for l in open("INFINITE_PATTERNS_JACK_ONLY.txt",encoding="utf-8",errors="replace"):
    if l.startswith("#"): continue
    for w in l.split():
        if "/" in w and len(w)==37: pats.add(w.translate(str.maketrans("QKAHCX","XXXXXX")))
print("size 36 patterns in file",len(pats))
c=collections.Counter()
for l in open("gpu_bmn/plan/t9_36.infinite.txt"):
    r=l.split()
    if len(r)<2: continue
    d=r[1];x,y=ps.real_deck(d).split('/');st=ps.loop_of((x,y,0))
    if not st: continue
    m=min(min(len(s[0]),len(s[1])) for s in st)
    jack=all(True for _ in [0])
    p=d.translate(T)
    c[(m,p in pats)]+=1
print("(smallest hand, deck pattern in Jack-only file)",sorted(c.items()))
