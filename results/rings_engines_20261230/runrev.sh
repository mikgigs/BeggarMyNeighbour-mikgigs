#!/bin/bash
cd "$(dirname "$0")"; set -f
awk 'FILENAME=="done.log"{d[$2]=1;next}!($2 in d)' done.log queue | tac | xargs -P $1 -L1 ./one.sh; echo RDONE >>q.state
