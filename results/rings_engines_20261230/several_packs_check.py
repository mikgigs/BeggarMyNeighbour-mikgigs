import gzip,random,collections
random.seed(1)
B=[l.split()[-1] for l in gzip.open('/home/mgeorgie/beggarmypython/code/linux/segments/blocks/rings/blocks_known_23029.txt.gz','rt')]
G=collections.defaultdict(list)
for b in B:G[b.count('A'),b.count('K'),b.count('Q'),len(b)].append(b)
P={'J':1,'Q':2,'K':3,'A':4}
def inf(a,b):
    h=[collections.deque(a),collections.deque(b)];p=0;S={};n=0
    while 1:
        k=(p,''.join(h[0]),''.join(h[1]))
        if k in S:return n-S[k]
        S[k]=n;n+=1;pile=[];w=None;due=0;q=p
        while 1:
            if not h[q]:return 0
            x=h[q].popleft();pile.append(x)
            if x in P:w=q;due=P[x];q=1-q
            elif w is None:q=1-q
            else:
                due-=1
                if due==0:break
        h[w].extend(pile);p=w
        if n>60000:return -1
ks=list(G)
def ring():
    while 1:
        x=random.choice(B);y=random.choice(B)
        t=(4-x.count('A')-y.count('A'),4-x.count('K')-y.count('K'),4-x.count('Q')-y.count('Q'),49-len(x)-len(y))
        if t in G:return [x,y,random.choice(G[t])]
for m,num in((2,300),(3,40),(10,3)):
    ok=0;cap=0;cc=collections.Counter()
    for _ in range(num):
        bl=[b for _ in range(m) for b in ring()]+['--J']*(m-1);random.shuffle(bl);t=''.join(bl)+'-'
        d=t+'J-';assert len(d)==52*m and all(d.count(c)==4*m for c in 'JQKA')
        r=inf(t,'J-');ok+=r>0;cap+=r<0
        if m==2 and r>0 and r<400 and _<300:ex=(r,t)
    print(52*m,'cards tested',num,'cycle',ok,'ended',num-ok-cap,'not closed in 60000 tricks',cap)
try:print(ex)
except:pass
