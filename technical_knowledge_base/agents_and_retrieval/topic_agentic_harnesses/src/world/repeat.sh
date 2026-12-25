#!/bin/bash
# usage: repeat.sh <coder|small>     Does the same piece of work come out the same twice? The ten practice tasks, twice in each of three ways, the same seeds. The server must be up; then: python3 -B repeat.py <model>
cd "$(dirname "$0")"; M=$1
for i in a b; do
  python3 -B runner.py rep_${M}_alone0_$i --model $M --set practice --runs 1 --side 1 temperature=0      # greedy, one at a time
  python3 -B runner.py rep_${M}_side0_$i  --model $M --set practice --runs 1 --side 10 temperature=0     # greedy, ten side by side
  python3 -B runner.py rep_${M}_side7_$i  --model $M --set practice --runs 1 --side 10 temperature=0.7   # as in the baselines
done
