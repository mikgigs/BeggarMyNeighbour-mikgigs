#!/bin/bash
# SAT scaling curve, full pack c=1 and c=2 / c=3, S=12, AMAX=2, at most 300 s per case; log: sat_scale.log
cd $(git rev-parse --show-toplevel)/code/linux
for t in "12 1" "14 1" "16 1" "18 1" "20 1" "16 2" "18 2" "20 2" "22 3" "24 3"; do
  set -- $t; s0=$(date +%s)
  r=$(timeout 300 .venv_sat/bin/python sat_bmn.py $1 $2 JQKA 12 2 2>&1 | tail -1)
  echo "$(date +%H:%M) n=$1 c=$2 S=12: ${r:-TIMEOUT after 300 s} (wall $(( $(date +%s) - s0 )) s)" >> sat_scale.log
done
echo "$(date +%H:%M) finished" >> sat_scale.log
