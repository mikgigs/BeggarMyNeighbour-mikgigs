#!/bin/bash
f=b/$(echo "$1" | tr '*' 'x'); nice ./w126 "$1" $2 >tmp/${f#b/} 2>/dev/null || exit 0; n=$(wc -l <tmp/${f#b/}); [ $n -gt 0 ] && mv tmp/${f#b/} $f || rm -f tmp/${f#b/}; echo "$1 $2 $n" >>done.log
