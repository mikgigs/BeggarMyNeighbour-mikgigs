# two courts X,Y and blanks: on a cycle each hand is -^a X -^p and -^b Y -^q. All cycles for every n
import itertools,sys
P=dict(J=1,Q=2,K=3,A=4)
def trick(c):
    H=c;i=[0,0];t=p=0;pile=''
    while 1:
        if i[t]>=len(H[t]): return None
        x=H[t][i[t]];i[t]+=1;pile+=x
        if x!='-':p=P[x];t^=1;continue
        if p:
            p-=1
            if p==0:w=t^1;return (H[w][i[w]:]+pile,H[t][i[t]:])
            continue
        t^=1
def cycles(X,Y,n):
    p,q=P[X],P[Y]; s=n-2-p-q; out=[]; seen={}
    for a in range(s+1):
        for c in (('-'*a+X+'-'*p,'-'*(s-a)+Y+'-'*q),('-'*a+Y+'-'*q,'-'*(s-a)+X+'-'*p)):
            path=[];z=c
            while z is not None and z not in seen: seen[z]=c;path.append(z);z=trick(z)
            if z is not None and seen[z]==c and z in path: out.append(path[path.index(z):])
    return out
if __name__=='__main__':
    M=int(sys.argv[2])
    for X,Y in [sys.argv[1]]:
        r=[]
        for n in range(2+P[X]+P[Y],M+1):
            C=cycles(X,Y,n)
            if C: r.append('%d:%s'%(n,'+'.join(str(len(c)) for c in sorted(C,key=len))))
        print(X+Y,'sizes with cycles up to',M,':',len(r),'| n:tricks',' '.join(r),flush=True)
