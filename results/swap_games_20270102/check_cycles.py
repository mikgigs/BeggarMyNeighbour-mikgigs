# usage: python3 check_cycles.py new_cycles.txt.gz
# independent replay, written from the rules: is the position on a cycle? prints tricks; also equal hands on the cycle
import sys
from collections import deque
pay={'J':1,'Q':2,'K':3,'A':4};bad=0;n=0;eq=0;T=set()
import gzip
for l in gzip.open(sys.argv[1],'rt'):
    if l[0]=='#': continue
    s=l.split()[1];a,b=s.split('/');H=[deque(a),deque(b)];turn=0;ok=False;e=False;start=(tuple(H[0]),tuple(H[1]));n+=1
    for t in range(1,100001):
        table=[];owe=0;last=None
        while True:
            if not H[turn]: break
            c=H[turn].popleft();table.append(c)
            if c in pay: owe=pay[c];last=turn;turn=1-turn
            elif last is None: turn=1-turn
            else:
                owe-=1
                if owe==0: break
        if last is None or owe or not (H[0] or H[1]): break
        H[last].extend(table);turn=last
        if len(H[0])==len(H[1]): e=True
        me,ot=(tuple(H[turn]),tuple(H[1-turn]))
        if (me,ot)==start: ok=True;T.add(t);break
    bad+=not ok;eq+=e and ok
print('positions',n,'not returning',bad,'with equal hands on the cycle',eq,'tricks',min(T),'to',max(T))
