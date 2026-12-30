#!/bin/bash
# closure.sh THREADS: single-card edits of every new cycle, generation after generation, until none is new. all.keys = everything new so far
cd "$(dirname "$0")"; g=$(cat gen 2>/dev/null || echo 0)
[ -e all.keys ] || { cat allnew.k g2.new | sort -u >all.keys; cp all.keys cg.0; }
while [ -s cg.$g ]; do awk '{print $1}' cg.$g >cg.in; THREADS=$1 nice ./edit cg.in cg.out 1 80 2>cg.err; ./cmp.sh cg.out cgk >/dev/null
 sort -u cgk.new | comm -23 - all.keys >cg.$((g+1)); sort -u all.keys cg.$((g+1)) >a.t; mv a.t all.keys; g=$((g+1)); echo $g >gen; echo "gen $g new $(wc -l <cg.$g) total $(wc -l <all.keys)" >>closure.log; done; echo CLOSED >>closure.log
