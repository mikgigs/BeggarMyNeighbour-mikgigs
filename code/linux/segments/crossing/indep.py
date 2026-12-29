# independent check, written from the rules only: two deques, one card at a time, full-state recurrence
from collections import deque,Counter
def run(key):
    a,b=key.split('/');h=[deque(a),deque(b)];t=0;seen={};n=0
    while True:
        k=(''.join(h[0]),''.join(h[1]),t)
        if k in seen:return 'cycle',n-seen[k],n
        seen[k]=n;n+=1;table=[];owe=0;lastc=None
        while True:
            if not h[t]:return 'end',0,n
            c=h[t].popleft();table.append(c)
            if c in 'JQKA':lastc=t;owe=' JQKA'.index(c);t=1-t
            elif lastc is None:t=1-t
            else:
                owe-=1
                if owe==0:break
        h[lastc].extend(table);t=lastc
C=Counter();ex=None
for l in open(__import__('sys').argv[1]):
    k=l.strip();r=run(k);n=Counter(k);assert all(n[c]==4 for c in 'JQKA');C[len(k)-1,r[0],r[1],r[2]-r[1]]+=1
for k,v in sorted(C.items()):
    if k[0]%2==0 or k[1]!='cycle':print('cards',k[0],k[1],'tricks',k[2],'lead-in',k[3],'count',v)
