"""Cycle bank: every cycle we have on disk, reachable or not, in one file (gpu_bmn/plan/cycle_bank.jsonl).

One line per cycle: pack (sorted courts), n, key (smallest position, leader's hand first, "leader/other"), tricks,
smallest and closest hand, reach ("yes" = an equal deal leads in, "no" = rewind complete without an equal deal,
"odd" = odd size, no equal deals, "unknown"), sources.
Tools add cycles with cycle_bank.add(pack, key, source, reach=None) -> appended to cycle_bank_inbox.jsonl; the next
build merges the inbox. Build (project root): python -u gpu_bmn/plan/cycle_bank.py [THREADS]
Resumable: the master file is replayed in chunks cached in gpu_bmn/plan/cycle_bank_cache/.
"""
import collections, glob, json, multiprocessing, os, re, sys, time
sys.path.insert(0, os.path.abspath("gpu_bmn")); sys.path.insert(0, os.path.abspath("gpu_bmn/plan"))
import process_skeleton as ps

P = "gpu_bmn/plan"
BANK, INBOX, CACHE = f"{P}/cycle_bank.jsonl", f"{P}/cycle_bank_inbox.jsonl", f"{P}/cycle_bank_cache"
CHUNK = 200000


def add(pack, key, source, reach=None, **extra):
    """Called by tools for every cycle they meet (reachable or not)."""
    with open(INBOX, "a") as f:
        f.write(json.dumps(dict(pack="".join(sorted(pack)), key=key, source=source, reach=reach, **extra)) + "\n")


def keyinfo(x, y, p=0):
    """(key, tricks, smallest, closest) of the cycle a position lies on or leads into, or None."""
    st = ps.loop_of((x, y, p))
    if not st:
        return None
    lf = [((a, b) if q == 0 else (b, a)) for a, b, q in st]
    sm = [min(len(a), len(b)) for a, b in lf]
    k = min(lf)
    return k[0] + "/" + k[1], len(st), min(sm), max(sm)


def stats_job(key):
    x, y = key.split("/"); r = keyinfo(x, y)
    return r[1:] if r else None


def master_chunk(i):
    f = f"{CACHE}/master2_{i}.json"          # v2: also records whether the deck is an equal split
    if os.path.exists(f):
        return json.load(open(f))
    out = {}
    with open("ALL_INFINITE_DECKS_MASTER.txt") as fh:
        for j, l in enumerate(fh):
            if j < i * CHUNK:
                continue
            if j >= (i + 1) * CHUNK:
                break
            w = l.split()
            if len(w) > 3 and "/" in w[3]:
                x, y = w[3].split("/")
                r = keyinfo(x, y)
                if r:
                    pack = "".join(sorted(c for c in x + y if c != "-"))
                    e = out.setdefault(pack + " " + r[0], list(r[1:]) + [False])
                    e[3] = e[3] or len(x) == len(y)   # reachable only if some listed deck is an equal deal
    json.dump(out, open(f + ".part", "w")); os.replace(f + ".part", f)
    return out


