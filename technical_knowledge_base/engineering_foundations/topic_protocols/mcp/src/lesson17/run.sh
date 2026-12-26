#!/bin/sh
# Runs measure.py in a fresh, sealed container of the course's world (no network):  sh lesson17/run.sh [names]
# Prints every run and writes out/<name>.json beside this file. NAME=proto-<you>-1 names the container.
cd "$(dirname "$0")" && H=$PWD && W=$(cd ../../../src/world && pwd); mkdir -p out
nice -n 15 docker run --rm --init --name "${NAME:-proto-l17-1}" --network none --memory 1g --cpus 2 \
  -v "$W":/world:ro -v "$H":/mine:ro -v "$H/out":/out -e PYTHONDONTWRITEBYTECODE=1 proto-world:2 sh -c 'python /mine/measure.py "$@"; C=$?; chown '"$(id -u):$(id -g)"' /out/*; exit $C' x "$@"
