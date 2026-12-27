"""N3: the 231-trick loop without a 2-card hand, split at its 3-card hands. Writes the alphabet for N2."""
import collections, sys
sys.path.insert(0,"gpu_bmn");sys.path.insert(0,"gpu_bmn/plan")
import process_skeleton as ps
from reach_analysis import info
d="--A-KJ--Q-KJA-K-J-/Q-K-Q-Q----A-J--A-"
x,y=d.split('/');st=ps.loop_of((x,y,0))
print("tricks",len(st),"start on loop",(x,y,0) in st)
I=info(st);n=len(st)
ch=[int(I[i][0]!=I[i-1][0]) for i in range(n)]
sizes=[min(len(s[0]),len(s[1])) for s in st]
print("hand sizes",collections.Counter(sizes).most_common(20))
print("hand path (first 60)",sizes[:60])
j=[i for i in range(n) if sizes[i]==3]
print("3-card positions",len(j))
hands=collections.Counter();lead=collections.Counter()
for i in j:
    s=st[i];big=0 if len(s[0])>3 else 1
    hands[s[1-big]]+=1;lead[s[2]==big]+=1
print("3-card hands",hands.most_common(),"big leads",dict(lead))
words=collections.Counter();seq=[]
for k,s in enumerate(j):
    e=j[(k+1)%len(j)];idx=[(s+q)%n for q in range(((e-s-1)%n)+1)]
    w=("".join(str(ch[i]) for i in idx),"".join(I[i][1] for i in idx))
    words[w]+=1;seq.append(w)
print("distinct words",len(words))
names={w:chr(97+i) if i<26 else "#" for i,(w,_) in enumerate(words.most_common())}
for w,c in words.most_common(): print(" ",names[w],c,w[0],w[1],"lengths",len(w[0]))
print("sequence"," ".join(names[w] for w in seq))
open("gpu_bmn/plan/alpha_3card.txt","w").write("".join(f"{a} {b}\n" for a,b in words))
# period under Q/K/A blind
T=str.maketrans("QKA","XXX")
xs=[(s[0].translate(T),s[1].translate(T),s[2]) for s in st]
for p in range(1,n+1):
    if n%p==0 and all(xs[i]==xs[(i+p)%n] for i in range(n)):
        print("Q/K/A-blind period",p);break
print("level: Q ends",sum(1 for t in I if t[1]=="Q"),"H ends",sum(1 for t in I if t[1]=="H"),"J ends",sum(1 for t in I if t[1]=="J"))
