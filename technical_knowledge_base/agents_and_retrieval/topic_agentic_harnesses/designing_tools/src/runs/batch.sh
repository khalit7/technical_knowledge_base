#!/bin/bash
# All runs of lesson 3. Holds the lock gpu1 for at most about 22 minutes at a time, then lets others in. Can be started again.
cd ~/kb_data/agents/l3; export KB_SCRATCH=~/kb_data/inference/scratch; L=~/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh; HELD=0
close() { [ $HELD = 1 ] && { ./serve_l3.sh stop; sh $L release gpu1 agents-l3; HELD=0; }; }; trap close EXIT
open() { sh $L acquire gpu1 agents-l3 14000 || exit 1; HELD=1; for i in $(seq 30); do [ "$(nvidia-smi -i 1 --query-gpu=memory.used --format=csv,noheader,nounits)" -lt 500 ] && break; sleep 2; done; ./serve_l3.sh start raw || exit 1; T0=$SECONDS; }
go() { [ $((SECONDS-T0)) -gt 1140 ] && { close; sleep 25; open; }; date +%T; python3 -B run3.py "$@" || exit 1; }
open; [ -e sizes.json ] || python3 -B sizes.py || exit 1
for s in plain list_a list_b shell part terse helpful bare full; do go $s practice; done
[ -e chosen.json ] || python3 -B choose.py || exit 1
for s in $(python3 -c "import json;print(*json.load(open('chosen.json'))['chosen'])"); do go $s test; done
go plain test 6
close; python3 -B count3.py practice; python3 -B count3.py test; echo ALLDONE
