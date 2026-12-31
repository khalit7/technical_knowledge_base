# runs inside the container; every block begins with a line "=== name", run.sh cuts the output there
cp *.py /tmp; mkdir -p /tmp/three; cd /tmp; printf 'row 0\nrow 1\nrow 2\n' > rows.txt; S() { echo "=== $1"; }
export SHELL=/bin/bash; tty() { script -qec "$1" /dev/null | tr -d '\r'; }                     # with a terminal, as a person has it
state() { echo "$(grep State /proc/$1/status | tr '\t' ' ')  CPU time $(awk '{printf "%.2f s", ($14+$15)/100}' /proc/$1/stat)  waits in $(cat /proc/$1/wchan)"; }
S versions; uname -r | cut -d- -f1; python3 --version; strace --version | head -1; bash --version | head -1; python3 -c 'import torch;print("torch",torch.__version__)'
S no_end; python3 no_end.py > o & p=$!; sleep 5; cat o; echo "after 5 s: $(state $p)"; ls -l /proc/$p/fd | awk 'NR>1{print $1, $(NF-2), $(NF-1), $NF}'
S who_holds; n=$(readlink /proc/$p/fd/3); find /proc/[0-9]*/fd -lname "$(echo "$n" | sed 's/\[/\\[/; s/\]/\\]/')" 2>/dev/null | sed "s/\/$p\//\/PID\//"; echo "$n"; S strace_p; timeout 1 strace -p $p 2>&1 | head -2; kill $p; wait $p 2>/dev/null
S with_end; timeout 5 python3 with_end.py; echo "exit code $?"
S open_two; tty "python3 open_two.py"
S bad; python3 -c 'import os; os.write(9, b"x")' 2>&1 | tail -1
S error_number; python3 -c 'import os
os.close(0); print("the next open gives", os.open("rows.txt", os.O_RDONLY))'
S close_one; rm -f log.txt; python3 -c 'import os
os.close(1); print_to = os.open("log.txt", os.O_WRONLY | os.O_CREAT); os.write(1, b"hello\n"); os.write(2, b"open gave %d\n" % print_to)'; cat log.txt
S position; python3 position.py
S redirect; for c in 'python3 two_lines.py' 'python3 two_lines.py > log.txt' 'python3 two_lines.py > log.txt 2>&1' 'python3 two_lines.py 2>&1 > log.txt' 'python3 two_lines.py &> log.txt'; do rm -f log.txt; echo "\$ $c"; tty "$c"; echo "-- log.txt:"; cat log.txt 2>/dev/null; done
S names_left; python3 -c 'import os,time; f=open("/dev/shm/left","w"); f.write("x"*100); f.close()'; ls /dev/shm; rm /dev/shm/left
S append; rm -f log.txt; for i in 1 2; do python3 two_lines.py >> log.txt 2>/dev/null; done; cat log.txt
S into_file; rm -f log.txt; tty "python3 into_file.py"; echo "-- log.txt:"; cat log.txt; stat -c %a log.txt
S redirect_trace; rm -f log.txt; strace -f -e trace=openat,dup2,close,execve -o t bash -c 'python3 two_lines.py > log.txt 2>&1; true'; grep -A6 'openat(.*"log.txt"' t | sed 's/^[0-9]* *//' | head -7
S batch; python3 batch.py; S how_full; python3 how_full.py; S one_read; python3 one_read.py
S slow_reader; python3 slow_reader.py
S helper; for n in 65536 65537; do echo "\$ python3 helper.py $n"; timeout 5 python3 helper.py $n; echo "exit code $?"; done; python3 helper.py 65537 & p=$!; sleep 2; h=$(pgrep -P $p); echo "trainer: $(state $p)"; echo "helper: $(state $h)"; kill $h $p; wait 2>/dev/null
S capture; python3 -c 'import subprocess
r = subprocess.run(["head", "-c", "1000000", "/dev/zero"], capture_output=True); print(f"{len(r.stdout):,} bytes, exit code {r.returncode}")'
S broken; bash -c 'yes | head -1; echo ${PIPESTATUS[@]}'; python3 -c 'for i in range(100000): print("step", i)' 2>&1 | head -1; bash -c 'python3 -c "
for i in range(100000): print(\"step\", i)" 2>e | head -1; echo ${PIPESTATUS[@]}; tail -1 e'
S ls_wc; cd three; touch data.bin ckpt.pt log.txt; ls; echo --; python3 ../ls_wc.py; ls | wc -l; echo -- without the last close; grep -v 'os.close(write_end)' ../ls_wc.py > ../ls_wc_wrong.py; timeout 5 python3 ../ls_wc_wrong.py; echo "exit code $?"; python3 ../ls_wc_wrong.py & p=$!; sleep 1; for q in $p $(pgrep -P $p); do echo "$(cat /proc/$q/comm): $(state $q)"; done; pkill -P $p; wait 2>/dev/null
S ls_wc_trace; strace -f -e trace=pipe,pipe2,clone,clone3,vfork,dup2,close,execve,wait4,exit_group -o t bash -c 'ls | wc -l; true'; grep -v 'close([5-9]\|close(255' t | head -60; cd ..
S tee; printf 'print("step 1")\nraise RuntimeError("bad batch")\n' > fails.py; bash -c 'python3 fails.py 2>&1 | tee log.txt; echo $?; set -o pipefail; python3 fails.py 2>&1 | tee log.txt; echo $?'
S limit; ulimit -n; ulimit -Hn; S leak; python3 leak.py; python3 -c 'import os
for i in range(5000): open("rows.txt").read()
print("not kept:", len(os.listdir("/proc/self/fd")))'
S watch; python3 slow_leak.py > o & p=$!; sleep 1; for i in 1 2 3; do ls /proc/$p/fd | wc -l; sleep 2; done; ls -l /proc/$p/fd | awk 'NR>1{print $NF}' | sort | uniq -c | sort -rn | head -3; kill $p; wait $p 2>/dev/null
S watch_with; sed 's/    kept.append(open("rows.txt"))/    with open("rows.txt") as f: f.read()/' slow_leak.py > ok.py; python3 ok.py > o & p=$!; sleep 1; for i in 1 2 3; do ls /proc/$p/fd | wc -l; sleep 2; done; kill $p; wait $p 2>/dev/null
S raise; bash -c 'ulimit -n 4096; ulimit -n; python3 leak.py'
S shared; python3 shared.py; S pass_on; python3 pass_on.py; df -h /dev/shm; stat -f -c %T /dev/shm
S rows; for i in 1 2 3 4 5 6 7 8 9 10; do python3 rows.py; done; S rows_right; python3 rows_right.py
S rows_forkserver; sed 's/"fork"/"forkserver"/; s/(0, 1, 2)/(1, 2)/' rows.py > rf.py; sed -i 's/^for workers/if __name__ == "__main__":\n  for workers/; s/^    loader/      loader/; s/^    right/      right/; s/^    print/      print/' rf.py; python3 rf.py 2>&1 | tail -1
S through_pipe; python3 through_pipe.py
S batch_trace; for s in 8 224; do for i in 1 2 3; do strace -f -y -s 8 -o t$s python3 one_size.py $s; echo "written into pipes, 100 bytes or more: $(python3 messages.py t$s)"; done; done
grep -E 'dev/shm/torch|(sendmsg|recvmsg).*SCM' t224 | sed 's/, msg_controllen.*//'
S kept; for h in keep pairs file_system clone; do python3 kept.py $h; done; ls /dev/shm | wc -l; sleep 3; ls /dev/shm | wc -l
S room; python3 room.py; S tables; python3 tables.py 2>&1
S wait_first; sed 's/^os.close(write_end).*/&\nos.wait()/; s/b"the last batch"/bytes(65537)/; s/print("trainer got", data, flush=True)/pass/' with_end.py > wf.py; timeout 5 python3 wf.py; echo "wait first, 65,537 bytes: exit code $?"; sed 's/b"the last batch"/bytes(65537)/; s/print("trainer got", data, flush=True)/pass/' with_end.py > rf2.py; timeout 5 python3 rf2.py; echo "read first, 65,537 bytes: exit code $?"
S dash; rm -f log.txt; dash -c 'python3 two_lines.py &> log.txt; wait'; echo "size of log.txt: $(stat -c %s log.txt)"
S hard; id -u; bash -c 'ulimit -Hn 600000' 2>&1
S tee_order; strace -f -e trace=dup2,pipe2,execve -o t bash -c 'python3 fails.py 2>&1 | tee log.txt' >/dev/null 2>&1; grep -E 'pipe2|dup2|execve.*(fails|tee)' t | sed 's/^[0-9]* *//; s/, 0x.*//'
