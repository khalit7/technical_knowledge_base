# The job under torchrun, stopped with SIGTERM, 10 times each: as it is; with a step of 0.2 s; with workers that ignore SIGTERM. And Ctrl-C on the job that is prepared for it.
mkdir -p /j /tmp/job; cp *.py *.sh /j; cd /j; python3 make_data.py /tmp/job/data.bin
sed -e 's/^import os, signal, sys/import os, signal, sys, time/' -e 's/^        step += 1/        time.sleep(0.2)\n&/' -e 's/% 50/% 5/' train.py > train_slow.py
sed -e 's/signal.signal(signal.SIGTERM, signal.SIG_DFL).*/signal.signal(signal.SIGTERM, signal.SIG_IGN)/' train_slow.py > train_ignore.py
sed -e 's/signal.signal(signal.SIGTERM, signal.SIG_DFL).*/signal.signal(signal.SIGTERM, signal.SIG_IGN)\n    signal.signal(signal.SIGINT, signal.SIG_IGN)/' -e 's/^signal.signal(signal.SIGTERM, please_stop)/&\nsignal.signal(signal.SIGINT, please_stop)/' train.py > train_both.py
echo "=== torchrun"
for f in train train_slow train_ignore; do s=0; d=0; c=; for i in $(seq 10); do rm -f /tmp/job/ckpt*
  torchrun --nproc-per-node 1 --rdzv-endpoint localhost:29400 --local-addr localhost $f.py 1000000 > o.txt 2>&1 & p=$!; until grep -q 'step 50\b\|step 5\b' o.txt; do sleep 0.1; done; sleep 0.33; kill $p; wait $p; c="$c $?"
  [ -f /tmp/job/ckpt.pt ] && s=$((s+1)); grep -q 'is killed by signal' o.txt && d=$((d+1)); [ $f = train_slow ] && [ $i = 1 ] && grep -m1 '^RuntimeError' o.txt; done; echo "$f: checkpoint in $s of 10, 'killed by signal' in $d of 10, exit codes$c"; done
echo "=== both_ctrl_c"; diff train.py train_both.py
s=0; for i in $(seq 10); do rm -f /tmp/job/ckpt*; python3 in_terminal.py "step 50" ctrl-c python3 train_both.py 1000000 > o.txt; [ $i = 1 ] && tail -2 o.txt; grep -q 'ENDED 0' o.txt && [ -f /tmp/job/ckpt.pt ] && s=$((s+1)); done; echo "checkpoint in $s of 10"
