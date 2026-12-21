#!/bin/sh
# Under the docker lock (owner exl1): threads@600 through Docker's published port vs the container's own address.
D=~/kb_data/swe/review_work/expert_l1; P=~/kb_data/swe/venv/bin/python
sg docker -c "docker run -d --rm --name exl1-thr --cpuset-cpus 12-15 --cpus 4 --memory 1g -e THREADS=40 -v $D/conc_app.py:/lab/conc_app.py:ro -w /lab -p 127.0.0.1:18320:8000 swe-world-app:1 uvicorn conc_app:app --host 0.0.0.0 --port 8000 --log-level warning"
sleep 5
IP=$(sg docker -c "docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' exl1-thr"); echo "ip $IP"
for i in 1 2; do
 echo "published port:"; nice -n 10 taskset -c 2,3 $P $D/openloop.py 127.0.0.1:18320 /wait/def 600 10
 echo "container ip:";   nice -n 10 taskset -c 2,3 $P $D/openloop.py $IP:8000 /wait/def 600 10
done
sg docker -c "docker rm -f -v exl1-thr"
