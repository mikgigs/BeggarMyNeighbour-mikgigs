"""Complete searches of the open gaps, one after another: the slowest first, then shortest first (2026-11-11 and 2026-11-13).

Each search plays every equal deal of its pack in chunks of about 50 minutes, so a restart loses at most one chunk: the
next start of each search is kept in brute/<tag>.next and a finished search has brute/<tag>.done. The first chunk of a
search runs about 10 minutes at a guessed speed; later chunks are sized from the measured speed. Every search is
finished, not stopped at its first infinite deal, so it gives the exact count and the longest finite game.

  full 3-court pack (J, Q, K, A): bmn_crunch, which replays each infinite deck to an exact repeat itself; the decks are kept
      in brute/<tag>/s<start>.decks and merged into ALL_INFINITE_DECKS_MASTER.txt later (CPU idle meanwhile).
  three court ranks: subset_enum2 START COUNT; games passing 20,000 cards are replayed to an exact repeat
      (reduced_check.py) and the infinite ones added to reduced/DEALS_<pack>_<n>.txt.

Any unexpected output (exit code, count mismatch, dropped or truncated candidates) stops the run with a report line;
starting it again resumes. Report: brute/report.txt and gapq_report.txt. Run from the project root:
    python -u gpu_bmn/plan/brute_weeks.py"""
import math, os, re, subprocess, sys, time

D = "gpu_bmn/plan/brute"
TASKS = [  # (pack, cards); "JQKA<c>" is the full pack with c of each court (bmn_crunch --courts c).
    # 2026-11-18 (small full packs, size 12 of the 4-each packs too): the 34 small open gaps,
    # heaviest first, put before JJJKKKAAA_52 (already closed by its first deals; it resumes after).
    ("JQKA4", 22), ("JQKA2", 52), ("JQKA4", 20), ("JQKA2", 42), ("JQKA3", 22), ("JQKA2", 40), ("JQKA3", 20), ("JQKA2", 36),
    ("JQKA2", 34), ("JQKA2", 32), ("JQKA2", 30), ("JQKA4", 18), ("JQKA3", 18), ("JQKA2", 26), ("JQKA2", 22), ("JQKA3", 16),
    ("JQKA2", 20), ("JQKA4", 16), ("JQKA3", 14), ("JQKA2", 12), ("JQKA1", 28), ("JQKA3", 12), ("JQKA1", 26), ("JQKA1", 24),
    ("JQKA1", 22), ("JQKA1", 20), ("JQKA1", 16), ("JQKA1", 14), ("JQKA1", 12),
    ("JJJJQQQQKKKK", 12), ("JJJJQQQQAAAA", 12), ("JJJJKKKKAAAA", 12), ("QQQQKKKKAAAA", 12),
    # 2026-11-14: done ones first (skipped), then the rest heaviest first by estimated GPU time.
    ("JQKA3", 34), ("QQQQKKKKAAAA", 30), ("JJJJQQQQKKKK", 30), ("JJJQQQKKK", 42), ("JJJQQQKKK", 44), ("JJJJKKKKAAAA", 32),
    ("JJJQQQKKK", 52), ("JJJQQQAAA", 52), ("JJJKKKAAA", 52), ("JJJKKKAAA", 50),
    # 2026-11-19 (heaviest first): the rest re-ordered by estimated GPU hours (23, 20, 18, 18, 13 x3, 9 x3, 7 x2).
    ("JQKA3", 32), ("QQQKKKAAA", 50), ("JJJJQQQQKKKK", 34), ("JJJJQQQQAAAA", 34), ("JJJQQQKKK", 48), ("JJJKKKAAA", 48),
    ("QQQKKKAAA", 48), ("JJJQQQKKK", 46), ("JJJQQQAAA", 46), ("QQQKKKAAA", 46), ("JJJJQQQQKKKK", 32), ("JJJJQQQQAAAA", 32)]
FIRST_S, CHUNK_S = 600, 3000


