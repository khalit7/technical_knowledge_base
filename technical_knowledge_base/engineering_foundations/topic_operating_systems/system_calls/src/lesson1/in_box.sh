# runs inside the container; every block begins with a line "=== name", run.sh cuts the output there
cp *.py *.c /tmp; cd /tmp; S() { echo "=== $1"; }
S versions; uname -r | cut -d- -f1; python3 --version; strace --version | head -1; gcc --version | head -1; ldd --version | head -1; python3 -c 'import torch,numpy;print("torch",torch.__version__,"numpy",numpy.__version__)'; stat -f -c 'files on %T, block %s' .
gcc -O2 -Wall -o hi hi.c && gcc -O2 -Wall -o halt halt.c && gcc -O2 -Wall -o cost cost.c || exit 1
S puzzle; for p in one_by_one all_at_once usual; do strace -e trace=write -o t_$p python3 $p.py; echo "$p: $(grep -c '^write(' t_$p) write calls, $(grep '^write(' t_$p | sort | uniq -c | sort -rn | sed 's/"x*"\.*/"xx..."/' | tr -s ' ' | tr '\n' ';')"; done
S files; python3 one_by_one.py; python3 all_at_once.py; wc -c one.bin all.bin; cmp one.bin all.bin && echo "cmp: no difference"
S summary; strace -c -e trace=write -o c python3 one_by_one.py; cat c; strace -c -e trace=write -o c python3 all_at_once.py; cat c
S alone; for c in 'pass' 'x = sum(range(10_000_000))' 'print("hi")'; do strace -o t python3 -c "$c" >/dev/null; echo "$(grep -c '^[a-z_0-9]*(' t) calls  python3 -c '$c'"; done
S halt; bash -c './halt; echo "exit code $?"' 2>&1 | sed 's/bash: line 1: *[0-9]* //; s/  */ /g'
S hi_c; ./hi
S hi_trace; strace -e trace=write python3 hi.py 2>&1; S hi_os_trace; strace -e trace=write python3 hi_os.py 2>&1; S hi_c_trace; strace -e trace=write ./hi 2>&1
S hi_c_all; strace -o t ./hi >/dev/null; cat t; S hi_py_all; strace -o t python3 hi.py >/dev/null; echo "$(grep -c '^[a-z_0-9]*(' t) calls, $(grep -c ' = -1 E' t) of them answered with an error, $(grep -c ' = -1 ENOENT' t) with ENOENT"; strace -o t ./hi >/dev/null; echo "C: $(grep -c '^[a-z_0-9]*(' t) calls"
S hel; sed 's/hi/hello/' hi.c > hel.c; gcc -O2 -Wall -o hel hel.c; ./hel | od -c | head -1; echo; strace -e trace=write ./hel 2>&1 >/dev/null
S registers; gdb -q -batch -x registers.py ./hi 2>&1 | grep -A20 '^instructions'
S missing; python3 missing.py 2>&1; S missing_trace; strace -e trace=openat -o t python3 missing.py 2>/dev/null; grep config t
S missing_raw; gdb -q -batch -x error_number.py --args python3 missing.py 2>&1 | grep '^openat'
S errors; mkdir -p d; touch secret; chmod 0 secret; python3 - <<'P'
import errno, os
def t(what, f):
    try: f()
    except OSError as e: print(f'{what:26} {e.errno:3} {errno.errorcode[e.errno]:8} {type(e).__name__}')
