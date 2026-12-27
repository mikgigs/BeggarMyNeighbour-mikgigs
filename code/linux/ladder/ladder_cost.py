"""Real cost of the minimal-hand ladder with the C prefix step.
Waits for the 42-card wildcard run (w42b) to finish, then for one 34-card part (control case, m=5) and three 42-card
parts (m=4: largest, middle, smallest non-empty) measures: C prefix time and count (depth 12 and 14 first; depth 16 only
if the projected count is below 120M prefixes and the disk has room), then minhand_enum5 for at most 15 min per part,
extrapolated from its .progress file."""
import os, sys, re, time, subprocess, shutil
SC = '/tmp/bmn_scratch'
L = f'{SC}/ladder_root'; G = f'{L}/gpu_bmn'; TMP = os.path.expanduser('~/bmn_ladder_tmp'); OUT = f'{L}/cost'
sys.path.insert(0, SC)
os.makedirs(TMP, exist_ok=True); os.makedirs(OUT, exist_ok=True)
LOG = open(f'{OUT}/cost.log', 'a')
def log(s): LOG.write(f'{time.strftime("%H:%M:%S")} {s}\n'); LOG.flush()


def gen(N, pack, S, T, depth, path):
    t = time.time()
    r = subprocess.run([f'{G}/gen_prefixes', str(N), pack, S, T, str(depth), path], capture_output=True, text=True)
    n = sum(1 for _ in open(path)) - 1 if os.path.exists(path) else -1
    return n, time.time() - t, r.stdout.strip()


def gpu(path, hits, limit):
    for f in (hits, hits + '.progress'):
        if os.path.exists(f): os.remove(f)
    t = time.time()
    p = subprocess.Popen([f'{G}/minhand_enum5.exe', path, '20000', hits], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        out, _ = p.communicate(timeout=limit); done = True
    except subprocess.TimeoutExpired:
        p.kill(); out, _ = p.communicate(); done = False
    el = time.time() - t
    prog = open(hits + '.progress').read() if os.path.exists(hits + '.progress') else ''
    m = re.search(r'chunk (\d+) of (\d+)', prog)
    frac = (int(m.group(1)) / int(m.group(2))) if m else (1.0 if done else 0)
    est = el if done else (el / frac if frac > 0 else float('nan'))
    hit = sum(1 for l in open(hits) if l.strip()) if os.path.exists(hits) else 0
    return done, el, frac, est, hit, prog.strip()[:200]


def main():
    log('waiting for the wildcard run (w42b)')
    parts42 = [l.split() for l in open(f'{G}/plan/ladder/42_JJJQQQKKKAAA_m4/parts.txt')]
    parts42 = [p for p in parts42 if set(p[0]) != {'-'}]            # all-blank small hands are empty (Lemma 3)
    pick = [parts42[0], parts42[len(parts42) // 2], parts42[-1]]
    cases = [(34, 'JJJQQQKKKAAA', '--AJ-', 'Q--', None)] + [(42, 'JJJQQQKKKAAA', p[0], p[1], float(p[2])) for p in pick]
    rows = []
    for N, pack, S, T, size in cases:
        name = f'{N}_{S}_{T}'.replace('-', 'b')
        n12, t12, _ = gen(N, pack, S, T, 12, f'{TMP}/{name}_12.pre'); os.remove(f'{TMP}/{name}_12.pre')
        n14, t14, _ = gen(N, pack, S, T, 14, f'{TMP}/{name}_14.pre'); os.remove(f'{TMP}/{name}_14.pre')
        proj16 = n14 * (n14 / max(n12, 1))
        free = shutil.disk_usage(TMP).free
        row = f'{N} {S}/{T}' + (f' ({size:.3g} positions)' if size else '') + f': prefixes depth 12: {n12} ({t12:.1f}s), 14: {n14} ({t14:.1f}s), projected 16: {proj16:.3g}'
        if proj16 > 1.2e8 or free < 30e9:
            row += ' -> depth 16 NOT run (too large for this machine; would need depth 14 or a streaming prefix step)'
            pre = None
            if n14 < 1.2e8:
                pre = f'{TMP}/{name}_14.pre'; gen(N, pack, S, T, 14, pre); row += '; GPU test at depth 14'
        else:
            pre = f'{TMP}/{name}_16.pre'; n16, t16, _ = gen(N, pack, S, T, 16, pre)
            row += f'; depth 16: {n16} prefixes in {t16:.1f}s ({os.path.getsize(pre) / 1e6:.0f} MB)'
        if pre:
            done, el, frac, est, hit, prog = gpu(pre, f'{OUT}/{name}.hits', 900)
            row += f'; GPU {"finished" if done else "stopped after 15 min"}: {el:.0f}s, {100 * frac:.1f}% of the part, full part about {est / 3600:.2f} h, hits {hit}'
            os.remove(pre)
        log(row); rows.append(row)
    # ladder total at 42 m=4, scaled by positions
    tot42 = sum(float(p[2]) for p in parts42)
    shutil.copy(f'{L}/ladder_cost.py', './code/linux/ladder/ladder_cost.py')
    log('all finished')


if __name__ == '__main__':
    main()
