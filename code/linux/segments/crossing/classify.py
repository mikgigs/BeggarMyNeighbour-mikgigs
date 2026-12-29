import re,sys,collections
def cut(p):
    a,b=p.split('/');bl=re.findall(r'[^J]*J',a);return bl,a[len(''.join(bl)):],b
def frame(p):
    bl,t,b=cut(p);return f'{bl[0]}|_|_{t}/{b}' if len(bl)==3 else None
known=set(open('knownpat.txt').read().split());kf={frame(p) for p in known}-{None}
print('known patterns',len(known),'three-block',sum(frame(p) is not None for p in known),'frames',len(kf))
S=collections.defaultdict(set);C=collections.defaultdict(collections.Counter);ex={}
for l in open(sys.argv[1]):
    f=l.split();S[f[5]].add(f[4]);C[f[5]][int(f[0])]+=1;ex.setdefault(f[5],f[1])
new=[p for p in S if p not in known];fn=collections.defaultdict(list)
for p in S:fn[frame(p)].append(p)
nf={x for x in fn if x and x not in kf}
print('new cycles',sum(sum(c.values()) for c in C.values()),'skeletons',len(set().union(*S.values())),'patterns',len(S),'new patterns',len(new),'known patterns met',len(S)-len(new))
print('frames',len([x for x in fn if x]),'new frames',len(nf),'| patterns without three blocks',len(fn.get(None,[])), 'by block count',collections.Counter(len(cut(p)[0]) for p in S))
ev={p for p in new if any(n%2==0 for n in C[p])};lo={p for p in new if any(n%2==0 and n<=54 for n in C[p])}
print('new patterns with an even size',len(ev),'; with an even size <=54:',len(lo),'frames of those',sorted({str(frame(p)) for p in lo}))
def firstlast(p):return min(C[p]),max(C[p])
for x in sorted(nf,key=lambda x:min(min(C[p]) for p in fn[x]))[:14]:print(x,'patterns',len(fn[x]),'cycles',sum(sum(C[p].values()) for p in fn[x]),'sizes',min(min(C[p]) for p in fn[x]),max(max(C[p]) for p in fn[x]))
for p in sorted(lo,key=lambda p:min(C[p])):print('  ',p,dict(sorted(C[p].items())),'skeletons',len(S[p]),ex[p])
with open(sys.argv[2],'w') as o:
    o.write('# pattern\tframe\tnew frame\tcycles by size\tskeletons\texample cycle (bank key)\n')
    for p in sorted(new,key=lambda p:(min(C[p]),p)):o.write(f"{p}\t{frame(p)}\t{'yes' if frame(p) in nf else 'no'}\t{','.join(f'{a}:{b}' for a,b in sorted(C[p].items()))}\t{len(S[p])}\t{ex[p]}\n")
