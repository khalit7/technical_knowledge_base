#!/bin/sh
# runs2.sh: the second round of lesson 6's card-0 holds (runs.sh's wren2 hold timed out waiting for the lock): one hold of about 6 minutes.
# GQA with 2 and 4 key-value heads and MLA with a 128-number latent, three seeds each; uptraining at the first run's peak learning rate.
H=$(cd "$(dirname "$0")" && pwd); G="$H/gpu0.sh"; PY=${PY:-$HOME/kb_data/llm_training/venv/bin/python}
cd "$H" || exit 1
sh "$G" arch-l6 sh -c "for v in gqa2 gqa4 mla128; do for s in 0 1 2; do $PY train_wren.py \$v \$s; done; done; for s in 0 1 2; do for kv in 2 1 8; do $PY train_wren.py uptrain \$s \$kv 153 hi; done; done"
