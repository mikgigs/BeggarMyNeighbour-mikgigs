"""Compare Q/K/A-blind classes of two solve_blocks hit files, for loops whose smaller hand reaches MIN. Usage: cmp_classes.py FULL RULE MIN"""
import sys
sys.path.insert(0,"gpu_bmn")
import process_skeleton as ps
T=str.maketrans("QKA","XXX")
def classes(path):
    out={}
    for line in open(path):
        for w in line.split():
            if "/" in w:
                x,y=w.split("/");st=ps.loop_of((x,y,0))
                if st: out.setdefault(min((a.translate(T),b.translate(T)) for a,b in (ps.norm(s) for s in st)),max(min(len(s[0]),len(s[1])) for s in st))
    return out
f,r,m=classes(sys.argv[1]),classes(sys.argv[2]),int(sys.argv[3])
want={k for k,v in f.items() if v>=m}
print(f"full {len(f)} classes, reaching {m}: {len(want)}; with rule {len(r)}; missing {len(want-set(r))}; extra {len(set(r)-want)}; below {m} in rule run {sum(v<m for v in r.values())}")
