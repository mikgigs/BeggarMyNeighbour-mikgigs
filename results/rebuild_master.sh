#!/bin/bash
# Rebuilds code/ALL_INFINITE_DECKS_MASTER.txt from results/decks/*.txt.gz (the programs read it from code/).
cd "$(git rev-parse --show-toplevel)" || exit 1
OUT=code/ALL_INFINITE_DECKS_MASTER.txt
echo "# courts size score deck source_file" > "$OUT"
for F in results/decks/c*_n*.txt.gz; do gzip -dc "$F" | grep -v '^#' >> "$OUT"; done
wc -l "$OUT"
