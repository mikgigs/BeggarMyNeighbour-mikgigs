"""Block words cut at 3-card hands (for solve_junction_r), from bank cycles of the reduced and 3-court packs (2026-11-17).
Same encoding as newfinds.words (winner changes, last courts J/Q/H), cut where the smaller hand has exactly H cards.
Usage (project root): python -u gpu_bmn/plan/junction_words.py H MAXLEN OUT"""
import json, sys
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from newfinds import info
H, MAXLEN, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
words = {}; ncyc = 0
for f in ("gpu_bmn/plan/cycle_bank.jsonl", "gpu_bmn/plan/cycle_bank_inbox.jsonl"):
    for l in open(f):
        if '"AAAAJJJJKKKKQQQQ"' in l:      # 8 million 4-court cycles: left out (no 4-court gaps from 24 up)
            continue
        j = l.find('"key": "'); k = l[j + 8:l.index('"', j + 8)]
        a, b = k.split("/")
        if min(len(a), len(b)) > H + 30:
            pass
        st = ps.loop_of((a, b, 0))
        if not st:
            continue
        cut = [i for i in range(len(st)) if min(len(st[i][0]), len(st[i][1])) == H]
        if not cut:
            continue
        ncyc += 1; I = info(st); n = len(st)
        ch = [int(I[i][0] != I[i - 1][0]) for i in range(n)]
        for m, s in enumerate(cut):
            e = cut[(m + 1) % len(cut)]
            idx = [(s + q) % n for q in range(((e - s - 1) % n) + 1)]
            w = ("".join(str(ch[i]) for i in idx), "".join(I[i][1] for i in idx))
            if len(w[0]) <= MAXLEN:
                words[w] = words.get(w, 0) + 1
open(OUT, "w").write("".join(f"{a} {b}\n" for (a, b), c in sorted(words.items(), key=lambda x: (-x[1], x[0]))))
print(f"{ncyc} cycles with a {H}-card hand, {len(words)} distinct words up to {MAXLEN} tricks -> {OUT}")
