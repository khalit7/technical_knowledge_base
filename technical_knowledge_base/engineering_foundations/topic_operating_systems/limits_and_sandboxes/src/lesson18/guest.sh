# in the virtual machine, as root: a group with limits made by hand (by_hand.sh, printed on the page), a tree of two groups, and the same calls as in probe.py without a filter
C=/sys/fs/cgroup; echo "=== kernel"; uname -r
echo "=== byhand"; sh by_hand.sh; echo "=== files"; ls $C/box | wc -l; echo "=== events"; cat $C/box/pids.events; grep -E '^oom' $C/box/memory.events
echo "=== tree"; mkdir $C/job; echo 209715200 > $C/job/memory.max; echo 0 > $C/job/memory.swap.max; echo "+memory" > $C/job/cgroup.subtree_control; mkdir $C/job/a; cat $C/job/a/memory.max; (sh -c "echo \$\$ > $C/job/a/cgroup.procs; exec python3 -c 'b\"x\"*1_000_000_000'"); echo "exit $?"
echo "=== nofilter"; setpriv --reuid 1000 --regid 1000 --clear-groups python3 probe.py; echo "=== end"
