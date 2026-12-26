#!/bin/sh
# Runs measure.py in a fresh, sealed container of the course's world:  sh lesson4/run.sh [names]   (puzzle, live and moves take a minute or more each, because the times to live are real)
# Prints every run and writes out/<name>.json beside this file. NAME=proto-<you>-1 names the container.
cd "$(dirname "$0")" && H=$PWD && W=$(cd ../../../src/world && pwd); mkdir -p out
nice -n 15 docker run --rm --init --name "${NAME:-proto-l4-1}" --network none --cap-add NET_ADMIN --cap-add NET_RAW --cap-add SYS_ADMIN --memory 1g --cpus 2 \
  --user 0 -v "$W":/world:ro -v "$H":/mine:ro -v "$H/out":/out -e PYTHONDONTWRITEBYTECODE=1 -e PYTHONPATH=/world:/world/services:/mine proto-world:2 sh -c 'python /mine/measure.py "$@"; C=$?; chown '"$(id -u):$(id -g)"' /out/*.json; exit $C' measure "$@"
