import itertools, sys, struct
d, T, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
KMAX=10; AL='-JC'; P3=[3**k for k in range(KMAX+1)]; off={1:0}
for k in range(2,KMAX+1): off[k]=off[k-1]+P3[k-1]
raw=open(d+'/kcnt_any.bin','rb').read(); N=len(raw)//8; C=struct.unpack(f'{N}Q',raw)
def code(w):
    c=0
    for ch in w: c=c*3+AL.index(ch)
    return c
def cnt(w): return C[off[len(w)]+code(w)] if w else sum(C[off[1]+i] for i in range(3))
keep=[]; low=[]
for k in range(2,KMAX+1):
    for t in itertools.product(AL,repeat=k):
        w=''.join(t)
        if cnt(w)==0 and cnt(w[:-1])>0 and cnt(w[1:])>0:
            mid=cnt(w[1:-1]); E=cnt(w[:-1])*cnt(w[1:])/mid if mid else 0
            (keep if E>=T else low).append((w,E))
late=['--CCCC--','--CCCCJ---','CCCC--J--C','CCCCJ--C--','--CCCCJ--J']
allE=dict(keep+low)
print(f'T={T:g}: keep {len(keep)}, drop {len(low)}; expected counts of the late patterns:', ', '.join(f'{w}:{allE.get(w,-1):.0f}' for w in late))
if out!='-':
    with open(out,'w') as f:
        f.write(f'/* never-occurring {{-,J,C}} words (<= 10) with expected count >= {T:g}, from {d} (kcount.c) */\n')
        f.write('static const char *KPAT_ANY[] = {' + ','.join('"%s"'%w for w,E in keep) + '};\n')
