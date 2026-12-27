#!/bin/bash
# Tests of the blank limit: the Jack-only regime should give nothing above 1.25 blanks per court.
cd "$(git rev-parse --show-toplevel)/code" || exit 1
go() {   # courts, size
    local B="gpu_bmn/jack_c$1_$2"
    rm -f "$B.infinite.txt"
    gpu_bmn/bmn_bits.exe --size "$2" --courts "$1" --jack 1 --output "$B.infinite.txt" > "$B.log" 2>&1 || { echo "FAILED c$1/$2"; tail -2 "$B.log"; return; }
    echo "c$1/$2 ratio $(python -c "print(round(($2-4*$1)/(4*$1),2))"): $(wc -l < "$B.infinite.txt") classes, $(tr '\r' '\n' < "$B.log" | grep -oE '[0-9.]+B games/s' | tail -1)"
}
for s in 4 6 8 10 12 14 16 18 20; do go 1 $s; done
for s in 8 10 12 14 16 18 20 22 24 26 28 30 32 36 40 44 48 52; do go 2 $s; done
for s in 12 14 16 18 20 22 28 30 32 34 36 38 40; do go 3 $s; done
echo "finished $(date)"
