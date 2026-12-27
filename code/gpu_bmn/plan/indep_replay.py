"""Independent replay of every published infinite deal, written from the rules only (no project code; same rules as the
independent checker indep_check.py, 2026-11-10: every deck checked before arXiv). J,Q,K,A pay 1,2,3,4; the first hand leads; cards
are played from the left of each hand; the winner of a trick adds the pile (in order played) to the bottom of their hand and
leads next. A deal is infinite when a position at the start of a trick repeats.
Control: for every 100th deal, one random shuffle of the same cards is played too; those must (almost) all end.
Input lines: the deal is the first field containing '/'. Chunks of 100k deals, one result file each in OUTDIR (a chunk with a
result file is skipped on restart); progress line every 60 s; summary of all chunks at the end.
Usage, from the project root: indep_replay.py OUTDIR PROCS FILE..."""
import glob, os, random, sys, time
from collections import deque
from multiprocessing import Pool

PAY = {"J": 1, "Q": 2, "K": 3, "A": 4}
CHUNK, MAX_TRICKS = 100000, 200000


def play(a, b):
    h = [deque(a), deque(b)]
    p, seen, tricks = 0, set(), 0
    while True:
        st = ("".join(h[0]), "".join(h[1]), p)
        if st in seen:
            return "infinite"
        seen.add(st)
        pile, owe, last = [], 0, None
        while True:  # one trick
            if not h[p]:
                return "ends"
            c = h[p].popleft()
            pile.append(c)
            if c in PAY:
                owe, last, p = PAY[c], p, 1 - p
            elif owe:
                owe -= 1
                if owe == 0:
                    break
            else:
                p = 1 - p
        h[last].extend(pile)
        p = last
        tricks += 1
        if tricks > MAX_TRICKS:
            return "undecided"


def run_chunk(job):
    out, deals = job
    rnd = random.Random(out)
    res, ctl, bad = {}, {}, []
    for i, (src, d) in enumerate(deals):
        a, b = d.split("/")
        r = play(a, b)
        res[r] = res.get(r, 0) + 1
        if r != "infinite":
            bad.append(f"{r} {d} {src}")
        if i % 100 == 0:
            cards = list(a + b)
            rnd.shuffle(cards)
            c = play("".join(cards[:len(a)]), "".join(cards[len(a):]))
            ctl[c] = ctl.get(c, 0) + 1
    with open(out + ".tmp", "w") as f:
        f.write(f"deals {len(deals)} infinite {res.get('infinite', 0)} ends {res.get('ends', 0)} "
                f"undecided {res.get('undecided', 0)} | control_ends {ctl.get('ends', 0)} control_infinite {ctl.get('infinite', 0)} "
                f"control_undecided {ctl.get('undecided', 0)}\n")
        f.write("".join(l + "\n" for l in bad))
    os.replace(out + ".tmp", out)
    return len(deals)


def main():
    outdir, procs, files = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    os.makedirs(outdir, exist_ok=True)
    deals = []
    for fn in files:
        for l in open(fn):
            if l.startswith("#"):
                continue
            d = next((w for w in l.split() if "/" in w), None)
            if d:
                deals.append((os.path.basename(fn), d))
    jobs = [(os.path.join(outdir, f"chunk_{k:04d}.txt"), deals[i:i + CHUNK]) for k, i in enumerate(range(0, len(deals), CHUNK))]
    todo = [j for j in jobs if not os.path.exists(j[0])]
    print(f"{time.strftime('%H:%M:%S')} {len(deals):,} deals from {len(files)} files, {len(set(d for _, d in deals)):,} distinct; "
          f"{len(jobs)} chunks, {len(todo)} to do, {procs} processes", flush=True)
    t0, last, done = time.time(), time.time(), 0
    with Pool(procs) as pool:
        for n in pool.imap_unordered(run_chunk, todo):
            done += n
            if time.time() - last >= 60:
                last = time.time()
                rate = done / (last - t0)
                left = sum(len(j[1]) for j in todo) - done
                print(f"{time.strftime('%H:%M:%S')} {done:,} deals replayed, {rate:,.0f}/s, about {left / rate / 60:.0f} min left", flush=True)
    tot = {}
    for fn in sorted(glob.glob(os.path.join(outdir, "chunk_*.txt"))):
        w = [x for x in open(fn).readline().split() if x != "|"]
        for k, v in zip(w[0::2], w[1::2]):
            if v.isdigit():
                tot[k] = tot.get(k, 0) + int(v)
    print(f"{time.strftime('%H:%M:%S')} summary: {tot}; {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
