# two groups on one CPU of the guest: a share (cpu.weight) and a limit (cpu.max)
cd /sys/fs/cgroup; echo "+cpu +cpuset" > cgroup.subtree_control; uname -r
for g in job other; do mkdir $g; echo 1 > $g/cpuset.cpus; done
busy() { (echo $BASHPID > /sys/fs/cgroup/$1/cgroup.procs; exec timeout $2 sh -c 'while :; do :; done'); }
used() { awk '/usage_usec/{print $2}' $1/cpu.stat; }
try() { a=$(used job); b=$(used other); if [ "$2" = both ]; then busy other 5 & fi; busy job 5; wait; echo "$1; $2: job $(( ($(used job)-a)/50000 ))%  other $(( ($(used other)-b)/50000 ))%  throttled $(awk '/nr_throttled/{print $2}' job/cpu.stat)"; }
for r in 1 2 3; do echo "- round $r"
echo 100 > job/cpu.weight; echo 100 > other/cpu.weight; echo max > job/cpu.max; try "weights 100 and 100" both; try "weights 100 and 100" alone
echo 300 > job/cpu.weight; try "weights 300 and 100" both; try "weights 300 and 100" alone
echo 100 > job/cpu.weight; echo "30000 100000" > job/cpu.max;  try "limit 0.3 CPU" both; try "limit 0.3 CPU" alone; done
