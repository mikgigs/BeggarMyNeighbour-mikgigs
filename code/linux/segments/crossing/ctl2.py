"""known strict blocks (<=B blanks) must each match a piece found at the ring state; extras: sample filled pieces and test them"""
import sys,random
B=int(sys.argv[1]);C=int(sys.argv[2]);T={};V=dict(J=1,Q=2,K=3,A=4);P=[]
for l in open('ctl.out'):
    f=l.split()
    if f[0]=='P':P.append((f[3],f[4]));T.setdefault(''.join('-' if c=='-' else 'c' for c in f[3]),[]).append((f[3],f[4]))
def m(w,p,n):return all(a==b or (b=='*' and a!='-' and V[a]>=int(k)) for a,b,k in zip(w,p,n))
ok=bad=0;miss=[]
for l in open('strict8.txt'):
    b=l.split()[-1]
    if b.count('-')>B or len(b)-b.count('-')>C or b.count('J')>3 or max(b.count(c) for c in 'QKA')>4:continue
    w=b[1:]+'-'
    if b[0]=='-' and any(m(w,*p) for p in T.get(''.join('-' if c=='-' else 'c' for c in w),[])):ok+=1
    else:bad+=1;miss.append(b)
print('B',B,'C',C,'pieces',len(P),'known blocks found',ok,'missing',bad,miss[:4])
random.seed(1);o=open('ex.txt','w')
for _ in range(20000):
    p,n=random.choice(P);w=''.join(random.choice([r for r in 'JQKA' if V[r]>=int(k)]) if a=='*' else a for a,k in zip(p,n));o.write('0 -'+w[:-1]+'\n')
