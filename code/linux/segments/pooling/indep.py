import sys
P={'J':1,'Q':2,'K':3,'A':4}
def play(h,lead):
    h=[list(h[0]),list(h[1])];pile=[];t=lead;owe=0;lastc=None
    while True:
        if not h[t]:return None
        c=h[t].pop(0);pile.append(c)
        if c in P:owe=P[c];lastc=t;t=1-t
        elif owe:
            owe-=1
            if owe==0:h[lastc]+=pile;return h,lastc
        else:t=1-t
bad=0;n=0;tr={}
for l in sys.stdin:
    a,b=l.split()[0].split('/');s=a+b;n+=1
    if any(s.count(c)!=4 for c in 'JQKA'):bad+=1;continue
    h=[list(a),list(b)];p=0;k=0;start=(a,b,0)
    while True:
        r=play(h,p)
        if r is None:bad+=1;break
        h,p=r;k+=1
        if (''.join(h[0]),''.join(h[1]),p)==start:break
        if k>200000:bad+=1;break
    tr[k]=tr.get(k,0)+1
print(n,'bad',bad,dict(sorted(tr.items(),key=lambda t:-t[1])[:4]))
