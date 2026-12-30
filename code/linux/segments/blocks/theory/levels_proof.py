# Proof of the theorem on level words (paper 3): every trick claimed in the proof against real play. python3 levels_proof.py
import itertools
from levels import word
from blocks import V
def tricks(B):
    tape=list(B);i=0;reg=['J','-'];lead=0;o=[(0,0,'J-','')]
    while 1:
        t=lead;pile=[];owe=0;last=None
        while 1:
            c=tape[i] if t==0 else reg.pop(0)
            i+=t==0;pile.append(c);v=V.get(c)
            if v:last=t;owe=v;t^=1
            elif last is None:t^=1
            else:
                owe-=1
                if owe==0:break
        lead=last
        if last:reg+=pile
        o.append((i,lead,''.join(reg),''.join(pile) if last==0 else ''))
        if i==len(B) and lead==0 and reg==['J','-']:return o
def claim(m,a):
    k=len(a);R=lambda n:'-'*n+'J-';o=[(0,0,'J-','')]
    wrap=k>0 and a[0]==m-1;I=m-2 if wrap else m-1
    for i in range(I+1):o.append((3*2**i-1,1,R(3*2**i-1),''))
    e=[2**m]+[2**x for x in a]
    # position in the block just after court number j (1..k = Queens, k+1 = J)
    end=lambda j:3*(2**m-(e[j] if j<=k else 0))-4-2*(min(j,k+1)-1)+j
    if not wrap:
        g=3*2**(m-1)-3*(e[1] if k else 0)-3
        if k==0:return o+[(end(1),0,'J-','-'*(2*g+1)+'J-')]
        o.append((end(1),0,R(3*e[1]-1),'-'*(2*g+1)+'Q--'))
        for j in range(2,k+1):o.append((end(j),0,R(3*e[j]-1),'-'*(6*(e[j-1]-e[j])-4)+'Q--'))
        return o+[(end(k+1),0,'J-','-'*(6*e[k]-4)+'J-')]
    X='Q-J-';x=3*2**(m-1)-4;o.append((end(1)+1,1,'-'*x+X,''))
    if k==1:return o+[(end(2),0,'J-','-'*(2*x)+'Q-J-')]
    for j in range(2,k+1):
        h=3*(e[1]-e[2])-3 if j==2 else 3*(e[j-1]-e[j])-2;first=2*h+(j==2)
        if e[j]==1:return o+[(end(k+1),0,'J-','-'*first+'Q-Q-J-')]
        o.append((end(j),0,'-'*(3*e[j]-4)+X,'-'*first+'Q--'))
    return o+[(end(k+1),0,'J-','-'*(6*e[k]-7)+'Q-J-')]
n=bad=0
for m in range(1,10):
    for k in range(m+1):
        for a in itertools.combinations(range(m-1,-1,-1),k):
            b=word(m,a)
            if b is None:continue
            n+=1
            if tricks(b)!=claim(m,a):
                bad+=1
                if bad<4:print(m,a,b,'\n',tricks(b),'\n',claim(m,a))
print('words',n,'with a different trick',bad)
