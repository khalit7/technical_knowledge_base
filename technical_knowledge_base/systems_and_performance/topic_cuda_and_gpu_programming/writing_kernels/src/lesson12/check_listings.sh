#!/bin/bash
# Cuts the listings out of the built page, builds and runs them on card 0. usage: CARD_NAME=... bash check_listings.sh
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); D=~/kb_data/cuda/review_work/l12/listings; mkdir -p "$D"; node "$H/check_lesson.mjs" "$D" || exit 1; cd "$D" || exit 1
for f in softmax_first softmax sum layernorm library; do nvcc -arch=sm_120 $f.cu -o $f || exit 1; echo "== $f"; card ./$f 2>/dev/null; done
