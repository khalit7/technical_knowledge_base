#!/bin/bash
# The rest of lesson 3's test runs, on card 0 under the lock bench. Each hold: one set-up, then as many whole runs (seeds) of the plain finch as fit into about 20 minutes; so plain shares its holds with the others. Can be started again.
cd ~/kb_data/agents/l3; export KB_SCRATCH=~/kb_data/inference/scratch; L=~/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh; HELD=0; P=6
close() { [ $HELD = 1 ] && { ./serve0_l3.sh stop; sh $L release bench agents-l3; HELD=0; date +%T; }; }; trap close EXIT
open() { sh $L acquire bench agents-l3 14000 || exit 1; HELD=1; T0=$SECONDS; date +%T
  for i in $(seq 30); do [ "$(nvidia-smi -i 0 --query-gpu=memory.used --format=csv,noheader,nounits)" -lt 500 ] && break; sleep 2; done; ./serve0_l3.sh start raw || exit 1; }
plain() { while [ $P -le 10 ] && [ $((SECONDS-T0)) -lt 960 ]; do python3 -B run3.py plain test $P 1 || exit 1; echo "plain, run $P done"; P=$((P+1)); done; }
for s in part full; do open; python3 -B run3.py $s test || exit 1; plain; close; sleep 25; done
while [ $P -le 10 ]; do open; plain; close; sleep 25; done
python3 -B count3.py test; echo ALLDONE
