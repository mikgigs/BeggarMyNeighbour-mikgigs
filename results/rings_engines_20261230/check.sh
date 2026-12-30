#!/bin/bash
# check.sh BLOCKFILE TAG : rings with these blocks -> TAG.k (cycles), TAG.new (not in any bank)
python3 ring.py $1 14 126 >$2.r; split -n l/5 $2.r $2.p.; for p in $2.p.*;do ../../ck128 <$p 2>$p.e| awk 'NF==3{print $1,$2}' >$p.k & done; wait
echo "rings $(wc -l <$2.r)"; grep -h finite $2.p.*.e | grep TOTAL; cat $2.p.*.k | sort -u >$2.k; rm $2.p.*
./inbank.sh $2.k; awk 'NR==FNR{h[$1]=1;next}!($1 in h)' $2.k.hit $2.k >$2.new
awk 'FILENAME==ARGV[1]{h[$1]=$3;next}{n=length($1)-1;t[n]++;if($1 in h)b[n" "h[$1]]++;else m[n]++}END{for(n in t)print n,"all",t[n],"new",m[n]+0,"yes",b[n" yes"]+0,"no",b[n" no"]+0,"odd",b[n" odd"]+0}' $2.k.hit $2.k | sort -n
