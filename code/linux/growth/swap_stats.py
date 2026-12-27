import glob,collections,re
C='census/call/'
tot=same_ps=same_deal=0
for f0 in sorted({f.split('skel_')[1].split('_n')[0] for f in glob.glob(C+'skel_*')}):
    pack=f0; end=min(set(pack),key='JQKA'.index)
    ps=collections.defaultdict(set); dl=collections.defaultdict(set); sz=collections.defaultdict(set)
    for f in glob.glob(C+f'skel_{pack}_n*.tsv'):
        n=int(f.rsplit('_n',1)[1][:-4]); sk=dict(l.rstrip('\n').split('\t') for l in open(f))
        for l in open(C+f'{pack}_n{n}.tsv'):
            x=l.rstrip('\n').split('\t'); p=sk[x[-1]].replace('-',''); ps[p].add(int(x[2])); sz[p].add(n)
            if x[1]=='yes': dl[p].add(n)
    for p in ps:
        a,b=p.split('/'); bl=re.findall(r'[^%s]*%s'%(end,end),a)
        if len(bl)<3: continue
        t=a[len(''.join(bl)):]
        for i in range(1,len(bl)):
          for j in range(i+1,len(bl)):
            q=bl[:]; q[i],q[j]=q[j],q[i]; q=''.join(q)+t+'/'+b
            if q in ps and q>p:
                tot+=1; same_ps+=ps[p]==ps[q]; same_deal+=dl[p]==dl[q]
print('swapped pairs (all 14 packs):',tot,' same periods:',same_ps,' same deal sizes:',same_deal)