def say(m):
    line = f"{time.strftime('%m-%d %H:%M')} {m}"
    print(line, flush=True)
    for f in (f"{D}/report.txt", "gpu_bmn/plan/gapq_report.txt"):
        for _ in range(20):
            try:
                with open(f, "a") as h:
                    h.write(line + "\n")
                break
            except OSError:
                time.sleep(1)


def deals(pack, n):
    courts = "".join(r * int(pack[4]) for r in "JQKA") if pack.startswith("JQKA") else pack
    d = math.factorial(n) // math.factorial(n - len(courts))
    for r in set(courts):
        d //= math.factorial(courts.count(r))
    return d


def guess_rate(pack, n):
    return 1.0e9 if pack.startswith("JQKA") else 6e7 if len(pack) == 9 else 3e8


def chunks(tag):
    """The chunks played so far, by start (a chunk repeated after a restart counts once): start -> (count, secs, inf, longest)."""
    rows = {}
    if os.path.exists(f"{D}/{tag}.chunks"):
        for l in open(f"{D}/{tag}.chunks"):
            r = l.split()
            if len(r) == 5:
                rows[int(r[0])] = (int(r[1]), float(r[2]), int(r[3]), int(r[4]))
    return rows


def write_int(p, v):
    open(p + ".tmp", "w").write(f"{v}\n")
    os.replace(p + ".tmp", p)


def stop(m):
    say(f"STOPPED: {m}")
    sys.exit(1)


def run(cmd, log):
    with open(log, "w") as f:
        r = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT)
    text = open(log, errors="replace").read().replace("\r", "\n")
    return r.returncode, text


def crunch_chunk(tag, n, s, c, courts=3):
    out, log = f"{D}/{tag}/s{s}.inf.txt", f"{D}/{tag}/s{s}.log"
    if os.path.exists(out):
        os.remove(out)                                   # bmn_crunch appends
    code, text = run([os.path.abspath("gpu_bmn/bmn_crunch.exe"), "--size", str(n), "--courts", str(courts), "--start", str(s), "--count", str(c),
                      "--output", out], log)
    m = re.search(r"DONE \[(\d+), (\d+)\) in [\d.]+ s .*?: (\d+) infinite .*?, (\d+) long finite past cap, (\d+) dropped", text)
    lg = re.search(r"longest finite game: (\d+) turns", text)
    if code or not m or not lg:
        stop(f"{tag}: bmn_crunch exit {code}, no DONE line; see {log}")
    if int(m.group(1)) != s or int(m.group(2)) != s + c or int(m.group(5)):
        stop(f"{tag}: range or dropped mismatch: {m.group(0)}")
    decks = [l.split()[1] for l in open(out) if len(l.split()) >= 2] if os.path.exists(out) else []
    if len(decks) != int(m.group(3)):
        stop(f"{tag}: {len(decks)} decks written, {m.group(3)} reported")
    note = f", {m.group(4)} finite games past the cap" if int(m.group(4)) else ""
    # The CPU stays idle during the brute-force weeks (2026-11-11): bmn_crunch has already replayed each deck to an
    # exact repeat, so the decks are only kept here; the master merge (merge_files.py, tag complete_c3_<n>) runs later.
    if decks:
        open(f"{D}/{tag}/s{s}.decks", "w").write("".join(d + "\n" for d in decks))
    return len(decks), int(lg.group(1)), f"kept in s{s}.decks for the master merge later{note}" if decks else "none"


