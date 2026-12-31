# by_hand.sh: as root, only in a virtual machine of your own
cd /sys/fs/cgroup
echo "+memory +pids +cpu" > cgroup.subtree_control
mkdir box                         # a new group
echo 209715200 > box/memory.max           # 200 MiB
echo 0 > box/memory.swap.max              # and no swap
echo 50 > box/pids.max            # 50 processes
echo "100000 100000" > box/cpu.max        # 100 ms of CPU time per 100 ms
echo $$ > box/cgroup.procs        # this shell moves in
python3 /work/greedy.py
