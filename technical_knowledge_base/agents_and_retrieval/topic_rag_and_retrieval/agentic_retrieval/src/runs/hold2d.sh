# hold2c.sh, then what is left of hold2.sh
$PY demo.py > out/demo.txt; cat out/demo.txt
# second change of PLAN.md: the two other wordings on the counted questions, each with its own matched single search; resumable
for a in loop:B loop:C same:B same:C; do f=$(echo $a | tr : -); [ -s ~/kb_data/rag/l14/gen/$R.count.$f.json ] || $PY run.py $R count $a; done
# the counted runs of the 7B, in the order of the plan; an arm whose file exists is skipped, so a stopped hold can go on
for t in "count loop" "count same" "count memory one3 one6 one15 loop1 loop2 loop3" "claims loop one3" "code grep search both"; do set -- $t; k=$1; shift; for a in "$@"; do [ -s ~/kb_data/rag/l14/gen/$R.$k.$a.json ] || $PY run.py $R $k $a; done; done
for i in 1 2 3; do for a in loop one3 loop:nocache one3:nocache; do f=$(echo $a | tr : -); d=~/kb_data/rag/l14/gen/bill; mkdir -p $d; [ -s $d/$R.$f.$i.json ] || { $PY run.py $R bill $a && mv ~/kb_data/rag/l14/gen/$R.bill.$f.json $d/$R.$f.$i.json; }; done; done
