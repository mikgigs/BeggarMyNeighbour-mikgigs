"""Backward component of a cycle: every rank state (mover hand, other hand) whose forward play reaches the cycle.
State = (leader hand, other hand) at a trick boundary (leader = last winner). Predecessor: the last pile is a suffix of
the leader's hand; the previous leader is either player; ownership of pile cards follows from the rules; accept a
candidate only if one forward trick reproduces the state."""
import sys
from collections import deque
P={'J':1,'Q':2,'K':3,'A':4}
def trick(a,b):
    """a leads. returns (winner_hand, loser_hand) as new (leader, other) or None if the game ends"""
    h=[list(a),list(b)];i=[0,0];p=0;pile=[];battle=False;to=0;last=0
    while True:
        if i[p]>=len(h[p]): return None
        c=h[p][i[p]];i[p]+=1;pile.append(c)
        if c in P: battle=True;to=P[c];last=p;p^=1;continue
        if not battle: p^=1;continue
        to-=1
        if to==0: break
    w=last; W=''.join(h[w][i[w]:])+''.join(pile); L=''.join(h[1-w][i[1-w]:])
    return (W,L)
def owners(pile,first):
    """owner sequence (0 = first player) of a pile in play order, or None if the pile is not a complete trick"""
    p=first;battle=False;to=0;own=[]
    for k,c in enumerate(pile):
        own.append(p)
        if c in P: battle=True;to=P[c];p^=1;continue
        if not battle:
            p^=1;continue
        to-=1
        if to==0: return own if k==len(pile)-1 else None
    return None
def preds(state):
    W,L=state; out=set()
    for k in range(2,len(W)+1):
        pile=W[len(W)-k:]; rest=W[:len(W)-k]
        for first in (0,1):        # first = 0: the winner led the trick, 1: the loser led
            own=owners(pile,first)
            if own is None: continue
            wc=''.join(c for c,o in zip(pile,own) if o==0); lc=''.join(c for c,o in zip(pile,own) if o==1)
            # who won: the owner of the last court
            lastc=max(j for j,c in enumerate(pile) if c in P) if any(c in P for c in pile) else None
            if lastc is None or own[lastc]!=0: continue
            Wp=wc+rest; Lp=lc+L
            pre=(Wp,Lp) if first==0 else (Lp,Wp)
            if trick(*pre)==state: out.add(pre)
    return out
def cycle_states(a,b):
    s=(a,b); seen={}
    while s not in seen: seen[s]=len(seen); s=trick(*s)
    st=[];t=s
    while True:
        st.append(t); t=trick(*t)
        if t==s: break
    return st
if __name__=='__main__':
    a,b=sys.argv[1].split('/')
    cyc=cycle_states(a,b); cs=set(cyc)
    print('cycle tricks',len(cyc))
    comp=set(cs); dist={s:0 for s in cs}; q=deque(cs)
    while q:
        s=q.popleft()
        for p in preds(s):
            if p not in comp: comp.add(p); dist[p]=dist[s]+1; q.append(p)
    print('component states',len(comp),'max distance',max(dist.values()))
    bal=sorted(s for s in comp if len(s[0])==26 and len(s[1])==26)
    print('balanced 26-26 states (leader first):',len(bal))
    with open('component.txt','w') as f:
        for s in sorted(comp,key=lambda s:(dist[s],s)): f.write(f'{s[0]}/{s[1]} {dist[s]}\n')
    with open('deals_26_26.txt','w') as f:
        for s in bal: f.write(f'{s[0]}/{s[1]}\n')
    print('leader hand sizes:',sorted({len(s[0]) for s in comp}))
