"""rings containing at least one NEW block (file argv[1]) + two blocks of known+new; prints positions for all sizes argv[2]..argv[3]"""
import sys,gzip,collections
new=set(open(sys.argv[1]).read().split()); lo,hi=int(sys.argv[2]),int(sys.argv[3])
kn=set(l.split()[-1] for l in gzip.open('/home/mgeorgie/beggarmypython/code/linux/segments/blocks/rings/blocks_known_23029.txt.gz','rt'))|(set(open('extra856').read().split()) if __import__('os').path.exists('extra856') else set())
new-=kn;G=collections.defaultdict(list)
for b in kn|new:G[(b.count('A'),b.count('K'),b.count('Q'))].append(b)
seen=set()
for x in new:
    s=(x.count('A'),x.count('K'),x.count('Q'))
    for t in list(G):
        u=tuple(4-s[i]-t[i] for i in range(3))
        if min(u)<0 or u not in G:continue
        for y in G[t]:
            for z in G[u]:
                n=len(x)+len(y)+len(z)+3
                if lo<=n<=hi:print(x+y+z+'-/J-')
