#!/bin/bash
# Rewinds the skeleton cycles again after the block searches: the first time each cycle had only 2 seconds, with no
# report of those it did not finish. New deals are merged into the master file.
cd "$(git rev-parse --show-toplevel)/code" || exit 1
RESULTS=gpu_bmn/crunch_results.log
note() { echo "$(date '+%m-%d %H:%M') $*" >> "$RESULTS"; }

until [ -f gpu_bmn/block_queue.done ]; do sleep 60; done
note "skeleton recheck started on the CPU"
for n in 28 30 32 34 36 38 40; do
    python gpu_bmn/rewind_full.py "$n" "gpu_bmn/skeleton_c4_$n.infinite.txt" "gpu_bmn/skeleton_recheck_c4_$n.deals.txt" 30 3600 >> "$RESULTS" 2>&1 || note "PROBLEM rewinding skeleton size $n"
done
cat gpu_bmn/skeleton_recheck_c4_*.deals.txt | grep -v '^#' > gpu_bmn/skeleton_recheck_all.txt
if [ -s gpu_bmn/skeleton_recheck_all.txt ]; then
    python gpu_bmn/merge_block_decks.py --skeleton gpu_bmn/skeleton_recheck_all.txt >> "$RESULTS" 2>&1 || note "PROBLEM merging skeleton recheck decks"
fi
note "skeleton recheck finished"
