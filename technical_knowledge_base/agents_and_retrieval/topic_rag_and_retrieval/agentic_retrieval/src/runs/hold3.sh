# third change of PLAN.md: the claims and the bill with wording C, and the bill of one search with 15 passages; then what is left of hold2.sh
d=~/kb_data/rag/l14/gen
[ -s $d/$R.claims.loop-C.json ] || $PY run.py $R claims loop:C
for i in 1 2 3; do for a in loop:C one15 loop:C:nocache; do f=$(echo $a | tr : -); [ -s $d/bill/$R.$f.$i.json ] || { $PY run.py $R bill $a && mv $d/$R.bill.$f.json $d/bill/$R.$f.$i.json; }; done; done
bash hold2.sh
