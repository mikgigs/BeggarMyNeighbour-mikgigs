export OMP_NUM_THREADS=5
timeout 1500 ./psearch 20 6 4000000000 < pos.txt > d1.out 2> d1.err &
timeout 1500 ./psearch 16 8 4000000000 < pos.txt > d2.out 2> d2.err &
timeout 1500 ./psearch 12 11 4000000000 < pos.txt > d3.out 2> d3.err &
wait; echo done
