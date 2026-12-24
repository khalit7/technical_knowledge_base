# second change of PLAN.md: the two other wordings on the counted questions, each with its own matched single search; resumable
for a in loop:B loop:C same:B same:C; do f=$(echo $a | tr : -); [ -s ~/kb_data/rag/l14/gen/$R.count.$f.json ] || $PY run.py $R count $a; done
