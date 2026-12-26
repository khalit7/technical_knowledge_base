#!/bin/sh
# Runs one script of the world in a fresh, sealed container:  sh run.sh stages/s00_whole_trip.py [arguments]
# KEEP=1 also writes what it printed to out/<script>.txt. NAME=proto-<you>-1 names the container. MORE="-v /my/folder:/mine:ro" adds docker options.
cd "$(dirname "$0")" && W=$PWD; S=${1:?which script}; O=out/$(basename "$S" .py).txt; mkdir -p out
go() { nice -n 15 docker run --rm --init --name "${NAME:-proto-world-1}" --network none --cap-add NET_ADMIN --cap-add NET_RAW --cap-add SYS_ADMIN --memory 1g --cpus 2 ${MORE:-} -v "$W":/world:ro -e PYTHONPATH=/world:/world/services proto-world:2 python "$@"; }
if [ -n "${KEEP:-}" ]; then go "$@" > "$O" 2>&1; C=$?; cat "$O"; exit $C; else go "$@"; fi
