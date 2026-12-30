import collections
big=set(l.split()[2] for l in open('pats') if len(l.split()[2])>7)
ph=set()
for l in open('allb.p'):
    w=l.split()
    if w[1]=='BAD':continue
    ws=[x for x in w[2:] if x.endswith('J') and x.count('J')==1]
    if ws and min(ws,key=lambda x:x) and len(ws[0])>7: ph.update(ws)
print('phase words of big patterns',len(ph),collections.Counter(map(len,ph)))
N=set()
for p in ph:
    b=p[:-1]
    for i in range(len(b)+1):
        for c in 'QKA*':
            N.add(b[:i]+c+b[i:])
            if i<len(b):N.add(b[:i]+c+b[i+1:])
        if i<len(b):N.add(b[:i]+b[i+1:])
ok=lambda b:7<=len(b)<=12 and max(b.count(c) for c in 'QKA')<=4
known={p[:-1] for p in ph}
N={b for b in N if ok(b) and b not in known}
c=collections.Counter(map(len,N));print('new words',len(N),sorted(c.items()))
for n in range(7,13):open(f'nw.{n}','w').write(''.join(b+'J\n' for b in sorted(N) if len(b)==n))
