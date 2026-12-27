"""Why rewinding stops short of even at 52: for the hand-22 cycles, the path from the cycle to the best state and its dead end."""
import json, sys, collections
sys.path.insert(0,"gpu_bmn")
import process_skeleton as ps
rows=[r for r in json.load(open("gpu_bmn/plan/t3_52.json")) if r["closest"]>=20]
def piles(state):
    a,b,p=state
    return None
fam=collections.defaultdict(list)
for r in rows:
    x,y=r["state"].split('/');st=ps.loop_of((x,y,0))
    cyc=set(st)
    # BFS with parents
    parent={s:None for s in st};fr=list(st)
    while fr and len(parent)<300000:
        nx=[]
        for s in fr:
            for q in ps.predecessors(s):
                if q not in parent:
                    parent[q]=s;nx.append(q)
        fr=nx
    leaves=[s for s in parent if s not in cyc and not any(True for q in ps.predecessors(s) if q not in cyc)]
    best=max(parent,key=lambda s:min(len(s[0]),len(s[1])))
    path=[];s=best
    while s is not None: path.append(s);s=parent[s]
    bysize=collections.Counter(min(len(s[0]),len(s[1])) for s in parent if s not in cyc)
    # which cycle states have off-cycle predecessors, and hand sizes
    entry=collections.Counter()
    for s in st:
        off=[q for q in ps.predecessors(s) if q not in cyc]
        if off: entry[min(len(s[0]),len(s[1]))]+=len(off)
    fam[(r["tricks"],r["reach"])].append((len(parent)-len(st),len(path)-1,sorted(bysize.items())[-5:],sorted(entry.items())[-6:]))
    if len(fam[(r["tricks"],r["reach"])])==1:
        print("cycle",r["tricks"],"reach",r["reach"],"tree",len(parent)-len(st))
        print("  entries (hand size in cycle: off-cycle predecessors)",sorted(entry.items()))
        print("  off-cycle states by smaller hand",sorted(bysize.items()))
        for s in path: print("   ",min(len(s[0]),len(s[1])),s[0]+"/"+s[1],s[2],"CYCLE" if s in cyc else "")
