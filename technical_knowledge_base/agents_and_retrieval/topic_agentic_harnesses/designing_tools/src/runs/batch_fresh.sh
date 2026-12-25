#!/bin/bash
# Full descriptions and the plain finch at the same time on one server (card 0, lock bench), runs 11 to 15, in two holds. Whoever waited before us gets the card first.
cd ~/kb_data/agents/l3; export KB_SCRATCH=~/kb_data/inference/scratch; L=~/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh; HELD=0
close() { [ $HELD = 1 ] && { ./serve0_l3.sh stop; sh $L release bench agents-l3; HELD=0; date +%T; }; }; trap close EXIT
turn() { for p in $(ps -eo pid,args | awk '/lock\.sh acquire bench/ && !/awk/ && !/agents-l3/ {print $1}'); do while kill -0 $p 2>/dev/null; do sleep 5; done; done; }
go() { turn; sh $L acquire bench agents-l3 14000 || exit 1; HELD=1; date +%T
  for i in $(seq 30); do [ "$(nvidia-smi -i 0 --query-gpu=memory.used --format=csv,noheader,nounits)" -lt 500 ] && break; sleep 2; done; ./serve0_l3.sh start raw || exit 1
  python3 -B run_fresh.py full test $1 $2 & a=$!; python3 -B run_fresh.py plain test $1 $2 & b=$!; wait $a; ra=$?; wait $b; rb=$?; close; [ $ra$rb = 00 ] || { echo "RUN FAILED $ra $rb"; exit 1; }; }
go 11 3; go 14 2; echo FRESHDONE
