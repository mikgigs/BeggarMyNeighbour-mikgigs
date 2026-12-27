#!/bin/bash
# One recorded chunk of the block solver: run_chunk.sh SIZE WORDS MIN_HAND FIRST_JOB LAST_JOB THREADS
# Output in contribute/output/. Courts are four of each; jobs over 10 minutes are listed in the .deferred file.
[ $# -eq 6 ] || { echo "usage: $0 SIZE WORDS MIN_HAND FIRST_JOB LAST_JOB THREADS"; exit 1; }
cd "$(git rev-parse --show-toplevel)" || exit 1
mkdir -p contribute/output
B=contribute/output/s$1_$4_$5
EXE=code/gpu_bmn/solve_blocks_t.exe; [ -x "$EXE" ] || EXE=code/gpu_bmn/solve_blocks_t
BMN_JOB_LIMIT=600 BMN_FIRST_JOB=$4 BMN_LAST_JOB=$5 "$EXE" "$1" "$2" 10000 4 4 4 4 "$6" 604800 "$B.infinite.txt" "$3" > "$B.log" 2>&1
tr '\r' '\n' < "$B.log" | grep -E '^DONE|^STOPPED'
