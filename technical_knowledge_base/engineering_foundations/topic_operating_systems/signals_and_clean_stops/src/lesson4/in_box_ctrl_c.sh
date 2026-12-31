# Ctrl-C on the job as it is (no handler for INT), 20 times: how does it end, is there a checkpoint?
mkdir -p /j /tmp/job; cp *.py /j; cd /j; python3 make_data.py /tmp/job/data.bin; echo "=== ctrl_c20"
for i in $(seq 20); do rm -f /tmp/job/ckpt*; NO_COLOR=1 PYTHON_COLORS=0 python3 in_terminal.py "step 50" ctrl-c python3 train.py 1000000 > o.txt 2>&1; echo "$(grep -c 'STILL RUNNING' o.txt) still running, $(grep ENDED o.txt), $(grep -c 'Exception ignored' o.txt) times 'Exception ignored', $(ls /tmp/job | grep -c ckpt.pt) checkpoint"; done | sort | uniq -c
