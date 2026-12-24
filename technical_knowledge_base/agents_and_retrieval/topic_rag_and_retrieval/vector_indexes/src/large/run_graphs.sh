#!/bin/bash
# Step 3: the graphs (graph.cpp over hnswlib 0.8.0). One line of JSON per build and per setting, appended to out/graphs.jsonl. About an hour, 4 threads to build, 1 to search.
set -e; cd "$(dirname "$0")"; L5=${L5:-$HOME/kb_data/rag/l5}; O=out/graphs.jsonl; : > $O
G="$L5/graph $L5/docs.f32 $L5/queries.f32"
for n in 3906 15625 62500 250000 1000000; do
  $G $L5/truth_$n.i32 $n layers rule 16 200 4 1000 $([ $n = 1000000 ] && echo $L5/hnsw16.bin || echo -) 10 15 20 30 40 60 80 120 160 240 400 >> $O; done
T=$L5/truth_1000000.i32
$G $T 1000000 flat   rule    16 200 4 1000 $L5/flat16.bin 10 15 20 30 40 60 80 120 160 240 400 >> $O
$G $T 1000000 flat   closest 16 200 4 1000 - 10 15 20 30 40 60 80 120 160 240 400 >> $O
$G $T 1000000 layers rule    32 200 4 1000 - 10 20 40 80 160 320 >> $O
$G $T 1000000 layers rule    8  200 4 1000 - 10 20 40 80 160 320 640 >> $O
$G $T 1000000 layers rule    16 40  4 1000 - 10 20 40 80 160 320 640 >> $O
# recall 0.99 needs longer lists: the two saved graphs once more, searched only
$G $T 1000000 layers rule 16 200 4 1000 $L5/hnsw16.bin 640 1000 >> $O
$G $T 1000000 flat   rule 16 200 4 1000 $L5/flat16.bin 640 1000 >> $O
echo done
