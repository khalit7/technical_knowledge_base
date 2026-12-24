"""Seconds to build BM25's lists for the code library, in a fresh process (nothing cached). CPU, one thread. Writes out/bm25_time.json."""
import time; from library import *
t = {i: whole(d) for i, d in passages('code').items()}; a = time.perf_counter(); W.BM25(t); s = round(time.perf_counter() - a, 1); json.dump({'seconds': s, 'pieces': len(t)}, open(HERE + '/out/bm25_time.json', 'w')); print(s)
