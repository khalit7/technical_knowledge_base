# the second reader: practice, choice of wordings (PLAN.md), the counted runs, code; an arm whose file exists is skipped
R=4b; g=~/kb_data/rag/l14/gen
for a in memory loop:A loop:B loop:C one3:P one3:Q; do f=$(echo $a | tr : -); [ -s $g/$R.practice.$f.json ] || $PY run.py $R practice $a || exit 1; done
$PY choose.py 4b
for t in "count loop" "count same" "count one3 one15 memory" "claims loop one3" "code grep search both" "count one6"; do set -- $t; k=$1; shift; for a in "$@"; do [ -s $g/$R.$k.$a.json ] || $PY run.py $R $k $a; done; done
