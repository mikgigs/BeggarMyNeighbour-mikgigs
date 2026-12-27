#!/bin/bash
# Level 2 search (Jacks and Queens may win; no K or A gets 3 blanks paid). The first four have known exact answers.
cd "$(git rev-parse --show-toplevel)/code" || exit 1
go() {   # courts, size, expected classes (optional)
    local B="gpu_bmn/level2_c$1_$2"
    rm -f "$B.infinite.txt"
    gpu_bmn/bmn_level.exe --size "$2" --courts "$1" --level 2 --output "$B.infinite.txt" > "$B.log" 2>&1 || { echo "FAILED c$1/$2"; tail -2 "$B.log"; exit 1; }
    local n
    n=$(wc -l < "$B.infinite.txt")
    echo "c$1/$2: $n classes, $(tr '\r' '\n' < "$B.log" | grep -oE '[0-9.]+B games/s' | tail -1), $(tr '\r' '\n' < "$B.log" | grep -oE 'in [0-9.]+ s' | tail -1)"
    if [ -n "$3" ] && [ "$n" != "$3" ]; then
        echo "EXPECTED $3 classes at c$1/$2, stopping"
        exit 1
    fi
}
go 3 24 2688
go 3 26 6593
go 3 28 37
go 4 24 10
go 3 30
go 3 32
go 4 26
go 3 34
echo "finished $(date)"
