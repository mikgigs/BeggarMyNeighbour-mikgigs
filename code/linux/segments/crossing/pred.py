import sys
from fill import fills
V={'J':1,'Q':2,'K':3,'A':4};g=open('pg.txt','w');b=open('pb.txt','w')
for l in open('od_ok.txt'):
    k,m=l.split();m=list(map(int,m.split(',')));pos=[i for i,c in enumerate(k) if c=='*']
    for f in fills(k):(g if all(V[f[i]]>=x for i,x in zip(pos,m)) else b).write(f+'\n')