def subset_chunk(tag, pack, n, s, c):
    cand, inf, log = f"{D}/{tag}/s{s}.cand.txt", f"{D}/{tag}/s{s}.inf.txt", f"{D}/{tag}/s{s}.log"
    code, text = run([os.path.abspath("gpu_bmn/subset_enum2.exe"), str(n), pack, "20000", cand, str(s), str(c)], log)
    m = re.search(r"deals=(\d+) finished=(\d+) candidates=(\d+)(\S*) longest=(\d+) .*range=\[(\d+),(\d+)\)", text)
    if code or not m or "COUNT MISMATCH" in text or m.group(4):
        stop(f"{tag}: subset_enum2 exit {code} or bad summary; see {log}")
    if int(m.group(6)) != s or int(m.group(7)) != s + c or int(m.group(2)) + int(m.group(3)) != c:
        stop(f"{tag}: range or count mismatch: {m.group(0)[:160]}")
    ninf, note = 0, ""
    if int(m.group(3)):
        r = subprocess.run([sys.executable, "gpu_bmn/plan/reduced_check.py", cand, inf], capture_output=True, text=True)
        v = re.search(r"candidates (\d+) infinite (\d+)", r.stdout)
        if r.returncode or not v:
            stop(f"{tag}: reduced_check failed: {(r.stdout + r.stderr).strip()[-200:]}")
        ninf = int(v.group(2))
        if int(v.group(1)) != ninf:
            note = f", {int(v.group(1)) - ninf} finite games past 20,000 cards (in {cand})"
        known_f = f"gpu_bmn/plan/reduced/DEALS_{pack}_{n}.txt"
        known = set(l.strip() for l in open(known_f)) if os.path.exists(known_f) else set()
        new = [l.strip() for l in open(inf) if l.strip() and l.strip() not in known]
        if new:
            with open(known_f, "a") as h:
                h.write("".join(d + "\n" for d in new))
        note = f"{len(new)} new in DEALS_{pack}_{n}.txt{note}"
    return ninf, int(m.group(5)), note or "no candidates"


def main():
    os.makedirs(D, exist_ok=True)
    say(f"brute_weeks.py: {len(TASKS)} complete searches, slowest first then shortest first, chunks of about {CHUNK_S // 60} min")
    for pack, n in TASKS:
        tag = f"{pack}_{n}"
        if os.path.exists(f"{D}/{tag}.done"):
            continue
        os.makedirs(f"{D}/{tag}", exist_ok=True)
        total = deals(pack, n)
        s = max((a + r[0] for a, r in chunks(tag).items()), default=0)
        rate = None
        if s == 0:
            say(f"{tag}: started, {total:.3e} equal deals")
        else:
            say(f"{tag}: resumed at {s:,} of {total:,} ({100 * s / total:.2f}%)")
        while s < total:
            c = max(1, min(total - s, int((rate or guess_rate(pack, n)) * (CHUNK_S if rate else FIRST_S))))
            t0 = time.time()
            if pack.startswith("JQKA"):
                ninf, longest, note = crunch_chunk(tag, n, s, c, int(pack[4]))
            else:
                ninf, longest, note = subset_chunk(tag, pack, n, s, c)
            secs = max(time.time() - t0, 1.0)
            rate = c / secs
            with open(f"{D}/{tag}.chunks", "a") as h:
                h.write(f"{s} {c} {secs:.0f} {ninf} {longest}\n")
            s += c
            write_int(f"{D}/{tag}.next", s)
            rows = chunks(tag).values()
            cum, best = sum(r[2] for r in rows), max(r[3] for r in rows)
            say(f"{tag}: chunk {secs:.0f} s, {rate:.3g} deals/s | infinite {ninf} ({cum} in all), {note} | longest finite {best} | "
                f"{100 * s / total:.2f}% done, about {(total - s) / rate / 3600:.1f} h left")
        rows = chunks(tag)
        played, pos = 0, 0
        for a in sorted(rows):                            # the chunks must tile [0, total) exactly
            if a != pos:
                stop(f"{tag}: chunk log has a gap or overlap at {a:,} (expected {pos:,})")
            pos += rows[a][0]; played += rows[a][0]
        if played != total:
            stop(f"{tag}: chunks played {played:,}, expected {total:,}")
        v = rows.values()
        say(f"{tag}: COMPLETE: {total:,} equal deals, {sum(r[2] for r in v)} infinite, longest finite game "
            f"{max(r[3] for r in v)} cards, {sum(r[1] for r in v) / 3600:.1f} h")
        open(f"{D}/{tag}.done", "w").close()
    say("brute_weeks.py: all searches finished")


if __name__ == "__main__":
    main()
