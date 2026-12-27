#!/bin/bash
# Reassemble deck files that were split into parts for GitHub (files over 100 MB): NAME.txt.gz.partNN -> NAME.txt.gz,
# checked against NAME.txt.gz.sha256. Usage: bash assemble_parts.sh   (run in results/decks). Same as assemble_parts.py.
cd "$(dirname "$0")" || exit 1
for first in *.txt.gz.part00; do
    [ -e "$first" ] || { echo "no split files found"; exit 0; }
    name=${first%.part00}
    cat $(ls "$name".part[0-9]* | sort -V) > "$name"
    if [ -f "$name.sha256" ]; then
        [ "$(sha256sum "$name" | cut -d' ' -f1)" = "$(cut -d' ' -f1 "$name.sha256")" ] && echo "$name: sha256 OK" || { echo "$name: sha256 MISMATCH"; exit 1; }
    fi
done
