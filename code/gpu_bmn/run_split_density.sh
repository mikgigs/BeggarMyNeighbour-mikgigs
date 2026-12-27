#!/bin/bash
# How common are loops at 52 cards when the starting hands are unequal? Checks the sampler on known densities first.
cd "$(git rev-parse --show-toplevel)/code" || exit 1
go() {   # courts, size, split, samples
    local B="gpu_bmn/split_c$1_$2_k$3"
    rm -f "$B.infinite.txt"
    gpu_bmn/bmn_split.exe --size "$2" --courts "$1" --split "$3" --sample "$4" --output "$B.infinite.txt" > "$B.log" 2>&1 || { echo "FAILED $B"; tail -2 "$B.log"; exit 1; }
    echo "c$1/$2 split $3/$(($2 - $3)): $(wc -l < "$B.infinite.txt") of $4, $(tr '\r' '\n' < "$B.log" | grep -oE '[0-9.]+B games/s' | tail -1)"
}
go 2 16 8 1e8
go 3 24 12 1e10
for k in 26 30 34 38 42 46 48 50 22 18 14 10 6 2; do
    go 4 52 $k 2e10
done
echo "finished $(date)"
