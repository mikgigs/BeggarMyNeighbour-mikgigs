src=open('../../../../../code/linux/segments/pooling/indep.py').read().split('bad=0')[0];exec(src)
def loop(a,b):
    h=[list(a),list(b)];p=0;S=set()
    while True:
        k=(''.join(h[p]),''.join(h[1-p]))
        if k in S:return S if k==(a,b) else None
        S.add(k);r=play(h,p)
        if r is None:return None
        h,p=r
ok=bad=0
for l in open('rd'):
    if l[0]=='#':k=l.split()[2];cy=loop(*k.split('/'));cs=sorted(k.replace('/',''));continue
    a,b=l.split()[0].split('/');h=[list(a),list(b)];p=0;n=0;g=len(a)==len(b) and sorted(a+b)==cs
    while g and (''.join(h[p]),''.join(h[1-p])) not in cy:
        r=play(h,p);n+=1
        if r is None or n>3000:g=False;break
        h,p=r
    ok+=g;bad+=not g
o=sum(loop(*l.split()[0].split('/')) is not None for l in open('nr'))
print('deals',ok,'bad',bad,'cycles returning',o)
