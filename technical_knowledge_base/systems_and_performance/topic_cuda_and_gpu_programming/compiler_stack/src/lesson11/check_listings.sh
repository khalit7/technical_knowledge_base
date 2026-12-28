#!/bin/bash
# Cuts the listings out of the built page, builds and runs them on card 0, and compares the answers with the page's. usage: CARD_NAME=... bash check_listings.sh
. ~/kb_data/cuda/env.sh; H=$(cd "$(dirname "$0")" && pwd); D=~/kb_data/cuda/review_work/l11/listings; mkdir -p "$D"; node "$H/check_lesson.mjs" "$D" || exit 1; cd "$D" || exit 1
nvcc -arch=sm_120 two_lines.cu -o two_lines && card ./two_lines 2>/dev/null; nvcc -arch=sm_120 same_place.cu -o same_place && card ./same_place 2>/dev/null | diff - "$H/out/same_place.txt" && echo same_place equal; rm -rf ../build/cache2; CUDA_CACHE_PATH=~/kb_data/cuda/review_work/l11/build/cache2 card python in_text.py 2>/dev/null
cp "$H/square_checked.cu" .; bash several.sh && card ./square_checked 2>/dev/null
nvcc -arch=sm_120 -Xptxas --warn-on-double-precision-use two_lines.cu -o two_lines 2>&1 | grep -c 'double precision computations'
sed 's/0\.99 + 0\.01;/0.99f + 0.01f;/' two_lines.cu > repaired.cu; nvcc -arch=sm_120 -Xptxas --warn-on-double-precision-use repaired.cu -o repaired 2>&1 | grep -c 'double precision computations'; card ./repaired 2>/dev/null
