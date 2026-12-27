#!/bin/bash
# Jack-only regime search: every layout of courts=4, sizes 16-36. Audits each size with jack_audit.py.
cd "$(git rev-parse --show-toplevel)/code" || exit 1
python gpu_bmn/jack_audit.py 3 24 gpu_bmn/jack_c3_24.infinite.txt gpu_bmn/jack_c3_24.log 32 > /dev/null
python gpu_bmn/jack_audit.py 3 26 gpu_bmn/jack_c3_26.infinite.txt gpu_bmn/jack_c3_26.log 78 > /dev/null
python gpu_bmn/jack_audit.py 4 28 gpu_bmn/jack_c4_28.infinite.txt gpu_bmn/jack_c4_28.log > /dev/null
for size in 16 18 20 22 24 26 30 32 34 36; do
    B=gpu_bmn/jack_c4_$size
    rm -f "$B.infinite.txt"
    if ! gpu_bmn/bmn_bits.exe --size "$size" --courts 4 --jack 1 --output "$B.infinite.txt" > "$B.log" 2>&1; then
        echo "SEARCH FAILED at size $size"
        tail -3 "$B.log"
        exit 1
    fi
    echo "== size $size: $(wc -l < "$B.infinite.txt") classes"
    python gpu_bmn/jack_audit.py 4 "$size" "$B.infinite.txt" "$B.log" | grep -E 'classes_found|new_classes|known_found|known_classes|speed|problems|"[0-9]+ known' || true
done
echo "finished $(date)"
