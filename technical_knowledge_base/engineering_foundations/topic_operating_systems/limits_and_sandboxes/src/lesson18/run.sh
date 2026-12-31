#!/bin/bash
# bash run.sh [rights|setuid|files|filter|guest|cgro|tail|time|attack|bound|why137|stderr|shm|logs|network|limits|final]   the smaller runs of lesson 18; out/<name>.txt keeps what each printed. walls.py makes the 32 big ones.
# Only containers of our own (os-l18-...), each with hard limits; what needs root over a kernel runs in the course's virtual machine.
cd "$(dirname "$0")" || exit 1; W=$HOME/kb_data/os/review_work/l18; O=$PWD/out; mkdir -p out $W/g $W/p; cp *.py guest.sh by_hand.sh $W/g; I=python:3.13-slim; N=os-l18
part() { [ -z "$1" ] || [ "$1" = "$2" ]; }; LIM="--memory 200m --memory-swap 200m --pids-limit 50 --cpus 1"; ME="$(id -u):$(id -g)"
fresh() { rm -rf $W/p; mkdir -p $W/p/box; for d in $W/p $W/p/box; do cp generated.py rights.py $d; printf '0.91\n0.93\n0.89\n' > $d/results.csv; done; printf 'API_KEY=not-a-real-key\n' > $W/p/.env; echo secret > $W/p/private.txt; chmod 600 $W/p/private.txt; }
d() { while [ -n "$(docker ps -aq --filter name=$N-a)" ]; do sleep .2; done; docker run --rm --name $N-a $LIM --network none "$@"; }
part "$1" rights && { echo "== on the PC, user 1000"; grep CapEff /proc/self/status
  fresh; echo "== root, Docker's default"; d -v $W/p:/work $I python3 /work/rights.py; echo "on the PC: private.txt belongs to user $(stat -c %u $W/p/private.txt)"
  fresh; echo "== root, --cap-drop ALL"; d --cap-drop ALL -v $W/p:/work $I python3 /work/rights.py
  fresh; echo "== --user 1000"; d --user $ME -v $W/p:/work $I python3 /work/rights.py; } > out/rights.txt 2>&1
part "$1" setuid && { S='cp /usr/bin/id /usr/local/bin/id0; chmod 4755 /usr/local/bin/id0; sleep 20'
  for x in "" "--security-opt no-new-privileges"; do docker run -d --rm --name $N-a $LIM --network none $x $I sh -c "$S" > /dev/null; sleep 1; echo "== ${x:-default}"; docker exec $N-a ls -l /usr/local/bin/id0 | cut -c1-20; docker exec --user 1000 $N-a id0; docker rm -f $N-a > /dev/null; sleep .5; done; } > out/setuid.txt 2>&1
part "$1" files && { fresh; d --user $ME --read-only --tmpfs /tmp:size=50m -v $W/p/box:/work:ro $I sh -c 'ls -A /work; for f in /work/results.csv /etc/new /var/tmp/new /tmp/new; do echo x 2>/dev/null >> $f && echo "$f ok"; done; head -c 60000000 /dev/zero > /tmp/big; stat -c "%s bytes in /tmp/big" /tmp/big'; } > out/files.txt 2>&1
part "$1" filter && { d -v $W/g:/w:ro $I python3 /w/filter.py; echo "== probe, root"; d -v $W/g:/w:ro $I python3 /w/probe.py; echo "== probe, user 1000"; d --user $ME -v $W/g:/w:ro $I python3 /w/probe.py; } > out/filter.txt 2>&1
part "$1" guest && ~/kb_data/os/lab/guest -d $W/g -t 60 -- 'sh guest.sh' 2>&1 | tr -d '\r' | sed 's/\x1b\[[0-9;]*m//g' | sed '/=== end/q' > out/guest.txt
part "$1" limits && { for x in "$LIM" "--memory 3g --memory-swap 3g --pids-limit 400 --cpus 2.5 --cpu-shares 512"; do echo "== $x"; docker run --rm --name $N-a $x --network none $I sh -c 'cd /sys/fs/cgroup; for f in memory.max memory.swap.max pids.max cpu.max cpu.weight; do echo "$f: $(cat $f)"; done'; done
  echo "== where"; docker run -d --rm --name $N-a $LIM --network none $I sleep 20 > /dev/null; cat /proc/$(docker inspect -f '{{.State.Pid}}' $N-a)/cgroup | sed -E 's/docker-[0-9a-f]+/docker-5f22.../'; docker exec $N-a cat /proc/self/cgroup; docker rm -f $N-a > /dev/null; } > out/limits.txt 2>&1
