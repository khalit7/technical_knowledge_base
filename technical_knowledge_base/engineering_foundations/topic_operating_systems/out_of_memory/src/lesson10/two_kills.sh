counts() { grep -E '^(oom|oom_kill) ' /sys/fs/cgroup/memory.events; }
python3 -c 'import time; time.sleep(60)' &
sleep 1; kill -9 $!; wait $!
echo "exit code $?"; counts
python3 keeps_all.py > /dev/null
echo "exit code $?"; counts
