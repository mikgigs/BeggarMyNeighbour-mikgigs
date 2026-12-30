#!/bin/bash
# resumable: words in done.log are skipped. runq.sh THREADS
cd "$(dirname "$0")"; mkdir -p tmpq found; touch done.log; set -f
awk 'FILENAME=="done.log"{d[$2]=1;next}!($2 in d)' done.log queue | xargs -P $1 -L1 ./one.sh; echo QDONE >>q.state
