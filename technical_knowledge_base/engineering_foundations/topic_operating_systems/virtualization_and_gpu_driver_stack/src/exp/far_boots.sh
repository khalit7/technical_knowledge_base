L=$HOME/kb_data/os/lab
for r in 1 2 3 4 5 6; do
 for i in 1 2 3; do echo "pc $r $(nice -n 15 taskset -c 13 ./far 512 | tr '\n' ' ')"; done
 $L/guest -t 60 -d $PWD -- 'for i in 1 2 3; do echo "guest $(taskset -c 2 ./far 512 | tr "\n" " ")"; done; sleep 2' </dev/null > g$r.txt & g=$!
 sleep 5; for p in $(pgrep -u $(id -u) -f 'qemu-system-x86_64.*mount_tag=work'); do grep -E 'Rss|AnonHuge' /proc/$p/smaps_rollup 2>&1 | tr '\n' ' '; done; echo; wait $g; sed "s/^guest/guest $r/" g$r.txt
done
echo; ./cost; $L/guest -t 60 -d $PWD -- './cost port' </dev/null
for i in 1 2 3; do s=$(date +%s.%N); $L/guest -t 20 -d $PWD -- 'cat /proc/uptime' </dev/null | while read l; do case $l in GUEST\ k*) echo "wall to first line $(echo "$(date +%s.%N)-$s" | bc)";; *) echo $l;; esac; done; done
