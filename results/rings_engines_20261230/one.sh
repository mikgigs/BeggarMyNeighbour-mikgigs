#!/bin/bash
# one.sh TAG WORD B : one court order; result line in done.log, blocks in found/. A lock folder per word lets several queues share the list.
n=${2//\*/x}; mkdir -p lock; mkdir lock/$n 2>/dev/null || exit 0
nice ./bw "$2" $3 >tmpq/$n 2>tmpq/$n.e || { rmdir lock/$n; exit 0; }
r=$(sed 's/.*nodes \([0-9]*\).*periodic blocks \([0-9]*\).*/\1 \2/' tmpq/$n.e)
[ -s tmpq/$n ] && mv tmpq/$n found/$n.$3 || rm -f tmpq/$n
echo "$1 $2 $3 $r" >>done.log; rm -f tmpq/$n.e
