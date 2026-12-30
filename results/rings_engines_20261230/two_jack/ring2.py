"""full-pack rings of one 2-Jack piece (file argv[1]) + one 1-Jack piece (all known): position x y - / J-"""
import sys,gzip,collections
two=set(open(sys.argv[1]).read().split())
one=set(l.split()[-1] for l in gzip.open('/home/mgeorgie/beggarmypython/code/linux/segments/blocks/rings/blocks_known_23029.txt.gz','rt'))|set(open('w.b').read().split())|set(open('all.b').read().split())
G=collections.defaultdict(list)
for b in one:
    if b.count('J')==1:G[tuple(b.count(c) for c in 'QKA')].append(b)
for x in two:
    if x.count('J')!=2:continue
    for y in G.get(tuple(4-x.count(c) for c in 'QKA'),()):
        if len(x)+len(y)+3<=126:print(x+y+'-/J-')
