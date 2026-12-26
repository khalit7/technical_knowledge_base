#!/bin/sh
# Every stage once, two at a time, output to out/ (about 4 minutes)
cd "$(dirname "$0")/.." && ls stages/s*.py | xargs -P 2 -I{} sh -c 'KEEP=1 NAME=${NAME:-proto-world}-$(basename {} .py) sh run.sh {} >/dev/null 2>&1 && echo "ok   {}" || echo "FAIL {}"'
