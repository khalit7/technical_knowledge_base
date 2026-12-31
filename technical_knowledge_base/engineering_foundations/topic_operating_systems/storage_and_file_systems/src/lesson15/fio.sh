# what this PC's own disk can do: only reads, past the page cache, of a file of 512 MB, 4 s each, three starts
fio --name=prep --filename=/work/f.bin --size=512m --rw=write --bs=1m --direct=1 --ioengine=libaio --iodepth=4 --output=/dev/null
only=${1:-}; for i in 1 2 3; do for j in "randread 4k 1" "randread 4k 32" "read 1m 1" "read 1m 8" "randread 12k 32"; do case "$only" in 12k) [ "$j" = "randread 12k 32" ] || continue;; *) [ "$j" != "randread 12k 32" ] || continue;; esac; set -- $j
fio --name=x --filename=/work/f.bin --size=512m --runtime=4 --time_based --output-format=json --rw=$1 --bs=$2 --iodepth=$3 --direct=1 --ioengine=libaio > /tmp/o.json; python3 -c "
import json; r = json.load(open('/tmp/o.json'))['jobs'][0]['read']; print('$1 $2 depth $3:', round(r['iops']), 'requests/s', round(r['bw_bytes'] / 1e6), 'MB/s', round(r['clat_ns']['mean'] / 1e3), 'us each')"; done; done
rm /work/f.bin
