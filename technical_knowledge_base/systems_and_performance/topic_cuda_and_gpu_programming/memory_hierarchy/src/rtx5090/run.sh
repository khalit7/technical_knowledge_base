#!/bin/bash
# The old page's claims on an RTX 5090 (lesson 7's Advanced tab, green notes): one program start each, medians inside. Needs CARD_NAME and the course's tools (~/kb_data/cuda/env.sh). Output: out.txt.
# load: strides, gather, points; async: LDGSTS with 1 to 4 stages; mh: the page's own kernels (histogram, tile loop); misc: constant memory, shared-memory limit, copies from pageable and pinned memory; caps: the register sweep
. ~/kb_data/cuda/env.sh; cd "$(dirname "$0")"; B=~/kb_data/cuda/review_work/l7/build; mkdir -p "$B"; O="$B/rtx5090.txt"; : > "$O"
for p in load async mh misc; do nvcc -arch=sm_120 -std=c++17 $p.cu -o "$B/o_$p" 2>/dev/null || exit 1; { echo "== $p"; card "$B/o_$p" 2>/dev/null; } >> "$O"; done
echo "== caps" >> "$O"; for c in 32 64 96 128 160 192 224 255; do nvcc -arch=sm_120 -std=c++17 -maxrregcount=$c caps.cu -o "$B/o_caps" 2>/dev/null || exit 1; { printf 'cap %s: ' $c; card "$B/o_caps" 2>/dev/null; } >> "$O"; done
cp "$O" out.txt; echo written
