#!/bin/bash
# usage: baselines.sh <coder|small> [runs]     The four baselines on the test set, five runs a task. The server must be up. Can be repeated: what is done is skipped.
cd "$(dirname "$0")"; M=$1; R=${2:-5}
export KB_SCRATCH=~/kb_data/inference/scratch; L=../../../../../.claude/skills/explainer-page/scripts/lock.sh
go(){ sh $L touch gpu1 agents-world; python3 -B runner.py "$@"; }
go loop_$M  --model $M --runs $R                              # the plain loop
go one_$M   --model $M --runs $R most_calls=1                 # one tool call, then it is stopped
go paste_$M --model $M --runs $R tools= most_calls=0 paste=1  # no tools: the code stands in the message, one reply with a patch
