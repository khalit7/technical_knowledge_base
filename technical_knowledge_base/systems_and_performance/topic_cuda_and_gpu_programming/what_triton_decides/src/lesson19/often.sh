#!/bin/bash
# new starts of small_first.py, each with an empty folder. usage (inside the card's lock): often.sh <starts> <rows> <rows>
n=$1; shift; for i in $(seq $n); do rm -rf "$TORCHINDUCTOR_CACHE_DIR"; python small_first.py "$@"; done
