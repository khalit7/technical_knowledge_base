#!/bin/bash
# matmul_patch.cu with launch bounds: what the compiler reports (nothing is timed), and one launch that breaks the promise. Called by run.sh.
. ~/kb_data/cuda/env.sh
B=$1; for b in none "(256)" "(256, 2)" "(256, 3)" "(256, 4)" "(256, 8)" "(128)"; do [ "$b" = none ] && q= || q="__launch_bounds__$b "; sed "s/__global__ void matmul_patch/__global__ ${q}void matmul_patch/" matmul_patch.cu > "$B/lb.cu"; r=$(nvcc -arch=sm_120 -Xptxas -v "$B/lb.cu" -o "$B/lb" 2>&1 | grep -iE "ignored|spill|Used" | tr '\n' ' ' | sed 's/  */ /g'); [ "$b" = "(128)" ] || echo "$b | $r"; done
echo "(128), launched with 256 | $(card "$B/lb" 2>/dev/null)"
