# Mid-hand census of the standard pack at 36 cards

**On hold since 2026-12-30:** the cuts lose known cycles at 40 and 42 cards ([details](../court_orders_20261230/README.md)).

Cycles whose smallest hand has 3 to 17 cards, at 36 cards, with the cuts `J0LEAD JSEQ` (they keep every cycle of
the exact census at 34, the second J0 family included) and a budget of positions per piece, rerun with a larger budget
for the pieces it stops. Instructions in
[`contribute/BALANCED_52.md`](../../contribute/BALANCED_52.md#the-mid-hand-census-at-36); returned chunks in
[`returned/`](returned/).

- `returned/sample_36.txt`: 41 sample pieces (every 180,000th), budget 30 million positions: none stopped, no cycle.
- `check_family_460197_b300M.txt`: the piece of the second J0 family at 36, budget 300 million: both family cycles.
