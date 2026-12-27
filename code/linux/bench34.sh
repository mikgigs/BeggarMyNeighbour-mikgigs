#!/bin/bash
# v2 vs v4 on complete 34-card parts (full c=3 pack); one log line per step in v4test/bench34.log; run under systemd-inhibit
cd $(git rev-parse --show-toplevel)/code/linux
for P in "Q-- J-" "-J- Q--" "QJ- K---"; do
  set -- $P; tag=$(echo "${1}_${2}" | tr '-' 'b')
  python3 gen_prefixes.py 34 JJJQQQKKKAAA $1 $2 12 v4test/pre34_$tag.txt > /dev/null
  t0=$(date +%s.%N); ./minhand_enum2 34 JJJQQQKKKAAA $1 $2 20000 v4test/c2_$tag.txt > /dev/null 2>&1; t1=$(date +%s.%N)
  echo "$(date +%H:%M) $1/$2 v2 done in $(python3 -c "print(round($t1-$t0,1))") s, loops $(grep -c loop v4test/c2_$tag.txt)" >> v4test/bench34.log
  ./minhand_enum4 v4test/pre34_$tag.txt 20000 v4test/c4_$tag.txt > /dev/null 2>&1; t2=$(date +%s.%N)
  echo "$(date +%H:%M) $1/$2 v4 done in $(python3 -c "print(round($t2-$t1,1))") s, loops $(grep -c loop v4test/c4_$tag.txt) -> v4 needs $(python3 -c "print(round(100*($t2-$t1)/($t1-$t0)))")% of v2's time" >> v4test/bench34.log
done
echo "$(date +%H:%M) finished" >> v4test/bench34.log
