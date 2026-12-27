import glob,collections,re,sys
C='census/call/'
def cut(p,end):
    a,b=p.split('/'); bl=re.findall(r'[^%s]*%s'%(end,end),a); return bl,a[len(''.join(bl)):],b
pack=sys.argv[1] if len(sys.argv)>1 else 'AAAAJJJJKKKKQQQQ'
end=min(set(pack),key='JQKA'.index)
pat_ps=collections.defaultdict(collections.Counter); pat_reach=collections.defaultdict(set); pat_sz=collections.defaultdict(set)
for f in glob.glob(C+f'skel_{pack}_n*.tsv'):
    n=int(f.rsplit('_n',1)[1][:-4]); sk=dict(l.rstrip('\n').split('\t') for l in open(f))
    seen=set()
    for l in open(C+f'{pack}_n{n}.tsv'):
        x=l.rstrip('\n').split('\t'); sid=x[-1]; p=sk[sid].replace('-','')
        pat_sz[p].add(n)
        if x[1]=='yes': pat_reach[p].add(n)
        if (sid) not in seen: seen.add(sid); pat_ps[p][int(x[2])]+=1
fr=collections.defaultdict(list)
for p in pat_ps:
    bl,t,b=cut(p,end)
    key=(bl[0],t,b) if len(bl)==3 else ('other',)
    fr[key].append(p)
print(pack,len(pat_ps),'patterns')
for k in sorted(fr,key=lambda k:-len(fr[k])):
    ps=collections.Counter(); r=0
    for p in fr[k]: ps.update(pat_ps[p]); r+=bool(pat_reach[p])
    name='|_|_'.join([k[0],'']) + (k[1]+'/'+k[2] if len(k)==3 else '')
    print(f'{name:28s} patterns {len(fr[k]):3d}  with deals {r:3d}  skeleton periods {dict(sorted(ps.items()))}')
    if len(k)==3:
        for p in sorted(fr[k]): print(f'      {p:22s} periods {sorted(pat_ps[p])} deals at {sorted(pat_reach[p])}')
