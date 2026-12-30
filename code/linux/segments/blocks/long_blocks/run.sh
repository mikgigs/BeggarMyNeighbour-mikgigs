#!/bin/bash
# resumable: run.sh THREADS QUEUE
cd "$(dirname "$0")"; set -f; touch done.log; awk 'FILENAME=="done.log"{d[$1" "$2]=1;next}!(($1" "$2) in d)' done.log $2 | xargs -P $1 -L1 ./one.sh; echo done >$2.state
