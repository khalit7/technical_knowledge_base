# round 1 of the review: what one call asks for, the emptied log, an even save, the state of a process as ps shows it
. ./setup.sh; q=/sys/block/vdb/queue
echo "=== sizes"; echo "read ahead $(cat $q/read_ahead_kb) KiB, at most $(cat $q/max_sectors_kb) KiB in a request, pieces of $(cat $q/logical_block_size) bytes, merging $(cat $q/nomerges)"
for i in 1 2 3; do for k in 4096 131072 262144 1048576 whole; do forget; python3 calls.py $k; done; done
echo "=== noahead"; echo 0 > $q/read_ahead_kb; forget; python3 order.py shuffled; echo 128 > $q/read_ahead_kb
echo "=== emptied"; python3 emptied.py
echo "=== even"; slow python3 even.py; rm even.bin
echo "=== ps"; forget; slow python3 -B order.py shuffled & sleep 1; ps -p $(pgrep -f "order.py shuffled") -o pid,stat,wchan:22,args; wait
