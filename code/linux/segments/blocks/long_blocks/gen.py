import sys,collections
LO,HI=int(sys.argv[1]),int(sys.argv[2]);new=open('new').read().split();kn=[l.split()[-1] for l in open('known')]
c=lambda b:(b.count('A'),b.count('K'),b.count('Q'));H=collections.defaultdict(lambda:collections.defaultdict(list))
for b in kn+new:
    if b.count('J')==1:H[c(b)][len(b)].append(b)
o=sys.stdout.write
for x in new:
    s=c(x);L=len(x)+3
    if LO<=L<=HI:o(x+'-/J-\n')
    for t,h in H.items():
        s2=tuple(p+q for p,q in zip(s,t))
        if max(s2)>4:continue
        for l,ys in h.items():
            if L+l>HI:continue
            if L+l>=LO:
                for y in ys:o(x+y+'-/J-\n')
            for t2,h2 in H.items():
                if any(p+q>4 for p,q in zip(s2,t2)):continue
                for l2,zs in h2.items():
                    if LO<=L+l+l2<=HI:
                        for y in ys:
                            for z in zs:o(x+y+z+'-/J-\n')
