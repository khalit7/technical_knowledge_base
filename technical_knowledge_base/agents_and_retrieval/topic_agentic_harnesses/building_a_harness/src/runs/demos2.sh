cd ~/tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/building_a_harness/src/run; O=~/kb_data/agents/l2/demos
timeout 120 python3 -B demo.py 2 drawer-cents 22 most_tokens=20000 > $O/tokens20_22.txt 2>&1
for s in 11 12 13 15 16 17 18; do timeout 150 python3 -B demo.py 2 same-code-twice $s most_calls=60 > $O/circle_$s.txt 2>&1; done
