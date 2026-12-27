"""Extended alphabet: known words plus every word one change away: a winner change flipped, a last court replaced, a trick removed or added."""
base=set(tuple(l.split()) for l in open("gpu_bmn/alphabet_52.txt"))|set(tuple(l.split()) for l in open("gpu_bmn/plan/t4_new_words.txt"))
out=set(base)
R="JQH"
for c,k in base:
    n=len(c)
    for i in range(1,n):
        out.add((c[:i]+("0" if c[i]=="1" else "1")+c[i+1:],k))
    for i in range(n):
        for r in R:
            out.add((c,k[:i]+r+k[i+1:]))
    for i in range(1,n):
        out.add((c[:i]+c[i+1:],k[:i]+k[i+1:]))
    for i in range(1,n+1):
        for b in "01":
            for r in R:
                out.add((c[:i]+b+c[i:],k[:i]+r+k[i:]))
out={w for w in out if len(w[0])>=2 and w[0][0]=="1"}
open("gpu_bmn/plan/t6_alphabet.txt","w",newline="\n").write("".join(f"{a} {b}\n" for a,b in sorted(out)))
print("base",len(base),"alphabet",len(out),"longest",max(len(w[0]) for w in out))