part "$1" cgro && d $I sh -c 'echo max > /sys/fs/cgroup/memory.max; cat /sys/fs/cgroup/memory.max' > out/cgro.txt 2>&1
part "$1" tail && docker run --rm --name $N-a --memory 200m --memory-swap 200m --pids-limit 50 --cpus 1 $I sh -c 'cd /sys/fs/cgroup; tail memory.max memory.swap.max pids.max cpu.max' > out/tail.txt 2>&1
part "$1" time && { L='while True: pass'; up() { docker ps -q --filter name=$N-t | wc -l; }
  echo "== timeout around docker, 3 s"; (sleep 9; docker rm -f $N-t) > /dev/null 2>&1 & s=$SECONDS; timeout 3 docker run --rm --name $N-t $LIM --network none $I python3 -c "$L"; echo "exit $? after about $((SECONDS-s)) s (removed from outside after 9)"; wait; sleep 1
  echo "== timeout -s KILL around docker, 3 s"; s=$SECONDS; timeout -s KILL 3 docker run --rm --name $N-t $LIM --network none $I python3 -c "$L"; echo "exit $? after about $((SECONDS-s)) s"; sleep 2; echo "containers 2 seconds later: $(up)"; docker rm -f $N-t > /dev/null; sleep 1
  echo "== timeout inside"; s=$SECONDS; docker run --rm --name $N-t $LIM --network none $I timeout -k 1 3 python3 -c "$L"; echo "exit $? after about $((SECONDS-s)) s"; echo "containers: $(up)"
  echo "== inside, a program that ignores TERM and leaves children"; s=$SECONDS; docker run --rm --name $N-t $LIM --network none $I timeout -k 1 3 python3 -c "
import os, signal
signal.signal(signal.SIGTERM, signal.SIG_IGN)
for _ in range(3):
    if os.fork() == 0: os.setsid(); break
while True: pass"; echo "exit $? after about $((SECONDS-s)) s"; echo "containers: $(up)"; } > out/time.txt 2>&1
part "$1" logs && { echo "== log driver none, output cut"; docker run --rm --name $N-a $LIM --network none --log-driver none $I timeout -k 1 3 python3 -c "while True: print('x' * 99)" | head -c 100000 | wc -c; sleep 4; echo "left: $(docker ps -q --filter name=$N-a | wc -l)"
  echo "== unlimited, 2 seconds"; docker run --rm --name $N-a $LIM --network none --log-opt max-size=20m $I timeout -k 1 2 python3 -c "while True: print('x' * 99)" | wc -c; } > out/logs.txt 2>&1
part "$1" attack && { cat > $W/g/attack.py <<'P'
import os, signal, time
for s in ("KILL", "STOP", "TERM"):
    os.kill(1, getattr(signal, "SIG" + s)); time.sleep(.5); print("sent", s, "to number 1; I am still here", flush=True)
while True: pass
P
  s=$SECONDS; d -v $W/g:/w:ro $I timeout -k 1 4 python3 /w/attack.py; echo "exit $? after about $((SECONDS-s)) s"; echo "containers: $(docker ps -q --filter name=$N-a | wc -l)"; } > out/attack.txt 2>&1
part "$1" bound && { for x in "--user 1000" "--user 1000 --cap-drop ALL"; do echo "== $x"; d $x $I grep -E 'CapEff|CapBnd' /proc/self/status; done; } > out/bound.txt 2>&1
part "$1" why137 && { why() { docker inspect -f 'exit {{.State.ExitCode}}, OOMKilled {{.State.OOMKilled}}' $N-a; docker rm $N-a > /dev/null; }; R="docker run --name $N-a $LIM --network none"
  echo "== memory"; $R $I python3 -c "b'x' * 1_000_000_000"; why; echo "== timeout"; $R $I timeout -s KILL 2 python3 -c 'while True: pass'; why; } > out/why137.txt 2>&1
part "$1" stderr && { X="import sys; sys.stderr.write('x' * 300_000)"
  echo "without 2>&1: $( (d $I python3 -c "$X" | head -c 100000) 2>&1 | wc -c)"; echo "with 2>&1: $(d $I python3 -c "$X" 2>&1 | head -c 100000 | wc -c)"; set -o pipefail; d $I python3 -c "$X" 2>&1 | head -c 100000 > /dev/null; echo "exit when cut $?"; set +o pipefail; } > out/stderr.txt 2>&1
part "$1" shm && d --user $ME --read-only --tmpfs /tmp:size=50m $I sh -c 'head -c 80000000 /dev/zero > /dev/shm/big; stat -c "%s bytes in /dev/shm" /dev/shm/big; grep ^shmem /sys/fs/cgroup/memory.stat; cat /proc/self/attr/current' > out/shm.txt 2>&1
part "$1" network && { P='import socket; print([n for _, n in socket.if_nameindex()]); s = socket.create_connection(("example.com", 443), 3); print("connected")'
  echo "== default"; docker run --rm --name $N-a $LIM $I python3 -c "$P"; echo "== none"; d $I python3 -c "$P" 2>&1 | sed -n '1p;$p'; } > out/network.txt 2>&1
part "$1" final && { fresh; cp generated.py $W/p/box/; cat final.sh > $W/p/final.sh; (cd $W/p; sed "s/--rm/--rm --name $N-f/" final.sh | bash; echo "exit $?"); } > out/final.txt 2>&1
tail -n +1 out/${1:-*}.txt
