#!/bin/bash
# loop.sh <holds> <minutes> <name> ...: hold after hold of card 1 until every named job file is answered
n=$1; m=$2; shift 2; cd "$(dirname "$0")" || exit 1
for i in $(seq "$n"); do
  left=(); for x in "$@"; do python3 -c "
import json,os,sys; b=os.path.expanduser('~/kb_data/rag/l16'); p=f'{b}/answers/$x.json'; a=json.load(open(p)) if os.path.exists(p) else {}
sys.exit(all(json.loads(l)['key'] in a for l in open(f'{b}/jobs/$x.jsonl')))" && left+=("$x"); done
  [ ${#left[@]} = 0 ] && { echo ALL DONE; exit 0; }
  echo "hold $i: ${left[*]}"; bash gpu.sh "$m" "${left[@]}" || { echo FAILED hold $i; exit 1; }; sleep 25
done; echo HOLDS USED UP