t('open a missing file', lambda: open('config.yaml')); t('open a folder to write', lambda: open('d', 'w')); t('mkdir that exists', lambda: os.mkdir('d')); t('write to closed number 9', lambda: os.write(9, b'x'))
r, w = os.pipe(); os.set_blocking(r, False); t('read, nothing there yet', lambda: os.read(r, 1))
os.setuid(1000); t("open another user's file", lambda: open('secret'))
P
S lost; for w in '' '-u'; do python3 $w log.py > log.txt & p=$!; sleep 3; kill -9 $p; wait $p 2>/dev/null; echo "python3 $w log.py: exit code $?, $(wc -l < log.txt) lines, $(wc -c < log.txt) bytes"; done
PYTHONUNBUFFERED=1 python3 log.py > log.txt & p=$!; sleep 3; kill -9 $p; wait $p 2>/dev/null; echo "PYTHONUNBUFFERED=1: $(wc -l < log.txt) lines"
python3 log.py > log.txt & p=$!; sleep 3; kill $p; wait $p 2>/dev/null; echo "kill without -9: exit code $?, $(wc -l < log.txt) lines"
sed 's/print("step", step)/print("step", step, flush=True)/' log.py > logf.py; python3 logf.py > log.txt & p=$!; sleep 3; kill -9 $p; wait $p 2>/dev/null; echo "flush=True: $(wc -l < log.txt) lines"
S chunks; echo 'for i in range(1000): print("step", i)' > many.py; for w in '' '-u'; do strace -e trace=write -o t python3 $w many.py > o; echo "to a file, python3 $w: $(grep -c '^write(1' t) write calls: $(sed -n 's/.*= //p' t | head -3 | tr '\n' ' ') bytes in the file $(wc -c < o)"; done
sed 's/i)/i, flush=True)/' many.py > manyf.py; strace -e trace=write -o t python3 manyf.py > o; echo "to a file, flush=True: $(grep -c '^write(1' t) write calls"
PYTHONUNBUFFERED=1 strace -e trace=write -o t python3 many.py > o; echo "to a file, PYTHONUNBUFFERED=1: $(grep -c '^write(1' t) write calls"
echo 'import logging; logging.basicConfig(filename="l.txt", level=20); [logging.info("step %d", i) for i in range(1000)]' > lg.py; strace -e trace=write -o t python3 lg.py; echo "logging to a file, 1,000 lines: $(grep -c '^write(' t) write calls"
strace -e trace=write -o t python3 many.py | cat >/dev/null; echo "to a pipe: $(grep -c '^write(1' t) write calls"
script -qc "strace -e trace=write -o t python3 many.py" /dev/null >/dev/null; echo "to a terminal: $(grep -c '^write(1' t) write calls"; strace -e trace=write -o t python3 -c "import sys
for i in range(1000): print(i, file=sys.stderr)" 2>/dev/null; echo "stderr to a file: $(grep -c '^write(2' t) write calls"
S waiting; for q in ask ask_in_circles; do rm -f go; (while [ ! -e go ]; do sleep 0.01; done; echo Ana) | python3 $q.py > o & sleep 3; p=$(pgrep -f "python3 $q.py"); echo "$q: $(grep State /proc/$p/status | tr '\t' ' ')  CPU time $(awk '{printf "%.2f s", ($14+$15)/100}' /proc/$p/stat)  waits in $(cat /proc/$p/wchan)"; touch go; wait; cat o; done
S ctrl_c; python3 ctrl_c.py
S pieces_u; echo 'print("step", 1)' > one.py; python3 -c 'import io, sys; print("text part of sys.stdout collects", sys.stdout._CHUNK_SIZE, "default buffer", io.DEFAULT_BUFFER_SIZE)'; strace -e trace=write -o t python3 -u one.py > o; grep '^write(1' t
S torch_calls; strace -y -o t python3 -c 'import torch'; python3 torch_calls.py t $(python3 -c 'import os, sys, numpy, torch; print(*{os.path.dirname(os.__file__), os.path.dirname(os.path.dirname(numpy.__file__)), os.path.dirname(os.path.dirname(torch.__file__))})')
S ask_trace; (sleep 1; echo Ana) | strace -r -e trace=read,write -o t python3 ask.py >/dev/null; tail -4 t
S lines; python3 lines.py
S pieces; for s in 1 10 100 1000 10000 100000; do strace -e trace=write -o t python3 pieces.py $s go; echo "$s $(grep -c '^write(' t)"; done
