"""Rewind every closure-new cycle to equal deals; compare with deck lists. Resumable; progress to stdout."""
import json, sys, os, time, gzip
sys.path.insert(0,'./code/gpu_bmn')
import process_skeleton as ps
OUT='rewind_results.jsonl'
done=set()
if os.path.exists(OUT):
    for l in open(OUT): done.add(json.loads(l)['label']+str(json.loads(l)['canon']))
N=[json.loads(l) for l in open('closure_new_cycles.jsonl')]
order=['full:4_JQKA_52','full:4_JQKA_38','full:4_JQKA_42','full:4_JQKA_44','full:4_JQKA_36']
fo=open(OUT,'a')
for lab in order:
    n=int(lab.split('_')[-1]); half=n//2
    known=set()
    for l in gzip.open(f'./results/decks/c4_n{n}.txt.gz','rt'):
        if not l.startswith('#'):
            f=l.split()
            if len(f)>3: known.add(f[3].replace('/',''))
    pat=set()
    for l in open('./results/INFINITE_PATTERNS_JACK_ONLY.txt'):
        f=l.split()
        if len(f)>=4 and f[0]=='4' and f[1]==str(n): pat.add(f[3].replace('/',''))
    if n==52:
        known |= set(l.strip().replace('/','') for l in open('./results/standard_pack/deals_52_all.txt') if '/' in l)
    todo=[x for x in N if x['label']==lab and lab+str(x['canon']) not in done]
    t0=time.time(); tot_deals=newd=reach=0
    print(f'{lab}: {len(todo)} cycles to rewind, {len(known)} known deals loaded',flush=True)
    for i,x in enumerate(todo):
        a,b=x['canon']; st=ps.loop_of((a,b,0))
        dl,complete=ps.rewind(st,half,60)
        new=sorted(d for d in dl-known if ''.join('H' if c in 'QKA' else c for c in d) not in pat)
        tot_deals+=len(dl); newd+=len(new); reach+=bool(dl)
        fo.write(json.dumps({'label':lab,'canon':x['canon'],'T':len(st),'deals':len(dl),'complete':complete,'new_deals':new,'in_list_or_pattern':len(dl)-len(new)})+'\n'); fo.flush()
        if (i+1)%250==0 or i+1==len(todo):
            el=time.time()-t0
            print(f'  {i+1}/{len(todo)} rewound, reachable {reach}, equal deals {tot_deals}, NOT in lists {newd}, {el:.0f}s, ETA {el/(i+1)*(len(todo)-i-1):.0f}s',flush=True)
print('all done',flush=True)
