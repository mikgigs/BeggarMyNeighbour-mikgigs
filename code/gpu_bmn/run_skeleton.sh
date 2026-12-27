#!/bin/bash
# Complete Jack-block skeleton search at level 2, courts=4: sizes 34 and 36 as a test, then 38 and 40. Stops by 19:45.
cd "$(git rev-parse --show-toplevel)/code" || exit 1
FINISH=$(date -d "2026-11-02 19:45" +%s)
for s in 34 36 38 40; do
    LEFT=$((FINISH - $(date +%s)))
    [ "$LEFT" -le 0 ] && { echo "out of time before size $s"; break; }
    B="gpu_bmn/skeleton_c4_$s"
    rm -f "$B.infinite.txt"
    gpu_bmn/bmn_skel.exe --size "$s" --courts 4 --split $((s - 2)) --level 2 --skeleton 1 --max-seconds "$LEFT" --output "$B.infinite.txt" > "$B.log" 2>&1 || { echo "FAILED size $s"; tail -2 "$B.log"; exit 1; }
    echo "size $s: $(wc -l < "$B.infinite.txt") patterns, $(tr '\r' '\n' < "$B.log" | grep -E 'DONE|STOPPED' | cut -c1-110 | tail -1)"
    python gpu_bmn/process_skeleton.py "$s" "$B.infinite.txt" "$B.deals.txt" 300
done
echo "finished $(date)"
