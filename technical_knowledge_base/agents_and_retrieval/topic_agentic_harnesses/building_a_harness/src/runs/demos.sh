cd ~/tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/building_a_harness/src/run; O=~/kb_data/agents/l2/demos; mkdir -p $O
for s in 21 22 23; do timeout 60 python3 -B demo_one.py closing-time $s > $O/one_$s.txt 2>&1; done
for s in 21 22 23; do timeout 120 python3 -B demo.py 1 closing-time $s > $O/loop1_$s.txt 2>&1; done
for s in 21 22 23; do timeout 60 python3 -B demo.py 2 five-cents $s test=1 > $O/world_$s.txt 2>&1; done
for s in 21 22; do timeout 120 python3 -B demo.py 2 closing-time $s > $O/loop2_$s.txt 2>&1; done
timeout 120 python3 -B demo.py 2 drawer-cents 21 stop_after=12 > $O/person_21.txt 2>&1
timeout 120 python3 -B demo.py 2 closing-time 21 most_calls=3 > $O/calls_21.txt 2>&1
timeout 200 python3 -B demo.py 2 drawer-cents 22 most_tokens=60000 > $O/tokens_22.txt 2>&1
timeout 200 python3 -B demo.py 2 drawer-cents 23 most_seconds=8 > $O/seconds_23.txt 2>&1
tail -n 2 $O/*.txt | cut -c1-200
