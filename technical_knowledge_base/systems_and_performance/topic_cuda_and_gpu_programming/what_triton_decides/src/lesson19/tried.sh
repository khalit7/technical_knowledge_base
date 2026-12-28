#!/bin/bash
# what the search measured: new starts of tried.py, each with an empty folder. usage (inside the card's lock): tried.sh <starts> <rows> <rows>
n=$1; shift; for i in $(seq $n); do rm -rf "$TORCHINDUCTOR_CACHE_DIR"; echo "start $i"; TORCH_LOGS=+torch._inductor.runtime.triton_heuristics python tried.py "$@"; done
