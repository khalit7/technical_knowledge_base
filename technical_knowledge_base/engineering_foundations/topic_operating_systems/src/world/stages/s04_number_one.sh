# Lesson 4: process number 1 of a container. Our container is told to stop from outside with SIGTERM, as "docker stop" does (it waits here 3 s, then sends SIGKILL).
# RUN: plain bash s04_number_one.sh
try() {   # name of the case, flags of the box, then the command
    echo "-- $1"; local n=$NAME-one-$$ flags=$2; shift 2
    "$LAB/box" -n $n -x "--env=PYTHONDONTWRITEBYTECODE=1 $flags" -- "$@" > out.txt 2>&1 & local job=$!
    for i in $(seq 100); do grep -q ready out.txt && break; sleep 0.1; done
    local a=$(date +%s%N); docker stop -t 3 $n > /dev/null; wait $job
    grep -v ready out.txt; echo "   stopped after about $(( ($(date +%s%N) - a + 500000000) / 1000000000 )) s"
}
try 'python without a handler, as number 1: SIGTERM does nothing' '' python3 -c "import time; print('ready', flush=True); time.sleep(100)"
try 'the same with --init: a small program is number 1 and passes the signal on' --init python3 -c "import time; print('ready', flush=True); time.sleep(100)"
try 'python with a handler, as number 1' '' python3 -c "
import signal, sys, time
signal.signal(signal.SIGTERM, lambda n, f: sys.exit('I was asked to stop, checkpoint saved'))
print('ready', flush=True); time.sleep(100)"
try 'the same program, but a shell script is number 1: the shell does not pass it on' '' sh -c "python3 -c \"
import signal, sys, time
signal.signal(signal.SIGTERM, lambda n, f: sys.exit('I was asked to stop, checkpoint saved'))
print('ready', flush=True); time.sleep(100)\"; echo the shell goes on"
