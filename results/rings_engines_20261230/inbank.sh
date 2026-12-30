#!/bin/bash
# inbank.sh KEYS(col1) -> KEYS.hit : key tricks reach bank
f=$1; ls /home/mgeorgie/beggarmypython/results/cycle_bank{,_generated,_bridge}/bank_0?.txt.gz | xargs -P 8 -I{} sh -c 'zcat {} | awk -v B={} "NR==FNR{k[\$1]=1;next} (\$1 in k){print \$1,\$4,\$5,B}" '$f' - > '$f'.h.$(echo {} | tr "/" "_")'
cat $f.h.* | sed 's#/home.*results/##' >$f.hit; rm $f.h.*
