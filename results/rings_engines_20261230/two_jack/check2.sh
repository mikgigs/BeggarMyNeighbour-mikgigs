#!/bin/bash
# check2.sh 2JACKBLOCKS TAG
python3 ring2.py $1 >$2.r; echo rings $(wc -l <$2.r); ../../ck128 <$2.r 2>$2.e | awk 'NF==3{print $1,$2}' | sort -u >$2.k; grep TOTAL $2.e; ./inbank.sh $2.k
awk 'FILENAME==ARGV[1]{h[$1]=1;next}!($1 in h)' $2.k.hit $2.k >$2.new
awk 'FILENAME==ARGV[1]{h[$1]=$3;next}{n=length($1)-1;t[n]++;if($1 in h)b[n" "h[$1]]++;else m[n]++}END{for(n in t)print n,"all",t[n],"new",m[n]+0,"yes",b[n" yes"]+0,"no",b[n" no"]+0,"odd",b[n" odd"]+0}' $2.k.hit $2.k | sort -n
