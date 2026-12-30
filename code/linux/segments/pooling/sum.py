import sys,collections
C=collections.Counter();ex={}
def cls(t):
    k,d,m,l,c,cs,r=t
    if k>=1 and r==k:return 'A ring at J-'
    if r and r>=1 and k>1:return 'A2 some cuts at ring state'
    if k==0:return 'Z none'
    if k==1:return 'E1 one piece, constant' if m==1 else 'E one piece'
    if m==1 and d==1:return 'B ring at one other constant state'
    if l:return 'C spliceable (a cut state repeats)' if m>1 else 'B2 several constant states, repeats'
    return 'D pieces, all cuts different' + (' (constant)' if m==1 else '')
o='A ,A2,B ,B2,C ,D ,E1,E ,Z '.split(',')
for l in sys.stdin:
    p=l.split('|');h=p[0].split()
    if h[1]=='BAD':C['BAD','',0]+=1;continue
    a=[cls(tuple(map(int,x.split()))) for x in p[1:3]]
    b=min(a);n=len(h[0])-1;C[b,'even' if n%2==0 else 'odd']+=1
    q=h[0];full=all(q.count(c)==4 for c in 'JQKA')
    if full:C[b,'full']+=1
    if n==52 and full:C[b,'full52']+=1
    if (b,full) not in ex or n>len(ex[b,full])-1: ex[b,full]=h[0]
import pickle;pickle.dump((C,ex),open(sys.argv[1],'wb'))
