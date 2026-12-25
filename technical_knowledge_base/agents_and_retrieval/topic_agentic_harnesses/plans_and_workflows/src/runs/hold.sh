#!/bin/bash
# usage: CARD=1 LOCK=gpu1 hold.sh small|coder [most seconds to wait]     One hold of one card, at most 20 minutes. Run it again to go on: what is done is skipped. Prints ALLDONE when nothing is left.
export KB_SCRATCH=~/kb_data/inference/scratch CARD=${CARD:-1}; LOCK=${LOCK:-gpu1}; L=~/tech_knowledge_base/.claude/skills/explainer-page/scripts/lock.sh; M=$1
# fair turns (asked by the lead, 25 Dec): do not even queue while agents-l7 waits for this lock
while pgrep -f "lock.sh acquire $LOCK agents-l7" >/dev/null; do sleep 30; done
cd ~/kb_data/agents/l8; sh $L acquire $LOCK agents-l8 ${2:-28800} || exit 1; echo "$(date +%T) held $LOCK for $M"; T0=$(date +%s)
up=0; trap '[ $up = 1 ] && ./serve_l8.sh stop; kill $k 2>/dev/null; sh $L release $LOCK agents-l8; date +%T' EXIT
(while sleep 300; do sh $L touch $LOCK agents-l8; done) & k=$!
./serve_l8.sh start $M || exit 1; up=1
left() { echo $((1060 - $(date +%s) + T0)); }
go() { [ $(left) -gt 20 ] || return 3; nice -n 15 python3 -B run8.py $M 8028 $(left) "$@"; }
if [ $M = small ]; then go practice 11-15 path1 path2 todo1 todo2 || exit; fi
P=$(python3 choose.py path) && Q=$(python3 choose.py todo) || exit 1; echo "chosen: $P $Q"
go test 21-25 $P || exit
go test $([ $M = small ] && echo 21-25 || echo 21-23) plain $Q || exit    # coder: three seeds, rule in PROGRESS
if [ $M = small ]; then go planted 21-30 right wrong plain || exit; fi   # coder: planted plans left out (25 Dec, 20:00): the plan had them only 'if there is time', and three others wait for this card
echo ALLDONE
