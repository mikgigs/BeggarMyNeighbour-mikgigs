"""Copy with output in jwords_mall (2026-11-19: longer words, no length cut). Block words cut at m-card hands, m = 3..6, from ALL bank cycles including the 4-court ones (2026-11-18, first step of the
smallest-hand hunt: cycles whose smallest hand is up to 6 cards, as J- was hunted everywhere).

Same encoding as junction_words.py (winner changes, last courts J/Q/H; a block runs from one m-card hand of the smaller
player to the next). One pass over the bank; for every m the words of every cycle that passes through an m-card hand.
Also counts, per m, the cycles whose SMALLEST hand is m, by pack, size and shape (X = Q, K or A).
Outputs: gpu_bmn/plan/jwords_m/jwords{m}_all.txt (word, count), jwords_m/census.txt. Progress every 500,000 cycles.
Usage (project root): python -u gpu_bmn/plan/junction_words_m.py MAXLEN
"""
import collections, json, os, sys, time
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from newfinds import info

MAXLEN = int(sys.argv[1]) if len(sys.argv) > 1 else 80
D = "gpu_bmn/plan/jwords_mall"; os.makedirs(D, exist_ok=True)
HS = (2, 3, 4, 5, 6)   # 2 added: the J- words too
words = {h: collections.Counter() for h in HS}; ncut = collections.Counter()
census = collections.Counter()      # (smallest hand, pack, size, shape, reach)
seen = set(); t0 = time.time(); n = 0
for f in ("gpu_bmn/plan/cycle_bank.jsonl", "gpu_bmn/plan/cycle_bank_inbox.jsonl"):
    for l in open(f):
        j = l.find('"key": "')
        if j < 0:
            continue
        k = l[j + 8:l.index('"', j + 8)]
        if k in seen:
            continue
        seen.add(k); n += 1
        if n % 500000 == 0:
            print(f"{time.strftime('%H:%M')} {n:,} cycles, {time.time() - t0:.0f} s", flush=True)
        a, b = k.split("/")
        st = ps.loop_of((a, b, 0))
        if not st:
            continue
        sm = [min(len(x), len(y)) for x, y, p in st]
        lo = min(sm)
        if lo <= 6:
            e = json.loads(l)
            shapes = {"".join("X" if c in "QKA" else c for c in (x if len(x) == lo else y))
                      for (x, y, p), s in zip(st, sm) if s == lo}
            for sh in shapes:
                census[(lo, e["pack"], len(k) - 1, sh, e.get("reach") or "?")] += 1
        hs = [h for h in HS if h in sm]
        if not hs:
            continue
        I = info(st); L = len(st)
        ch = [int(I[i][0] != I[i - 1][0]) for i in range(L)]
        for h in hs:
            cut = [i for i in range(L) if sm[i] == h]
            ncut[h] += 1
            for m, s in enumerate(cut):
                e2 = cut[(m + 1) % len(cut)]
                idx = [(s + q) % L for q in range((e2 - s - 1) % L + 1)]
                if len(idx) <= MAXLEN:
                    words[h][("".join(str(ch[i]) for i in idx), "".join(I[i][1] for i in idx))] += 1
for h in HS:
    with open(f"{D}/jwords{h}_all.txt", "w", newline="\n") as fo:
        fo.write("".join(f"{a} {b} {c}\n" for (a, b), c in sorted(words[h].items(), key=lambda x: (-x[1], x[0]))))
    print(f"m={h}: {ncut[h]:,} cycles pass through an {h}-card hand, {len(words[h]):,} distinct words up to {MAXLEN} tricks",
          flush=True)
with open(f"{D}/census.txt", "w", newline="\n") as fo:
    fo.write("# smallest_hand pack size shape reach cycles\n")
    for (lo, pk, z, sh, r), c in sorted(census.items()):
        fo.write(f"{lo} {pk} {z} {sh} {r} {c}\n")
print(f"done: {n:,} distinct cycles in {time.time() - t0:.0f} s", flush=True)
