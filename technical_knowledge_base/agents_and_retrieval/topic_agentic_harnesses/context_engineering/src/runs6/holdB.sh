#!/bin/bash
cd ~/kb_data/agents/l6; export KB_SCRATCH=~/kb_data/inference/scratch; L=~/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh; P="nice -n 15 python3 -B"
sh $L acquire gpu1 agents-l6 14400 || exit 1; date; ./serve6.sh start 32768 || { sh $L release gpu1 agents-l6; exit 1; }
cp whole.json whole_holdA.json; $P replay.py whole; $P run6.py cap2000 test 5 60 cap=2000; $P run6.py cap500 test 5 780 cap=500; ./serve6.sh stop; sh $L touch gpu1 agents-l6
./serve6.sh start 44589 && { $P run6.py pracpad practice 1 90 pad=1; $P run6.py pad test 5 660 pad=1; }
./serve6.sh stop; sh $L release gpu1 agents-l6; date; echo HOLD B DONE
