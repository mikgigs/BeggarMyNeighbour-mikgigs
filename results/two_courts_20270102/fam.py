# k courts: one player holds k-1 courts of penalty p with g blanks before each, the other one court of penalty q with b blanks before it.
# g = 2b+1+2q-p, b >= 0, b+q >= p : claim: after two tricks the same position (equal ranks: 2 tricks)
import sys
from two import trick,P
t=bad=0
for X in 'JQKA':
    for Y in 'JQKA':
        p,q=P[X],P[Y]
        for k in range(2,41):
            for b in range(0,60):
                if b+q<p: continue
                g=2*b+1+2*q-p; s=(('-'*g+X)*(k-1)+'-'*p,'-'*b+Y+'-'*q); n=len(s[0])+len(s[1])
                assert n==(k-1)*(2*b+2+2*q-p)+b+p+q+1
                z=trick(s); z=z and trick(z); t+=1; bad+= z!=s
print('family tested',t,'wrong',bad)
print('four Jacks:',[12+7*b for b in range(8)],' equal deals of full Jack packs need even n')
