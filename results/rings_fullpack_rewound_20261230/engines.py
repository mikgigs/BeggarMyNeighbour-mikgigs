import collections,glob,gzip
bad=[]
lab={l.split()[0]:l.split()[1] for l in open('fu.lab')};sk=collections.defaultdict(collections.Counter)
for f in glob.glob('pic/a.0?.sp'):
    for l in open(f):
        w=l.split()
        if w[1] in lab:sk[w[4]][lab[w[1]]]+=1
        else:bad.append(w[1])
fr={}
import glob as g
C='/home/mgeorgie/beggarmypython/code/linux/segments/crossing/'
for l in list(gzip.open(C+'frames_known_skeletons.tsv.gz','rt'))+list(open(C+'frames_new.tsv')):
    w=l.rstrip('\n').split('\t')
    if len(w)>=2:fr[w[0]]=w[1]
print('not in list',len(bad),bad[:2]);print('skeletons rewound',len(sk),'mixed',sum(len(v)>1 for v in sk.values()),'frame known',sum(s in fr for s in sk))
R=collections.defaultdict(lambda:[0,0,0,0])
def eng(f):
    st,ps=f.split(' ',1);p=ps.split(' + ');e=max(p,key=lambda x:(len(x),x));return st,len(p),e
miss=[s for s in sk if s not in fr]
for s,v in sk.items():
    if s not in fr:continue
    a=R[eng(fr[s])];ok='yes' in v;a[0 if ok else 1]+=1;a[2 if ok else 3]+=sum(v.values())
print('short hand, pieces, largest piece | reached sk, unreached sk, reached cyc, unreached cyc')
X=sorted(R.items(),key=lambda t:(-t[1][0],-t[1][1]))
for k,v in X[:16]:print(k,v)
print('engines with a reached skeleton',sum(v[0]>0 for v in R.values()),'of',len(R));print('largest unreached:');[print(k,v) for k,v in sorted(R.items(),key=lambda t:-t[1][1]) if v[0]==0][:0]
for k,v in sorted(((k,v) for k,v in R.items() if v[0]==0),key=lambda t:-t[1][3])[:6]:print(k,v)
open('pic/missfr','w').write('\n'.join(miss)+'\n')