def main():
    threads = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    os.makedirs(CACHE, exist_ok=True)
    bank = {}

    def put(pack, key, info, source, reach):
        pack = "".join(sorted(pack)); k = (pack, key)
        a, b = key.split("/")
        if k not in bank:
            bank[k] = dict(pack=pack, n=len(a) + len(b), key=key, tricks=info[0] if info else None,
                           smallest=info[1] if info else None, closest=info[2] if info else None,
                           reach="unknown", sources=[])
        e = bank[k]
        if source not in e["sources"]:
            e["sources"].append(source)
        if (len(a) + len(b)) % 2 == 1:
            e["reach"] = "odd"
        elif reach == "yes" or (reach == "no" and e["reach"] == "unknown"):
            e["reach"] = reach
        if info and e["tricks"] is None:
            e["tricks"], e["smallest"], e["closest"] = info

    t0 = time.time()
    nlines = sum(1 for _ in open("ALL_INFINITE_DECKS_MASTER.txt"))
    nch = (nlines + CHUNK - 1) // CHUNK
    print(f"master: {nlines:,} lines in {nch} chunks", flush=True)
    with multiprocessing.Pool(threads) as pool:
        for i, out in enumerate(pool.imap_unordered(master_chunk, range(nch)), 1):
            for pk, info in out.items():
                pack, key = pk.split(" ")
                put(pack, key, info[:3], "master", "yes" if info[3] else None)
            if i % 5 == 0 or i == nch:
                print(f"  master chunks {i}/{nch}, bank {len(bank):,} cycles ({time.time() - t0:.0f} s)", flush=True)
    # brute-force cycle analysis (reachable)
    for l in open(f"{P}/brute/analysis_cycles.txt"):
        w = l.split()
        if w:
            x, y = w[w.index("cycle") + 1].split("/"); r = keyinfo(x, y)
            if r:
                put("".join(c for c in x + y if c != "-"), r[0], r[1:], "brute:" + w[0], "yes")
    # reduced-rank equal deals (reachable) and minimal-hand hunt hits (cycles, reach unknown)
    for f in glob.glob(f"{P}/reduced/DEALS_*.txt"):
        for l in open(f):
            if "/" in l:
                x, y = l.split()[0].split("/"); r = keyinfo(x, y)
                if r:
                    put("".join(c for c in x + y if c != "-"), r[0], r[1:], "reduced_deals", "yes")
    for f in glob.glob(f"{P}/reduced/mh_*.txt"):
        if f.endswith(".progress"):
            continue
        for l in open(f):
            if "/" in l:
                x, y = l.split()[0].split("/"); r = keyinfo(x, y)
                if r:
                    put("".join(c for c in x + y if c != "-"), r[0], r[1:], "minhand_hunt", None)
    # atlases (all cycles of their sizes)
    if os.path.exists(f"{P}/atlas_c1_cycles.txt"):
        for l in open(f"{P}/atlas_c1_cycles.txt"):
            r = json.loads(l); x, y = r["key"].split("/")
            put("JQKA", r["key"], (r["tricks"], r["smallest"], r["closest"]), "atlas_c1", "yes" if r["reachable"] else None)
    for f in glob.glob(f"{P}/atlas_c2/n*_c*.txt"):
        for l in open(f):
            if l.startswith("#") or not l.strip():
                continue
            k, T, mn, mx = l.split()
            put("JJQQKKAA", k, (int(T), int(mn), int(mx)), "atlas_c2", None)
    # family walks: new members; rewinds of them
    for c, pack in (("3", "JJJQQQKKKAAA"), ("4", "JJJJQQQQKKKKAAAA")):
        f = f"{P}/family_windows_c{c}.jsonl"
        if os.path.exists(f):
            for l in open(f):
                for k in json.loads(l)["new_members"]:
                    x, y = k.split("/"); r = keyinfo(x, y)
                    put(pack, k, r[1:] if r else None, f"family_c{c}", None)
        f = f"{P}/rewind_new_c{c}.jsonl"
        if os.path.exists(f):
            for l in open(f):
                r = json.loads(l)
                put(pack, r["cycle"], None, f"rewind_new_c{c}",
                    "yes" if r["equal_deals"] > 0 else ("no" if r["rewind_complete"] else None))
    # grow to 52: every level; rewinds at 52
    for f in glob.glob(f"{P}/grow52/level_*.txt"):
        for l in open(f):
            k = l.strip()
            if k:
                put("JJJJQQQQKKKKAAAA", k, None, "grow52", None)
    if os.path.exists(f"{P}/grow52/rewind_52.jsonl"):
        for l in open(f"{P}/grow52/rewind_52.jsonl"):
            r = json.loads(l)
            put("JJJJQQQQKKKKAAAA", r["cycle"], None, "grow52_rewind",
                "yes" if r["deals"] > 0 else ("no" if r["complete"] else None))
    # inbox from tools
    if os.path.exists(INBOX):
        for l in open(INBOX):
            r = json.loads(l)
            put(r["pack"], r["key"], None, r["source"], r.get("reach"))
    # fill missing stats from the scan caches, the rest in parallel
    scanstats = {}
    for f in glob.glob(f"{CACHE}/scan_*.json"):
        try:
            scanstats.update(json.load(open(f))["cycles"])
        except (OSError, ValueError):
            pass
    miss = []
    for e in bank.values():
        if e["tricks"] is None:
            info = scanstats.get(e["pack"] + " " + e["key"])
            if info:
                e["tricks"], e["smallest"], e["closest"] = info
            else:
                miss.append(e)
    print(f"filling stats of {len(miss):,} cycles in parallel", flush=True)
    with multiprocessing.Pool(threads) as pool:
        for e, r in zip(miss, pool.imap(stats_job, [e["key"] for e in miss], chunksize=512)):
            if r:
                e["tricks"], e["smallest"], e["closest"] = r
    with open(BANK + ".part", "w") as fo:
        for e in sorted(bank.values(), key=lambda e: (len(e["pack"]), e["pack"], e["n"], e["key"])):
            fo.write(json.dumps(e) + "\n")
    os.replace(BANK + ".part", BANK)
    cnt = collections.Counter((e["pack"], e["reach"]) for e in bank.values())
    by = collections.defaultdict(dict)
    for (pk, r), v in cnt.items():
        by[pk][r] = v
    print(f"\nBANK: {len(bank):,} cycles in {BANK} ({time.time() - t0:.0f} s)", flush=True)
    for pk in sorted(by, key=lambda s: (len(s), s)):
        print(f"  {pk:>16}: {by[pk]}", flush=True)


if __name__ == "__main__":
    main()
