#!/bin/bash
# Half of the million deleted: the graph rebuilt on the 499,780 live paragraphs (4 threads), against the old graph with deletion marks (dead_50 in out/walks.jsonl). Writes out/rebuilt.jsonl.
set -e; cd "$(dirname "$0")"; L5=${L5:-$HOME/kb_data/rag/l5}; L6=${L6:-$HOME/kb_data/rag/l6}; N=499780; PY=${PY:-$HOME/kb_data/rag/venv/bin/python}
$PY -B - <<P
import numpy as np, faiss; faiss.omp_set_num_threads(4); X = np.fromfile('$L6/live50.f32', np.float32).reshape(-1, 384); assert len(X) == $N; Q = np.fromfile('$L5/queries.f32', np.float32, 1000 * 384).reshape(-1, 384)
f = faiss.IndexFlatIP(384); f.add(X); f.search(Q, 100)[1].astype(np.int32).tofile('$L6/live50_truth.i32')
P
$L5/graph $L6/live50.f32 $L5/queries.f32 $L6/live50_truth.i32 $N flat rule 16 200 4 1000 $L6/live50.bin 10 20 40 80 160 240 400 > out/rebuilt.jsonl; echo rebuilt
