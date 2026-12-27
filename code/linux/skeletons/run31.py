"""31-family frames on the GPU, then classification and rewinds; results copied to code/linux/skeletons/.
Frame: leader hand = X + T (T fixed end block), other hand O (small junction hand), X = every arrangement of the rest."""
import sys, os, glob, subprocess, time, collections, shutil
SC = '/tmp/bmn_scratch'
REPO = './'
sys.path.insert(0, SC); sys.path.insert(0, f'{REPO}/code/gpu_bmn')
import process_skeleton as ps

FRAMES = [('K---------A----K---', 'KA-J-'), ('K---------A----K---', 'KQ-J-'), ('K---------A----K---', 'KK-J-'),
          ('K---------Q----K---', '-KA-J-'), ('K---------Q----K---', '-KQ-J-'), ('K---------Q----K---', '-KK-J-')]
LOG = open(f'{SC}/f31/run31.log', 'a')
def log(s):
    LOG.write(f'{time.strftime("%H:%M:%S")} {s}\n'); LOG.flush()
key = lambda st: min(((a, b) if p == 0 else (b, a)) for a, b, p in st)


def main():
    cen = set()
    for l in open(f'{REPO}/results/standard_pack/deals_52_all.txt'):
        d = l.strip().replace('/', '')
        if d: cen.add(key(ps.loop_of((d[:26], d[26:], 0))))
    known52 = {l.strip().replace('/', '') for l in open(f'{REPO}/results/standard_pack/deals_52_all.txt') if '/' in l}
    lines = []; allnew = {}
    for i, (T, O) in enumerate(FRAMES):
        used = collections.Counter(T + O)
        cnt = [36 - used['-'], 4 - used['J'], 4 - used['Q'], 4 - used['K'], 4 - used['A']]
        d = f'{SC}/f31/frame{i}'; os.makedirs(d, exist_ok=True)
        log(f'frame {i}: X + {T} / {O}, X counts -JQKA {cnt}')
        subprocess.run([f'{SC}/perm/frame_enum_gpu', '', T, O] + [str(c) for c in cnt] + ['30000', '8000', 'g'],
                       cwd=d, stderr=open(f'{d}/run.log', 'w'))
        cands = []
        for f in glob.glob(f'{d}/g.*.cand'):
            cands += [x.strip() for x in open(f) if x.strip()]
        cyc = collections.Counter(); bad = 0
        for x in cands:
            st = ps.loop_of((x + T, O, 0))
            if not st: bad += 1; continue
            cyc[key(st)] += 1
        new = [c for c in cyc if c not in cen]
        for c in new: allnew[c] = (T, O)
        line = (f'frame {i} (end {T}, small hand {O}): chunks {len(glob.glob(d + "/g.*.done"))}, candidates {len(cands)} '
                f'(not infinite {bad}), cycles {len(cyc)}, in the census {len(cyc) - len(new)}, NOT in the census {len(new)}')
        lines.append(line); log(line)
    reach = 0; newdeals = 0; cut = 0
    with open(f'{SC}/f31/new_cycles.txt', 'w') as fc, open(f'{SC}/f31/deals.txt', 'w') as fd:
        for c in allnew:
            st = ps.loop_of((c[0], c[1], 0)); fc.write(f'{c[0]}/{c[1]} {len(st)}\n')
            dl, comp = ps.rewind(st, 26, 120); cut += not comp
            if dl:
                reach += 1
                for dd in sorted(dl):
                    tag = 'known' if dd in known52 else 'NEW'; newdeals += tag == 'NEW'
                    fd.write(f'{c[0]}/{c[1]} {dd[:26]}/{dd[26:]} {tag}\n')
    log(f'rewinds: {len(allnew)} cycles not in the census, cut {cut}, reachable {reach}, NEW standard deals {newdeals}')
    files = []
    if allnew:
        shutil.copy(f'{SC}/f31/new_cycles.txt', f'{REPO}/code/linux/skeletons/frame31_cycles_not_in_census.txt')
        files.append('code/linux/skeletons/frame31_cycles_not_in_census.txt')
    if newdeals:
        shutil.copy(f'{SC}/f31/deals.txt', f'{REPO}/code/linux/skeletons/frame31_DEALS.txt')
        files.append('code/linux/skeletons/frame31_DEALS.txt')
    shutil.copy(f'{SC}/f31/run31.py', f'{REPO}/code/linux/skeletons/run31.py'); files.append('code/linux/skeletons/run31.py')
    shutil.copy(f'{SC}/perm/frame_enum_gpu.cu', f'{REPO}/code/linux/skeletons/frame_enum_gpu.cu'); files.append('code/linux/skeletons/frame_enum_gpu.cu')
    log('all finished')


if __name__ == '__main__':
    main()
