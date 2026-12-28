#!/bin/bash
# what each of the two files says, in the order in which they were written (first: the kernel for exactly 32 rows, second: for any number), and the time of the large tensor. usage (inside the card's lock): files.sh <starts>
for i in $(seq $1); do rm -rf "$TORCHINDUCTOR_CACHE_DIR"; o=$(python small_first.py 32 64 2>/dev/null | grep right); echo "$(find "$TORCHINDUCTOR_CACHE_DIR" -name '*.best_config' -printf '%T@ %p\n' | sort -n | cut -d' ' -f2 | xargs grep -ohE '"XBLOCK": [0-9]+' | tr '\n' ' ')| $o"; done
