#!/bin/bash
f=b/$(echo "$1" | tr '*' 'x').$2; timeout 900 nice ./bwj "$1" $2 >tmp/${f#b/} 2>/dev/null; r=$?; grep -v BMAX tmp/${f#b/} > tmp/${f#b/}.p; n=$(wc -l < tmp/${f#b/}.p); [ $n -gt 0 ] && mv tmp/${f#b/}.p $f; rm -f tmp/${f#b/} tmp/${f#b/}.p; [ $r -gt 124 ] && exit 0; echo "$1 $2 $n $r" >> done.log
