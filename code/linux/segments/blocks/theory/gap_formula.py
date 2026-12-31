"""Gap formula: infinite games for every choice of two or more courts (proof: paper 3, version 3, in preparation).
Short hand: i blanks, a court c with penalty p, p blanks. Long hand: gaps of blanks and courts X_1..X_n with penalties q_t.
Take C >= max q_t, i_t = C - q_t (i_0 = i_n) and levels k_t >= 1 with
   g_t = (2(i_{t-1}+p)+1) 2^{k_t} - i_{t-1} - i_t - 2p - 1 - q_t,   j_t = (2(i_{t-1}+p)+1) 2^{k_t-1} - p - i_t - 1 - q_t >= 0.
Position: long hand  -^{g_1 } X_1 -^{g_2} X_2 ... -^{g_n} X_n, last gap closed by q_n blanks at the end (g_1 is shortened by them only in the
cyclic word: the long hand starts with the whole gap g_1 and ends with X_n -^{q_n}); short hand -^{i_0} c -^p; the long hand leads.
Claim: after sum(k_t + 1) tricks the same position returns."""
import random,sys,collections
P={'J':1,'Q':2,'K':3,'A':4}
def play(h,t):
    pile=[];owe=0;last=None
    while True:
        if not h[t]:return None
        x=h[t].pop(0);pile.append(x)
        if x!='-':owe=P[x];last=t;t^=1
        elif owe:
            owe-=1
            if not owe:h[last]+=pile;return last
        else:t^=1
def build(c,X,C,k):
    p=P[c];q=[P[x] for x in X];n=len(X);i=[C-y for y in q];g=[]
    for t in range(n):
        a=i[t-1];r=2*(a+p)+1
        if r*2**(k[t]-1)-p-i[t]-1-q[t]<0:return None
        g.append(r*2**k[t]-a-i[t]-2*p-1-q[t])
    return ''.join('-'*y+x for y,x in zip(g,X))+'-'*q[-1],'-'*i[-1]+c+'-'*p
def check(c,X,C,k):
    w=build(c,X,C,k)
    if w is None:return None
    h=[list(w[0]),list(w[1])];t=0
    for _ in range(sum(k)+len(k)):
        t=play(h,t)
        if t is None:return False
    return t==0 and ''.join(h[0])==w[0] and ''.join(h[1])==w[1]
if __name__=='__main__':
    random.seed(1);R=collections.Counter()
    for _ in range(int(sys.argv[1]) if len(sys.argv)>1 else 20000):
        X=''.join(random.choice('JQKA') for _ in range(random.randint(1,8)))
        R[check(random.choice('JQKA'),X,max(P[x] for x in X)+random.randint(0,4),[random.randint(1,4) for _ in X])]+=1
    print(dict(R),'(None: a condition j_t >= 0 fails)')
    print(build('J','J',1,[1]),build('J','QJ',2,[1,2]))
