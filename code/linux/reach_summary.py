import json, collections
R=[json.loads(l) for l in open("reach/back.jsonl")]
by=collections.defaultdict(list)
for r in R: by[r["label"]].append(r)
for lab in sorted(by, key=lambda s:(s[0],int(s.split('_')[2]))):
    v=by[lab]; n=v[0]["n"]; es=[r for r in v if r['entry_small']]
    print(f"{lab}: {len(v)} cyc | smallest {sorted({r['smallest'] for r in v})} closest {sorted({r['closest'] for r in v})} | entry positions/cycle {min(r['entry_positions'] for r in v)}-{max(r['entry_positions'] for r in v)} | "
          f"small hand at entries {min(min(r['entry_small']) for r in es) if es else '-'}-{max(max(r['entry_small']) for r in es) if es else '-'} (n/2={n//2}) | "
          f"back depth {sorted(collections.Counter(r['depth'] for r in v).items())} not exhausted {sum(not r['exhausted'] for r in v)} | first equal at depth {sorted(collections.Counter(r['first_equal'] for r in v).items(), key=str)}")
