#!/bin/sh
# Runs measure.py (or another script of this folder) in a fresh, sealed container of the course's world:  sh lesson22/run.sh [names]    S=other.py sh lesson22/run.sh
# Prints every run and writes out/<name>.json beside this file. NAME=proto-<you>-1 names the container.
cd "$(dirname "$0")" && H=$PWD && W=$(cd ../../../src/world && pwd); mkdir -p out
nice -n 15 docker run --rm --init --name "${NAME:-proto-l22-1}" --network none --cap-add NET_ADMIN --cap-add NET_RAW --cap-add SYS_ADMIN --memory 1g --cpus 2 \
  --user 0 -v "$W":/world:ro -v "$H":/mine:ro -v "$H/out":/out -e PYTHONDONTWRITEBYTECODE=1 -e PYTHONPATH=/world:/world/services:/mine proto-world:2 sh -c 'python "/mine/$0" "$@"; C=$?; chown '"$(id -u):$(id -g)"' /out/*; exit $C' "${S:-measure.py}" "$@"
