#!/bin/bash
# Step 5: the runs asked for by the first review, one after another so that no timing shares the processor with another of them. About 15 minutes, 4 threads.
set -e; cd "$(dirname "$0")"; L5=${L5:-$HOME/kb_data/rag/l5}; PY=${PY:-python}; export OMP_NUM_THREADS=4
g++ -O3 -march=native -std=c++17 -pthread -I$L5/patched graph.cpp -o $L5/graph
$PY -B extra.py wren; $PY -B extra.py build; $PY -B extra.py memory; $PY -B extra.py search
rm -f $L5/hnsw16x.bin
IDS=$L5/hnsw_ids_ $L5/graph $L5/docs.f32 $L5/queries.f32 $L5/truth_1000000.i32 1000000 layers rule 16 200 4 1000 $L5/hnsw16x.bin 80 160 400 640 1000 > out/graph_extra.jsonl
$L5/graph $L5/docs.f32 $L5/queries.f32 $L5/truth_1000000.i32 1000000 layers rule 16 200 4 1000 $L5/hnsw16x.bin 160 >> out/graph_extra.jsonl
$PY -B extra.py quality; echo done
