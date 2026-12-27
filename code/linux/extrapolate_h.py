"""Growth vectors: a cycle program seen at sizes n1 < n2 gives, at matching junction positions (same court sequence in
both hands), a vector v = runs(n2) - runs(n1) over all blank runs of both hands. Apply it again (n2 + k*s) and backwards
(n1 - k*s), also half and double steps, play every result, keep loops, rewind the most even ones to equal deals.

Usage: python3 extrapolate.py WORDS.json PACK_LABEL_PREFIX OUT_PREFIX [KMAX]
   e.g. python3 extrapolate.py words/full.json 3_JQKA extra/c3
Writes OUT_PREFIX_loops.txt (position, size, tricks, closest hand, same program?) and OUT_PREFIX_deals_N.txt."""
import sys, json, re, ast, collections, os
from multiprocessing import Pool
sys.path.insert(0, "./gpu_bmn")
import process_skeleton as ps
from cycles import cycle_of, canon, trick
from words_reduced import analyse

def runs(h):
    parts = re.split(r"([JQKA])", h)
    return [len(parts[i]) for i in range(0, len(parts), 2)], parts[1::2]

def build(rs, cs):
    return "".join("-" * rs[i] + (cs[i] if i < len(cs) else "") for i in range(len(rs)))

def junctions(r):
    a, b, m = ast.literal_eval(r["key"])
    c = cycle_of(f"{a}/{b}" if m == 0 else f"{b}/{a}")
    return [((x, y) if mm == 0 else (y, x)) for x, y, mm in c if min(len(x), len(y)) == r["smallest"]]

def play_loop(st, maxt=4000):
    seen = {}; seq = []
    while st is not None and st not in seen:
        seen[st] = len(seq); seq.append(st)
        if len(seq) > maxt: return None
        st = trick(*st)
    return None if st is None else seq[seen[st]:]

HM = lambda cs: [c.replace("K", "H").replace("A", "H") for c in cs]

def ka_variants(A, B):
    """Every placement of the same Kings and Aces over the K/A slots of both hands."""
    import itertools
    s = A + B; slots = [i for i, c in enumerate(s) if c in "KA"]; nk = sum(c == "K" for c in s)
    for ks in itertools.combinations(slots, nk):
        t = list(s)
        for i in slots: t[i] = "K" if i in ks else "A"
        t = "".join(t); yield t[:len(A)], t[len(A):]

def job(args):
    (x1, y1), (x2, y2), kmax = args
    (ra1, ca), (rb1, cb) = runs(x1), runs(y1)
    (ra2, ca2), (rb2, cb2) = runs(x2), runs(y2)
    if HM(ca) != HM(ca2) or HM(cb) != HM(cb2): return []
    va = [b - a for a, b in zip(ra1, ra2)]; vb = [b - a for a, b in zip(rb1, rb2)]
    out = []
    vecs = [(1, va, vb)]
    if all(v % 2 == 0 for v in va + vb): vecs.append((0.5, [v // 2 for v in va], [v // 2 for v in vb]))
    for scale, wa, wb in vecs:
        for k in list(range(1, kmax + 1)) + list(range(-kmax, 0)):
            base_a, base_b = (ra2, rb2) if k > 0 else (ra1, rb1)
            na = [r + k * v for r, v in zip(base_a, wa)]; nb = [r + k * v for r, v in zip(base_b, wb)]
            if min(na + nb) < 0: continue
            A0, B0 = build(na, ca2 if k > 0 else ca), build(nb, cb2 if k > 0 else cb)
            if len(A0) < 2 or len(B0) < 2: continue
            for A, B in ka_variants(A0, B0):
                c = play_loop((A, B, 0))
                if c:
                    out.append((A, B, len(A) + len(B), len(c), max(min(len(p), len(q)) for p, q, _ in c), str(canon(c))))
    return out

def rew(args):
    pos, half = args
    c = cycle_of(pos, 200000)
    deals, complete = ps.rewind(c, half, 30)
    return [d[:half] + "/" + d[half:] for d in deals if cycle_of(d[:half] + "/" + d[half:], 200000)], complete

if __name__ == "__main__":
    W, pref, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    kmax = int(sys.argv[4]) if len(sys.argv) > 4 else 3
    os.makedirs(os.path.dirname(outp) or ".", exist_ok=True)
    R = json.load(open(W))
    fam = collections.defaultdict(dict)
    for lab, v in R.items():
        if not lab.startswith(pref): continue
        for r in v: fam[r["program"].replace("K", "H").replace("A", "H")].setdefault(r["n"], r)
    known = {r["key"] for lab, v in R.items() if lab.startswith(pref) for r in v}
    jobs = []
    for prog, d in fam.items():
        ns = sorted(d)
        for i in range(len(ns)):
            for j in range(i + 1, len(ns)):
                J1, J2 = junctions(d[ns[i]]), junctions(d[ns[j]])
                for p in J1:
                    for q in J2: jobs.append((p, q, kmax))
    print(len([p for p in fam if len(fam[p]) > 1]), "programs at 2+ sizes,", len(jobs), "junction pairs", flush=True)
    loops = {}
    with Pool(int(os.environ.get("NPROC", "8"))) as pool:
        for res in pool.imap_unordered(job, jobs, chunksize=16):
            for A, B, n, T, cl, key in res:
                if key not in known: loops.setdefault(key, (A, B, n, T, cl))
        by = collections.defaultdict(list)
        for key, (A, B, n, T, cl) in loops.items(): by[n].append((cl, T, A, B))
        with open(outp + "_loops.txt", "w") as f:
            for n in sorted(by):
                for cl, T, A, B in sorted(by[n], reverse=True): f.write(f"{A}/{B} {n} {T} {cl}\n")
        print("new loops by size (count, best closest hand):", {n: (len(v), max(x[0] for x in v)) for n, v in sorted(by.items())}, flush=True)
        for n in sorted(by):
            if n % 2: continue
            half = n // 2
            cand = [f"{A}/{B}" for cl, T, A, B in sorted(by[n], reverse=True) if cl >= half - 9][:80]
            if not cand: continue
            deals = set(); cut = 0
            for good, complete in pool.imap_unordered(rew, [(p, half) for p in cand]):
                deals.update(good); cut += not complete
            print(f"  n={n}: rewound {len(cand)} new loops (cut short {cut}): EQUAL DEALS {len(deals)}", flush=True)
            if deals: open(f"{outp}_deals_{n}.txt", "w").write("".join(d + "\n" for d in sorted(deals)))
