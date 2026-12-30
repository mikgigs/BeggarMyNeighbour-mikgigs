#!/bin/bash
# pat.sh BLOCKS -> "count pattern" (smallest phase word, free courts *)
./blkpat <$1 | awk '$2!="BAD"{m="";for(i=3;i<=NF;i++){w=$i;if(substr(w,length(w))=="J"&&(m==""||w<m))m=w}print m,$1}'
