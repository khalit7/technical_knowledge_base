#!/bin/sh
# Re-run every measurement of the containers page on Docker Desktop's Linux VM (kernel 5.10).
# Image kb-os-cont:1 (exp/Dockerfile: the shared kb-os-lab:1 plus busybox, tini, dumb-init). Containers os-cont-*,
# always --rm, never --privileged. Extra rights are per experiment and stated: CAP_SYS_ADMIN to create namespaces;
# seccomp=unconfined where Docker 20.10's default profile blocks the call being taught (pivot_root).
# The cgroup, capability, user namespace, seccomp and io_uring runs are in lesson 18's folder (limits_and_sandboxes/src).
set -e
cd "$(dirname "$0")"
docker image inspect kb-os-cont:1 > /dev/null 2>&1 || docker build -t kb-os-cont:1 exp
R="docker run --rm --cpus 1 --memory 1500m -v $PWD/exp:/exp:ro"
sh exp/env.sh > raw/env.txt 2>&1
$R --name os-cont-mini --cap-add SYS_ADMIN --security-opt seccomp=unconfined kb-os-cont:1 sh /exp/minictr.sh > raw/minictr.txt 2>&1
$R --name os-cont-cost --cap-add SYS_ADMIN --security-opt seccomp=unconfined kb-os-cont:1 sh /exp/cost.sh > raw/cost.txt 2>&1
sh exp/stop_matrix.sh > raw/stop_matrix.txt 2>&1
sh exp/image.sh > raw/image.txt 2>&1
sh exp/runtime.sh > raw/runtime.txt 2>&1
python3 redact.py raw
python3 gen_data.py && python3 recompute.py
