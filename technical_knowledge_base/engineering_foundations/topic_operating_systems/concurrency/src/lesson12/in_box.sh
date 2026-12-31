# runs inside the lab's container, started by run.sh; $1 $2: two CPUs on different processor cores
export PYTHONDONTWRITEBYTECODE=1; cc="gcc -O2 -Wall -pthread"; on="taskset -c $1,$2"; T=/tmp; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
five() { for i in 1 2 3 4 5; do "$@"; done; }
for f in race mutex atomic lock_race lock_spin lock_futex rare sleeps; do $cc -o $T/$f $f.c || exit 1; done
echo "=== versions"; uname -r | cut -d- -f1; python3 -V; gcc --version | head -1; ldd --version | head -1
echo "=== count"; five $on python3 count.py
echo "=== count_one"; five $on python3 count_one.py
echo "=== count_len"; five $on python3 count_len.py
echo "=== count_lock"; five $on python3 count_lock.py
echo "=== count_own"; five $on python3 count_own.py
echo "=== half"; $on python3 half.py
echo "=== shared"; python3 -u shared.py
echo "=== dis"; python3 -c "
import dis, count_one, count
for m in (count_one, count): print(*[f'{i.opname} {i.argrepr}'.strip() for i in dis.get_instructions(m.add)], sep='\n'); print('-')" | grep -v '^[0-9]'
echo "=== race"; five $on $T/race
echo "=== asm"; objdump -d --no-show-raw-insn $T/race | grep -A14 '<add>:'; echo; objdump -d --no-show-raw-insn $T/lock_spin | grep -A8 '<lock>:'; echo; objdump -d --no-show-raw-insn $T/atomic | grep -A6 '<add>:'
echo "=== onecpu"; echo "- 1 million each, one CPU"; five taskset -c $1 $T/race; sed 's/i < 1000000/i < 1000000000/' race.c > $T/long.c; $cc -o $T/long $T/long.c; echo "- 1,000 million each, one CPU"; five taskset -c $1 $T/long
echo "=== rare"; $on $T/rare
for f in mutex atomic lock_race lock_spin lock_futex; do echo "=== $f"; five $on timeout 20 $T/$f; done
echo "=== hold"; $cc -DSPIN -o $T/hs hold.c; $cc -o $T/hm hold.c; $on $T/hs; $on $T/hm
echo "=== holdtrace"; strace -f -e trace=futex $T/hm 2>&1
echo "=== futexcount"; grep -v 'thread_2' mutex.c | sed 's/pthread_t thread_1.*/pthread_t thread_1;/' > $T/one.c; sed -i 's/int main(void) {/&\n    pthread_t thread_1;/' $T/one.c; $cc -o $T/one $T/one.c
for p in one mutex; do for i in 1 2 3; do $on strace -f --seccomp-bpf -e trace=futex -o $T/tr $T/$p > /dev/null; echo "$p: $(grep -c 'FUTEX_WAIT_PRIVATE, 2' $T/tr) waits, $(grep -c 'FUTEX_WAKE_PRIVATE, 1' $T/tr) wakes"; done; done
echo "=== order"; for f in "" -DSC -DLOCK; do $cc $f -o $T/o order.c; for i in 1 2 3; do echo "${f:-plain}: $(timeout 60 $T/o $1 $2)"; done; done
echo "=== crash"; sh -c 'python3 crash.py; echo "exit code $?"' 2>&1
echo "=== pylock"; strace -f -e trace=futex python3 hold.py 2>&1 | grep -v "+++" | tail -14
echo "=== end"
