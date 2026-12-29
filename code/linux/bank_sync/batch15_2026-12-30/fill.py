import itertools
from collections import Counter
src=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'../../segments/crossing/rew.py')).read().split("def preds")[0];exec(src)
out=open('b15.raw','w')
for f in ('g10.grown','g18.grown'):
    for s in open(f).read().split():
        c=Counter(s);left=''.join(x*(4-c[x]) for x in 'JQKA');assert len(left)==c['*'],(s,left)
        pos=[i for i,x in enumerate(s) if x=='*'];n=0
        for p in set(itertools.permutations(left)):
            u=list(s)
            for i,x in zip(pos,p):u[i]=x
            a,b=''.join(u).split('/');q=(a,b,0);x=q;k=0
            while x is not None and k<400:
                x=fwd(*x);k+=1
                if x==q:break
            if x==q:out.write(''.join(u)+'\n');n+=1
        print(len(s)-1,s,'fillings on a cycle',n)
