#!/bin/bash
# The graph (built as in lesson 5, 4 threads) and every walk on it. Appends one JSON line for each setting to out/walks.jsonl.
set -e; cd "$(dirname "$0")"; L5=${L5:-$HOME/kb_data/rag/l5}; L6=${L6:-$HOME/kb_data/rag/l6}; O=out/walks.jsonl; N=1000000; NQ=1000
[ -f $L6/flat16.bin ] || $L5/graph $L5/docs.f32 $L5/queries.f32 $L5/truth_1000000.i32 $N flat rule 16 200 4 1000 $L6/flat16.bin 40 > out/graph.jsonl
[ -f $L6/links.i32 ] || $L6/walk links $L6/flat16.bin $N $L6/links.i32
python3 - <<P
import array; a=array.array('i'); a.frombytes(open('$L5/truth_1000000.i32','rb').read()); b=array.array('i'); [b.extend(a[i*100:i*100+10]) for i in range($NQ)]; b.tofile(open('$L6/truth10.i32','wb'))
P
${PY:-python3} -c "import numpy as np; [np.load(f'$L6/pq{m}_books.npy').astype('f4').tofile(f'$L6/pq{m}_books.f32') for m in (24, 48, 96)]"   # codebooks as raw floats
: > $O; A="$L5/docs.f32 $L5/queries.f32"; LK="$L6/links.i32 $N $NQ"
$L6/walk plain $A $L6/truth10.i32 $LK 10 20 40 80 160 240 400 >> $O
for m in 24 48 96; do for b in 1 4; do $L6/walk disk $A $L6/truth10.i32 $LK $L6/pq$m.u8 $L6/pq${m}_books.f32 $m $b 10 20 40 60 80 120 160 240 400 >> $O; done; done
for s in share_0.1 share_0.5 share_1 share_2 share_5 share_10 share_20 share_50 topic_own topic_other year dead_10 dead_30 dead_50; do
  F="$L6/f_${s}_truth.i32 $LK $L6/f_${s}_attr.i32 $L6/f_${s}_want.i32"
  for how in after inside twohop; do $L6/walk filter $A $F $how 10 20 40 80 100 160 320 640 1280 2560 | sed "s/^{/{\"set\":\"$s\",/" >> $O; done; done
echo done
