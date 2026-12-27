"""Cut the open complete searches of reduced packs (contribute/TASKS.md) into chunks of about 12 GPU-hours on one
RTX 5070 Ti, and write contribute/chunks.tsv: one line per piece with the exact `subset_enum2` range. A volunteer
claims a whole chunk (column `chunk`); searches shorter than 12 hours are packed together into one chunk.

The speed estimate is GPU-hours = deals x cards x k, with k fitted to the finished searches of
results/brute_exact_20261223/exact_counts.tsv (median per number of court cards). It can be off by a factor of two, so a
chunk takes roughly 6 to 24 hours. Usage: python contribute/make_chunks.py"""
import math, os

HOURS = 12
MAX_SEARCH = 30000                              # GPU-hours: bigger searches are left out (none at present; the largest is about 18,000)
K = {12: 4.8e-14, 9: 9.5e-14, 8: 4.8e-14}      # GPU-hours per deal per card; 8 courts: no measurement yet, 12-court value
OPEN = {                                        # pack -> sizes not yet searched completely
    "JJJJAAAA": range(38, 53, 2), "JJJJKKKK": range(38, 53, 2), "JJJJQQQQ": range(38, 53, 2),
    "KKKKAAAA": range(38, 53, 2), "QQQQAAAA": range(38, 53, 2), "QQQQKKKK": range(38, 53, 2),
    "JJJQQQAAA": [32, 34, 52], "JJJQQQKKK": [32, 42, 44, 52], "JJJKKKAAA": [52], "QQQKKKAAA": [44],
    "JJJJKKKKAAAA": range(32, 53, 2), "JJJJQQQQAAAA": range(36, 53, 2),
    "JJJJQQQQKKKK": [30] + list(range(36, 53, 2)), "QQQQKKKKAAAA": [24, 26, 28, 30] + list(range(34, 53, 2)),
}


def deals(courts, n):
    d = math.factorial(n) // math.factorial(n - len(courts))
    for r in set(courts):
        d //= math.factorial(courts.count(r))
    return d


def main():
    rows, total_h = [], 0.0
    for pack, sizes in OPEN.items():
        for n in sizes:
            d = deals(pack, n)
            h = d * n * K[len(pack)]
            if h > MAX_SEARCH:
                continue
            m = max(1, round(h / HOURS))
            total_h += h
            for i in range(m):
                a, b = d * i // m, d * (i + 1) // m
                rows.append((h, f"{pack}_{n}_part{i + 1:05d}of{m:05d}", pack, n, a, b - a, h / m))
    rows.sort(key=lambda r: (r[0], r[1]))
    acc, k, named = 0.0, 0, []      # pack the pieces in order: a new chunk when 12 hours would be passed
    for r in rows:
        if acc + r[6] > HOURS * 1.25 and acc > 0:
            k, acc = k + 1, 0.0
        acc += r[6]
        named.append((f"C{k:05d}",) + r[1:])
    rows = named
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chunks.tsv")
    with open(out, "w") as f:
        f.write("chunk\tpiece\tcards\tcourts\tstart\tcount\test_gpu_hours\tcommand\n")
        for ch, tag, pack, n, s, c, h in rows:
            f.write(f"{ch}\t{tag}\t{n}\t{pack}\t{s}\t{c}\t{h:.1f}\t./subset_enum2 {n} {pack} 20000 cand_{tag}.txt {s} {c}\n")
    print(f"{k + 1} chunks ({len(rows)} pieces), {total_h:,.0f} GPU-hours in all -> {out}")


if __name__ == "__main__":
    main()
