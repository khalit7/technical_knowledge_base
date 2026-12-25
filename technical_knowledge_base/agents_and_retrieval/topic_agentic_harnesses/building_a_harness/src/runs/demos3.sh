# the full program (loop_2.py of fix list 1) on real tasks; the server must run
cd ~/tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/building_a_harness/src/run; O=~/kb_data/agents/l2/demos/v2; mkdir -p $O
d() { n=$1; shift; timeout 90 python3 -B demo.py 2 "$@" > $O/$n.txt 2>&1; }
d person_21 drawer-cents 21 stop_after=12
for s in 21 22 23; do d world_$s five-cents $s test=1 & d loop2_$s closing-time $s & done; wait
d calls_21 closing-time 21 most_calls=3 & d tokens_22 drawer-cents 22 most_tokens=20000 & d seconds_23 drawer-cents 23 most_seconds=8 & wait
for s in 11 13 16; do d circle_$s same-code-twice $s most_calls=60 & done; wait
tail -n 2 $O/*.txt | cut -c1-160
