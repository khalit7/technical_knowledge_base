# fourth change of PLAN.md. The bill comes first, so that it is complete if the hold is cut.
d=~/kb_data/rag/l14/gen
$PY demo.py > out/demo_live.txt; cat out/demo_live.txt
for a in loop:C one3; do for i in 1 2 3; do f=$(echo $a | tr : -); [ $a = one3 ] && i=$((i+3)); [ -s $d/bill/$R.$f.$i.json ] || { $PY run.py $R bill $a && mv $d/$R.bill.$f.json $d/bill/$R.$f.$i.json; }; done; done
[ -s $d/$R.claims.loop-C.json ] || $PY run.py $R claims loop:C
for i in 1 2 3; do [ -s $d/bill/$R.one15.$i.json ] || { $PY run.py $R bill one15 && mv $d/$R.bill.one15.json $d/bill/$R.one15.$i.json; }; done
