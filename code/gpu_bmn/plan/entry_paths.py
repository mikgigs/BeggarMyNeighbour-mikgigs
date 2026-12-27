"""How do equal deals enter their cycles? Every known equal deal with 3 or 4 courts at 38-52 cards is played forward to its first cycle
position. Each trick before that point is recorded: the court that ended it, how many cards the loser played, and the small hand's
change. Tests the idea that the balance lost on the way in is the sum of penalties paid. One thread, live log. Run from the root."""
import collections, sys, time
sys.path.insert(0, "gpu_bmn"); sys.path.insert(0, "gpu_bmn/plan")
import process_skeleton as ps
from trace_equations import rss_mb

PEN = {"J": 1, "Q": 2, "K": 3, "A": 4}


def trick(h, m):
    """plays one trick in place; returns (last court, loser's cards, loser's blanks before the first court, winner)"""
    played = [0, 0]; pre = [0, 0]; owed, pay, last = 1, False, None; pile = []
    while owed > 0:
        c = h[m].pop(0); played[m] += 1; pile.append(c)
        if c in PEN: owed, pay, last = PEN[c], True, c; m ^= 1
        elif pay: owed -= 1
        else:
            pre[m] += 1; m ^= 1
    w = m ^ 1; h[w].extend(pile)
    return last, played[1 - w], pre[1 - w], w, played[w]


stats = collections.defaultdict(collections.Counter); t0 = last = time.time(); done = 0
for l in open("ALL_INFINITE_DECKS_MASTER.txt", errors="replace"):
    p = l.split()
    if len(p) < 4 or p[0] not in ("3", "4") or int(p[1]) < 38: continue
    a, b = p[3].split("/")
    if len(a) != len(b): continue
    n = int(p[1]); k = (int(p[0]), n)
    st = ps.loop_of((a, b, 0))
    if not st: continue
    on = set(st); s = (a, b, 0); h = [list(a), list(b)]; m = 0; path = []; t = 0
    while s not in on:
        before = min(len(h[0]), len(h[1]))
        last_c, bl, pre, w, wp = trick(h, m)
        after = min(len(h[0]), len(h[1]))
        path.append((last_c, bl, pre, before - after)); m = w; s = ("".join(h[0]), "".join(h[1]), m); t += 1
    total = sum(x[3] for x in path)
    c = stats[k]; c["deals"] += 1; c[f"depth {t}"] += 1; c[f"total drop {total}"] += 1
    if path:
        c["shape " + " ".join(f"{x[0]}{x[1]}" for x in path)] += 1
        for x in path:
            c[f"step loser cards {x[1]}"] += 1; c[f"step pre-court blanks by loser {x[2]}"] += 1
    done += 1
    if time.time() - last >= 20:
        last = time.time(); print(time.strftime("%H:%M:%S"), f"deals {done}, memory {rss_mb():.0f} MB", flush=True)
for k in sorted(stats):
    c = stats[k]
    print("\n", k, "deals", c["deals"])
    print("  depth:", sorted((int(x.split()[1]), v) for x, v in c.items() if x.startswith("depth ")))
    print("  total drop of the small hand:", sorted((int(x.split()[2]), v) for x, v in c.items() if x.startswith("total drop")))
    print("  loser's cards per trick:", sorted((int(x.split()[3]), v) for x, v in c.items() if x.startswith("step loser")))
    print("  loser's blanks before the first court:", sorted((int(x.split()[5]), v) for x, v in c.items() if x.startswith("step pre")))
    print("  commonest shapes (court+loser cards):", sorted(((v, x[6:]) for x, v in c.items() if x.startswith("shape")), reverse=True)[:6])
print("FINISHED", flush=True)
