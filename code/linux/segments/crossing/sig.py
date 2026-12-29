"""sig.py S : all sigma (other, pile) with exactly S cards outside the tape, tape to play, at most 4 of a rank"""
import sys,itertools
S=int(sys.argv[1]);V={'J':1,'Q':2,'K':3,'A':4,'*':4}
def okp(p):
    d=None
    for c in p:
        if c=='-':
            if d is not None:
                d-=1
                if d<=0:return False
        else:d=V[c]
    return True
for n in range(S+1):
    P=[''.join(p) for p in itertools.product('-*JQKA',repeat=n)];P=[p for p in P if okp(p)]
    for o in itertools.product('-*JQKA',repeat=S-n):
        o=''.join(o)
        for p in P:
            w=o+p
            if max(w.count(c) for c in 'JQKA')<=4 and w!='' :print(o or '.',p or '.')
