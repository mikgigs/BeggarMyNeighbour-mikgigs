"""compatible (* against fixed rank) sequences between true rings and all other pieces; key = first state shape + set of state shapes"""
from mix import *
T=str.maketrans('JQKA*','ccccc')
def ss(x):return x[0].translate(T)+'|'+x[1].translate(T)
def key(s):
    v=[ss(x) for x in s];return hash((v[0],frozenset(v)))
def seqs(k):
    a,b=k.split('/');r=cyc((a,b,0,'',0));return {v for h in (0,1) for v in nodes(r[0],r[1],h)[2].values()}
if __name__=='__main__':
    t0=time.time();rd=lambda f:open(f).read().split()
    G=collections.defaultdict(list);seen=set()
    with Pool(12) as p:
        for v in p.imap_unordered(seqs,rd('sk105.txt')+rd('sk_main.txt')+rd('sk_other.txt'),chunksize=20):
            for s in v-seen:seen.add(s);G[key(s)].append(s)
        # control: the piece set against itself must find itself
        print('control, own sequences found',sum(s in G[key(s)] for s in seen),'of',len(seen))
        done=set();hit=ex=c=unk=0
        for v in p.imap_unordered(seqs,rd('sk_truering.txt'),chunksize=50):
            for r in v-done:
                done.add(r);L=G.get(key(r))
                if L:
                    hit+=1
                    for s in L:
                        ex+=s==r;q=compat(s,r);c+=q is True and s!=r;unk+=q is None
    print('ring sequences',len(done),'same shape key',hit,'exact',ex,'compatible',c,'unchecked',unk,'%.0fs'%(time.time()-t0))
