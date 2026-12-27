"""Test: moving a 'J--' block across an adjacent run of blanks inside a hand of a cycle position."""
import sys, re
from collections import Counter
sys.path.insert(0,'./code/gpu_bmn')
import process_skeleton as ps
census={}; states=[]
for l in open('./results/standard_pack/deals_52_all.txt'):
    d=l.strip().replace('/','')
    if not d: continue
    st=ps.loop_of((d[:26],d[26:],0)); c=min(ps.norm(s) for s in st)
    if c not in census: census[c]=st; states+=st
cen=set(census)
res=Counter(); examples={}
def moves(h):
    # J-- followed by a maximal run of m blanks, then a non-blank or end -> move J-- after the run (and the reverse)
    out=[]
    for m in re.finditer(r'J--(-+)', h):
        i,j=m.start(),m.end()
        if j<len(h) and h[j]=='-': continue
        run=m.group(1)
        out.append(('right',len(run),h[:i]+run+'J--'+h[j:]))
    for m in re.finditer(r'(?<!-)(-+)J--', h):
        i,j=m.start(),m.end(); run=m.group(1)
        # run must be preceded by non-blank or start (lookbehind ensures), J-- must be followed by non-blank or end
        out.append(('left',len(run),h[:i]+'J--'+run+h[j:]))
    return out
for (a,b,p) in states:
    for side,(h,o) in enumerate(((a,b),(b,a))):
        for dirn,m,h2 in moves(h):
            if h2==h: continue
            new=(h2,o,p) if side==0 else (o,h2,p)
            st=ps.loop_of(new)
            if not st: key='ends'
            else:
                c=min(ps.norm(s) for s in st)
                key='same cycle' if c==min(ps.norm(s) for s in census[min(ps.norm(s) for s in ps.loop_of((a,b,p)))]) else ('other census cycle' if c in cen else 'cycle NOT in census')
                if key=='cycle NOT in census' and m not in examples: examples[m]=new
            res[(m, dirn, ("leader" if side==p else "other") + f" hand={len(h)}", key)]+=1
print('states',len(states))
for k,v in sorted(res.items()): print(f" run {k[0]:2d} {k[1]:5s} {k[2]}", k[3], v)
print('examples of non-census cycles by run length:',{k:f'{v[0]}/{v[1]} {v[2]}' for k,v in list(examples.items())[:5]})
