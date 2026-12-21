#!/bin/sh
D=~/kb_data/swe/review_work/expert_l1; P=~/kb_data/swe/venv/bin/python
run() { # name, extra docker args, target
 sg docker -c "docker run -d --rm --name $1 --cpuset-cpus 12-15 -e THREADS=40 -v $D/conc_app.py:/lab/conc_app.py:ro -w /lab $2 swe-world-app:1 uvicorn conc_app:app --host 0.0.0.0 --port 18330 --log-level warning" >/dev/null
 sleep 5; IP=$(sg docker -c "docker inspect -f {{.NetworkSettings.IPAddress}} $1" | tr -d " \n"); [ -z "$IP" ] && IP=127.0.0.1; echo "target $IP"
 (sleep 6; sg docker -c "docker stats --no-stream --format '{{.Name}} cpu={{.CPUPerc}} mem={{.MemUsage}}' $1") &
 echo "== $1 ($2)"; nice -n 10 taskset -c 2,3 $P $D/openloop.py $IP:18330 /wait/def 600 10
 wait; sg docker -c "docker rm -f -v $1" >/dev/null
}
run exl1-host-noseccomp "--network host --security-opt seccomp=unconfined"
