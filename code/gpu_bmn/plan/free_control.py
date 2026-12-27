"""Control for solve_free: from the full run's classes, which must it find? A class counts as expected when some block reaches
MIN_HAND with a word from the alphabet, the next block is at most FREE_LEN tricks, and every other block is in the alphabet or
is that same word.

Usage: free_control.py FULL_HITS FREE_HITS ALPHABET MIN_HAND FREE_LEN
"""
import collections
import sys

sys.path.insert(0, "gpu_bmn")
sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps  # noqa: E402
from reach_analysis import info  # noqa: E402

T = str.maketrans("QKA", "XXX")
full, free, alpha_path, mh, fl = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
alpha = {tuple(l.split()) for l in open(alpha_path)}


def key(st):
    return min((a.translate(T), b.translate(T)) for a, b in (ps.norm(s) for s in st))


def split(st):
    I = info(st)
    n = len(st)
    ch = [int(I[i][0] != I[i - 1][0]) for i in range(n)]
    j = [i for i in range(n) if min(len(st[i][0]), len(st[i][1])) == 2]
    out = []
    for k, s in enumerate(j):
        e = j[(k + 1) % len(j)]
        idx = [(s + m) % n for m in range(((e - s - 1) % n) + 1)]
        word = ("".join(str(ch[i]) for i in idx), "".join(I[i][1] for i in idx))
        out.append((word, max(min(len(st[i][0]), len(st[i][1])) for i in idx)))
    return out


def expected(st):
    b = split(st)
    for i, (w, hand) in enumerate(b):
        if hand < mh or w not in alpha:
            continue
        nxt = b[(i + 1) % len(b)][0]
        if len(nxt[0]) <= fl and all(x[0] in alpha or x[0] == nxt for x in b):
            return True
    return False


def classes(path):
    out = {}
    for line in open(path):
        for w in line.split():
            if "/" in w:
                x, y = w.split("/")
                st = ps.loop_of((x, y, 0))
                if st:
                    out.setdefault(key(st), st)
    return out


f, r = classes(full), classes(free)
want = {k for k, st in f.items() if expected(st)}
new_words = collections.Counter()
for k, st in r.items():
    for w, _ in split(st):
        if w not in alpha:
            new_words[w] += 1
print(f"full {len(f)}, expected {len(want)}; found {len(r)}; expected found {len(want & set(r))}; MISSING {len(want - set(r))}; beyond the full run {len(set(r) - set(f))}")
print("words outside the given alphabet:", new_words.most_common(12))
