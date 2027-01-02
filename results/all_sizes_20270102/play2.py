# second, separate checker: plain queues, one card at a time, both players by name
import sys
from collections import deque
V={'J':1,'Q':2,'K':3,'A':4}; ok=0
for l in open(sys.argv[1]):
    n,k=l.split(); n=int(n)
    if n%int(sys.argv[2])!=int(sys.argv[3]): continue
    a,b=k.split('/'); x,y=deque(a),deque(b); assert sorted(c for c in a+b if c!='-')==sorted('AKQJ'*4) and len(a+b)==n
    lead,other=x,y; leadx=True
    for T in range(1,2000):
        t=deque(); me,you=lead,other
        while True:
            c=me.popleft(); t.append(c)
            if c in V: break
            me,you=you,me
        while True:                      # me has just played court c, you must pay
            for _ in range(V[c]):
                d=you.popleft(); t.append(d)
                if d in V: c=d; me,you=you,me; break
            else: break
        me.extend(t); lead,other=me,you
        if lead is x and ''.join(x)==a and ''.join(y)==b: ok+=1; break
    else: print('NO',n)
print('second checker: right',ok)
