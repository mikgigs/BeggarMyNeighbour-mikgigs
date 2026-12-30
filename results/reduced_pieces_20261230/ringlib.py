import ast,collections,itertools,math
def sg(w,n):
    d=[int(k) for a,k in zip(w,n) if a=='*'];return (w.count('-'),w.count('J'),w.count('Q'),w.count('K'),w.count('A'),len(d),sum(x>1 for x in d),sum(x>2 for x in d),sum(x>3 for x in d))
def load():
    G=collections.defaultdict(lambda:collections.defaultdict(list))
    for l in open('pfull'):
        f=l.split();G[f[1],f[2]][sg(f[3],f[4])].append((f[3],f[4]))
    return G
def neck(ch):
    """cyclic orders of the signature tuple, one per rotation class"""
    s=set()
    for x in set(itertools.permutations(ch)) if len(ch)<=7 else []:
        s.add(min(x[i:]+x[:i] for i in range(len(x))))
    return s
