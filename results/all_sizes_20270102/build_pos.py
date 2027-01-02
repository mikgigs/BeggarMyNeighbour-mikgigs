NAME={1:'J',2:'Q',3:'K',4:'A'}
def position(p,s,pairs):   # pairs: (q of court t-1, weight of step t) in order t=1..N ; court order = q's
    N=len(pairs); q=[x for x,_ in pairs]; w=[y for _,y in pairs]   # q[t], w[t]: step t+1 uses r of court t
    h=''
    for t in range(N):          # gap before court t : uses r_{t-1}, w of pair t-1
        a=q[t-1];b=q[t];r=2*(s-a+p)+1;W=w[t-1]
        j=r*W-p-(s-b)-1-b; assert j>=0
        g=2*r*W-(s-a)-(s-b)-2*p-1-b; assert g>=0
        h+='-'*g+NAME[b]
    return h+'-'*q[-1]+'/'+'-'*(s-q[-1])+NAME[p]+'-'*p
