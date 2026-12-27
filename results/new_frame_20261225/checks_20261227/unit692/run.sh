#!/bin/bash
# Paper-2 check (2026-12-26): which cut loses the 2 new-frame cycles at 36. Unit 692 of FOLLOW=H at 36
# (smallest hand QJ-, long hand --Q-QA-J-K----... tail J). 4 variants, 1 thread each, progress every 60 s in <v>.err.
cd $(git rev-parse --show-toplevel)/code/gpu_bmn/plan/newframe/unit692; export PATH=/c/msys64/mingw64/bin:$PATH M0MIN=3 M0MAX=40 SPLITK=14 NOWEIGHT=1 FOLLOW=H OMP_NUM_THREADS=1
run() { v=$1; shift; echo "$(date '+%m-%d %H:%M') start $v" >> run.log; ( env "$@" > $v.out 2> $v.err; echo "$(date '+%m-%d %H:%M') end $v rc $?: $(grep TOTAL $v.out)" >> run.log ) & }
run uncut  $(git rev-parse --show-toplevel)/code/gpu_bmn/plan/census22f/lazycensus22fw_p.exe 36 692 693
run j0cut  J0CUT=1 $(git rev-parse --show-toplevel)/code/gpu_bmn/plan/census22f/lazycensus22fw_p.exe 36 692 693
run cc2    CC2=1 $(git rev-parse --show-toplevel)/code/gpu_bmn/plan/census22f/lazycensus22fw_p.exe 36 692 693
run j0lead J0LEAD=1 $(git rev-parse --show-toplevel)/code/gpu_bmn/plan/census22f/lazycensus22fw_j0lead_p.exe 36 692 693
wait
