"""Seed census: cycles that do not grow out of a smaller cycle (no single blank can be removed from the smallest
position leaving a position on a cycle). CPU, minutes. Output gpu_bmn/plan/seed_census.txt (and .jsonl of seeds).
Sets: 2 courts = all bank cycles of the pack; 3 courts = all cycles of the 3-court closure (closure_c3_24_52);
4 courts = random sample from the bank. Per set and size: cycles, seeds, and seeds vs non-seeds by smallest hand,
period, closest approach, reachability.
Usage (project root): python -u gpu_bmn/plan/seed_census.py [SAMPLE4] [THREADS]
"""
import collections, glob, json, multiprocessing, os, random, sys
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
from family_windows import cycle_from
from atlas import step


def info(key):
    a, b = key.split("/")
    st = [(a, b)]; x = step(a, b)
    while x is not None and x != (a, b) and len(st) < 200000:
        st.append(x); x = step(*x)
    sm = [min(len(p), len(q)) for p, q in st]
    seed = True
    for side, h in ((0, a), (1, b)):
        for i, c in enumerate(h):
            if c == "-" and len(h) > 1:
                hh = h[:i] + h[i + 1:]
                if cycle_from((hh, b) if side == 0 else (a, hh)):
                    seed = False; break
        if not seed:
            break
    return key, len(a) + len(b), len(st), min(sm), max(sm), seed


def main():
    s4 = int(sys.argv[1]) if len(sys.argv) > 1 else 30000; threads = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    reach = {}; sets = collections.defaultdict(list)
    four = []
    for l in open("gpu_bmn/plan/cycle_bank.jsonl"):
        if '"pack": "AAJJKKQQ"' in l:
            e = json.loads(l); sets["2 courts"].append(e["key"]); reach[e["key"]] = e["reach"]
        elif '"pack": "AAAAJJJJKKKKQQQQ"' in l:
            four.append(l)
    for f in glob.glob("gpu_bmn/plan/closure_c3_24_52/level_*.txt"):
        sets["3 courts"] += [x.strip() for x in open(f) if x.strip()]
    random.seed(21)
    for l in random.sample(four, min(s4, len(four))):
        e = json.loads(l); sets["4 courts"].append(e["key"]); reach[e["key"]] = e["reach"]
    del four
    out = open("gpu_bmn/plan/seed_census.txt", "w"); fo = open("gpu_bmn/plan/seed_census_seeds.jsonl", "w")
    say = lambda s: (print(s, flush=True), out.write(s + "\n"))
    with multiprocessing.Pool(threads) as pool:
        for name in ("2 courts", "3 courts", "4 courts"):
            rows = list(pool.imap_unordered(info, sorted(set(sets[name])), chunksize=16))
            by = collections.defaultdict(lambda: [0, 0])
            feat = {True: collections.Counter(), False: collections.Counter()}
            for key, n, T, mn, mx, seed in rows:
                by[n][0] += 1; by[n][1] += seed
                f = feat[seed]; f["cycles"] += 1; f["balanced"] += mn >= 3; f["odd"] += n % 2
                f["reach_yes"] += reach.get(key) == "yes"; f["gap"] += n // 2 - mx; f["T"] += T
                if seed:
                    fo.write(json.dumps(dict(set=name, key=key, n=n, tricks=T, smallest=mn, closest=mx, reach=reach.get(key))) + "\n")
            say(f"\n{name}: {len(rows)} cycles, {feat[True]['cycles']} seeds")
            say("  size: cycles / seeds  " + "  ".join(f"{n}:{v[0]}/{v[1]}" for n, v in sorted(by.items())))
            for s in (True, False):
                f = feat[s]; c = max(f["cycles"], 1)
                say(f"  {'seeds    ' if s else 'non-seeds'}: balanced (smallest >= 3) {100 * f['balanced'] / c:.0f}%, odd size {100 * f['odd'] / c:.0f}%, "
                    f"reachable {100 * f['reach_yes'] / c:.0f}%, mean distance from even {f['gap'] / c:.1f}, mean tricks {f['T'] / c:.0f}")


if __name__ == "__main__":
    main()
