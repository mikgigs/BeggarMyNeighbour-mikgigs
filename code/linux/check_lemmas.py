"""Check Lemmas 1-4 (linux/LEMMAS.md) on every known cycle position (full + reduced packs), and the 1-card case of
Lemma 3 exhaustively: from ANY position where one hand has 1 card and the other leads, the game ends.
Usage: NPROC=8 python3 check_lemmas.py"""
import json, ast, os, collections, itertools
from multiprocessing import Pool
from cycles import cycle_of, trick
def chk(key):
    a, b, m = ast.literal_eval(key); c = cycle_of(f"{a}/{b}" if m == 0 else f"{b}/{a}", 200000)
    bad = collections.Counter()
    for x, y, mv in c:
        for h in (x, y):
            if not any(ch in "JQKA" for ch in h): bad["all-blank hand"] += 1
            if len(h) == 1: bad["1-card hand"] += 1
            if len(h) == 2 and h != "J-": bad["2-card hand not J-"] += 1
            ok = any(h.endswith(t) for t in ("J-", "Q--", "K---", "A----")) or (set(h) == {"-"} and len(h) <= 3) or h in ("-", "--", "---")
            if not ok: bad["pile-tail broken"] += 1
    courts = set(ch for ch in a + b if ch in "JQKA")
    sm = min(min(len(x), len(y)) for x, y, _ in c)
    smh = sorted({(x if len(x) == sm else y) for x, y, _ in c if min(len(x), len(y)) == sm})
    return bad, "".join(sorted(courts)), sm, smh
if __name__ == "__main__":
    keys = []
    for f in ("words/full.json", "words/reduced_all.json"):
        for v in json.load(open(f)).values(): keys += [r["key"] for r in v]
    tot = collections.Counter(); noJ = collections.Counter(); noJQ = collections.Counter()
    with Pool(int(os.environ.get("NPROC", "8"))) as p:
        for bad, cs, sm, smh in p.imap_unordered(chk, keys, chunksize=16):
            tot.update(bad)
            if "J" not in cs: noJ[(sm, tuple(smh))] += 1
            if "J" not in cs and "Q" not in cs: noJQ[(sm, tuple(smh))] += 1
    print(len(keys), "cycles; violations:", dict(tot) or "none")
    print("packs without J: (smallest hand, small hands) ->", dict(collections.Counter(k[0] for k in noJ.elements())), sorted({h for k in noJ for h in k[1] if k[0] == 3}))
    print("packs without J,Q: smallest hand ->", dict(collections.Counter(k[0] for k in noJQ.elements())), sorted({h for k in noJQ for h in k[1] if k[0] == 4}))
    # exhaustive 1-card check: 1-card hand X (any card), other hand any string up to length 9 over -JQKA, other leads
    ends = 0; total = 0
    for X in "-JQKA":
        for L in range(1, 10):
            for t in itertools.product("-JQKA", repeat=L):
                total += 1; st = ("".join(t), X, 0); k = 0
                while st and k < 3: st = trick(*st); k += 1
                if st is None or min(len(st[0]), len(st[1])) == 0: ends += 1
                else: print("1-card hand survives:", "".join(t), X); break
    print(f"1-card hand, other hand leads (all hands up to 9 cards over -JQKA): {ends}/{total} end within 3 tricks")
