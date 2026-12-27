"""Layouts of A-D with exactly three courts moved inside one block; the first layout is the original, as control. Reads the block ends from make_d1's output."""
import itertools, glob, os
for path in sorted(glob.glob("gpu_bmn/plan/d1_[ABCD]_[abcd].txt")):
    lines=[l.strip() for l in open(path)]
    hand=lines[0].split("/")[0]
    # front cards k: the last place any layout of the case differs from the original
    k=max(i for l in lines[1:] for i,(p,q) in enumerate(zip(l,hand)) if p!=q)+1
    courts=[i for i in range(k) if hand[i]=="X"]
    spaces=[i for i in range(k) if hand[i]=="-"]
    out=[hand]
    for cs in itertools.combinations(courts,3):
        for es in itertools.combinations(spaces,3):
            h=list(hand)
            for c in cs: h[c]="-"
            for e in es: h[e]="X"
            out.append("".join(h))
    name=os.path.basename(path).replace("d1_","d2_")
    with open("gpu_bmn/plan/"+name,"w",newline="\n") as o:
        for h in out: o.write(h+"/X-\n")
    print(name,"front",k,"courts",len(courts),"layouts",len(out))
