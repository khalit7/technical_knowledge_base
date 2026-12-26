#!/bin/sh
# Runs measure.py (or another script of this folder) in a fresh, sealed container of the course's world:  sh lesson10/run.sh [names]    S=crowd.py sh lesson10/run.sh
# Prints every run and writes out/<name>.json beside this file. NAME=proto-<you>-1 names the container. All runs: about 20 minutes, because the lesson's 60 and 90 seconds are real.
cd "$(dirname "$0")" && H=$PWD && W=$(cd ../../../src/world && pwd); mkdir -p out
nice -n 15 docker run --rm --init --name "${NAME:-proto-l10-1}" --network none --cap-add NET_ADMIN --cap-add NET_RAW --cap-add SYS_ADMIN --memory 1g --cpus 2 \
  --user 0 -v "$W":/world:ro -v "$H":/mine:ro -v "$H/out":/out -e PYTHONDONTWRITEBYTECODE=1 -e PYTHONPATH=/world:/world/services:/mine proto-world:2 sh -c 'python "/mine/$0" "$@"; C=$?; chown '"$(id -u):$(id -g)"' /out/*; exit $C' "${S:-measure.py}" "$@"
