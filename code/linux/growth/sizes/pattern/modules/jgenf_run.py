"""Front-mode Jack-closing generator over all known fronts (modules/split.tsv), every size; G games per front.
Output jgenf_out/n<N>.txt (state, generated bigger hand); progress per size in jgenf_out/LOG.txt."""
import subprocess, collections, time, os, sys
G = sys.argv[1] if len(sys.argv) > 1 else '30000'
os.makedirs('jgenf_out', exist_ok=True)
def log(s):
    s = time.strftime('%H:%M:%S ') + s; print(s, flush=True); open('jgenf_out/LOG.txt', 'a').write(s + '\n')
F = collections.defaultdict(set)
for l in open('modules/split.tsv'):
    n, r, f, e = l.rstrip('\n').split('\t'); F[int(n)].add(f)
log(f'fronts by size {dict(sorted((n, len(v)) for n, v in F.items()))}; {G} games per front')
t0 = time.time()
for n in sorted(F, reverse=True):
    fr = sorted(F[n]); out = open(f'jgenf_out/n{n}.txt', 'w')
    P = [subprocess.Popen(['nice', '-n', '10', './jgenf', G, str(n * 100 + i), '20000', str(n)], stdin=subprocess.PIPE,
                          stdout=out, stderr=subprocess.PIPE, text=True) for i in range(8)]
    for i, p in enumerate(P): p.stdin.write(''.join(f + '\n' for f in fr[i::8])); p.stdin.close()
    tot = [0, 0]
    for p in P:
        x = p.stderr.read().split(); p.wait(); tot[0] += int(x[5]); tot[1] += int(x[8])
    out.close(); log(f'n={n}: {len(fr)} fronts, cards all fixed {tot[0]}, still running {tot[1]}; {(time.time() - t0) / 60:.1f} min')
