# Front x engine modules (2026-11-23)
At the J- state (smaller hand J-, bigger hand leads) the bigger hand = front (cards used by the climb and the trick that
ends it; sets M) + engine (the rest). 1,864,392 of 1,878,731 full-pack bank cycles (30-52, sample at 30-42) split:
13,103 distinct fronts, 1,666,290 engines.
- Sanity: 10,000 of 10,000 seen pairs loop.
- 5,973,355 unseen compatible combinations (court counts = full pack, n <= 52 even) played: 5,948,943 loop (99.6%)
  -> 2,973,921 distinct cycles. Front and engine behave as independent modules.
- Not in the bank: 17,023 cycles (34: 868, 36: 668, 38: 6,177, 40: 7,799, 42: 1,128, 44: 110, 46: 244, 48: 2, 50: 25, 52: 2).
- They give 49 new skeletons (38-46), 0 new patterns; at 48-52 they are new fillings of known skeletons.
- 2 of the new cycles reachable; their deals are already in the master list: 0 new deals.
Files: new_cycles.tsv.gz (n, key, bigger hand), new_skeletons.tsv.
